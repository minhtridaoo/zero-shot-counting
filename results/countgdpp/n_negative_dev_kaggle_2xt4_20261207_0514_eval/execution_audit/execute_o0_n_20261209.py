"""Codex execution wrapper; invokes each unchanged frozen evaluator at most once."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "o0_n_eval_20261209"
AUDIT = BASE / "audit"

def timestamp():
    return datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")

def write_new(path, obj):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", type=int, choices=(0, 1, 2))
    a = ap.parse_args()
    pre = json.loads((AUDIT / "PRE_EVALUATION_RECORD.json").read_text(encoding="utf-8"))
    if a.step:
        previous = json.loads((AUDIT / f"STEP_{a.step - 1}_FINISH.json").read_text(encoding="utf-8"))
        assert previous["returncode"] == 0
    argv = [sys.executable, *pre["commands_argv"][a.step]]
    write_new(AUDIT / f"STEP_{a.step}_START.json", {"started_vn": timestamp(), "argv": argv, "cwd": pre["cwd"]})
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    run = subprocess.run(argv, cwd=pre["cwd"], env=env, capture_output=True)
    log = run.stdout + (b"\nSTDERR:\n" + run.stderr if run.stderr else b"")
    with (AUDIT / f"STEP_{a.step}.log").open("xb") as f:
        f.write(log)
    write_new(AUDIT / f"STEP_{a.step}_FINISH.json", {"finished_vn": timestamp(), "returncode": run.returncode,
              "log_sha256": hashlib.sha256(log).hexdigest(), "invocation_number": 1})
    print(log.decode("utf-8", errors="replace"))
    raise SystemExit(run.returncode)

if __name__ == "__main__":
    main()
