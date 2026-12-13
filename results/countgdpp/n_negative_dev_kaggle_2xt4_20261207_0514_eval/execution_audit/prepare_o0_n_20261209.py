"""Codex: exact-byte local snapshot and integrity checks; no outcome evaluation."""
import csv
import hashlib
import importlib.util
import json
import subprocess
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

WS = Path(__file__).resolve().parents[1]
SOURCE = Path(r"C:\Users\diosodumb\Documents\CS331-gan-nhan-20261208")
REF = "63e94dd63d791bf199d69163d00ff65ff5d19d2a"
BASE = WS / "o0_n_eval_20261209"
ROOT = BASE / "repo"
AUDIT = BASE / "audit"
HUMAN = "results/countgdpp/p_delta_human_eval_dev_20261203_1651"
ART = "results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_artifacts"
RUN_IDS = [f"n_negative_dev_kaggle_2xt4_20261207_0514_g{i}" for i in (0, 1)]
SEL = "results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl"
NOUT = "results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_eval"
TZ = timezone(timedelta(hours=7))

def now():
    return datetime.now(TZ).isoformat(timespec="seconds")

def digest(b):
    return hashlib.sha256(b).hexdigest()

def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def blob(path):
    assert "_KEY_mo_sau_khi_review" not in path
    return subprocess.run(["git", "-c", f"safe.directory={SOURCE.as_posix()}", "-C", str(SOURCE),
                           "show", f"{REF}:{path}"], check=True, capture_output=True).stdout

def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def main():
    assert not (AUDIT / "PRE_EVALUATION_RECORD.json").exists(), "Preflight already completed; do not replace"
    nl = json.loads(blob("experiments/n_negative/PROTOCOL_LOCK.json"))
    pl = json.loads(blob("experiments/p_delta/PROTOCOL_LOCK.json"))
    paths = set(nl["sha256"]) | set(nl["sha256_lf"]) | set(pl["input_sha256"])
    paths.update([
        "experiments/n_negative/PROTOCOL_LOCK.json", "experiments/p_delta/PROTOCOL_LOCK.json",
        "experiments/n_negative/make_lock.py",
        pl["protocol"], pl["step4_declaration"], "experiments/p_delta/summarize_human_eval.py",
        f"{HUMAN}/labels.csv", f"{HUMAN}/labels_subset.csv", f"{HUMAN}/phieu_nop_TRIEU.json",
        "reports/TRIEU_LABEL_COMMITMENT_20261208.json", SEL,
        f"{ART}/private_n_artifacts.zip", f"{ART}/PRE_RUN_RECORD_20261206.json",
        f"{ART}/TECHNICAL_COMPLETION_20261207.json", f"{ART}/HANDOFF_INTEGRITY_20261209.json",
        "AGENTS.md", "BAT_DAU_SESSION_MOI.md", "WORKLOG.md", "roadmap/ROADMAP_HUONG_N_20261204.md",
        "experiments/n_negative/README.md", "experiments/p_delta/README.md",
    ])
    inventory = {}
    for rel in sorted(paths):
        b = blob(rel)
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists():
            assert p.read_bytes() == b, f"Snapshot differs: {rel}"
        else:
            with p.open("xb") as f:
                f.write(b)
        inventory[rel] = {"sha256": digest(b), "bytes": len(b), "commit": REF}
    tri_rel = f"{HUMAN}/phieu_nop_TRI_ghi_nhan_chat_20261209.json"
    tri_cache = WS / "review_repo_20261209_d2ac5cc/tri_branch" / tri_rel
    b = tri_cache.read_bytes()
    if (ROOT / tri_rel).exists():
        assert (ROOT / tri_rel).read_bytes() == b
    else:
        (ROOT / tri_rel).write_bytes(b)
    inventory[tri_rel] = {"sha256": digest(b), "bytes": len(b),
                          "commit": "24cdbfb6bc813f9f54a6eceff319cb0f55e84124", "source": str(tri_cache)}
    for rel, expected in nl["sha256"].items():
        assert inventory[rel]["sha256"] == expected, f"N lock mismatch: {rel}"
    for rel, expected in nl["sha256_lf"].items():
        assert digest((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")) == expected, rel
    assert inventory[pl["protocol"]]["sha256"] == pl["protocol_sha256"]
    assert inventory[pl["step4_declaration"]]["sha256"] == pl["step4_declaration_sha256"]
    for rel, expected in pl["input_sha256"].items():
        assert inventory[rel]["sha256"] == expected, f"P lock mismatch: {rel}"
    commitment = read("reports/TRIEU_LABEL_COMMITMENT_20261208.json")
    receipt = read(f"{HUMAN}/phieu_nop_TRIEU.json")
    assert inventory[f"{HUMAN}/labels.csv"]["sha256"] == receipt["csv_sha256"] == commitment["csv_sha256"]
    assert inventory[f"{HUMAN}/phieu_nop_TRIEU.json"]["sha256"] == commitment["receipt_sha256"]
    tri_receipt = read(tri_rel)
    assert inventory[f"{HUMAN}/labels_subset.csv"]["sha256"] == tri_receipt["csv_sha256"]
    keys = read(f"{HUMAN}/blind_key.json")
    subset = read(f"{HUMAN}/export_config.json")["agreement_subset"]
    assert len(keys) == len({r["crop_id"] for r in keys}) == 198
    assert len({(r["query_id"], r["proposal_id"]) for r in keys}) == 198
    allowed = {"single_target", "wrong_class", "multi_object", "uncertain"}
    for filename, expected in [("labels.csv", {r["crop_id"] for r in keys}), ("labels_subset.csv", set(subset))]:
        with (ROOT / HUMAN / filename).open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == len(expected) == len({r["crop_id"] for r in rows})
        assert {r["crop_id"] for r in rows} == expected
        assert all(r["label"].strip() in allowed for r in rows)
    archive = ROOT / ART / "private_n_artifacts.zip"
    assert digest(archive.read_bytes()) == "a4e0f1120ee34261e2a45bf9f3b10cad7712ab3c28158a92c6347e0f1df30b81"
    extracted = []
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        assert len(names) == len(set(names)), "Duplicate ZIP entries"
        assert z.testzip() is None
        entries = json.loads(z.read("FILES.json"))
        assert len(entries) == 258 and set(names) == {x["path"] for x in entries} | {"FILES.json"}
        for x in entries:
            pp = PurePosixPath(x["path"])
            assert not pp.is_absolute() and ".." not in pp.parts and "\\" not in x["path"] and ":" not in x["path"]
            b = z.read(x["path"])
            assert len(b) == x["bytes"] and digest(b) == x["sha256"], x["path"]
            if pp.parts[0] in RUN_IDS:
                p = ROOT / "results/countgdpp" / x["path"]
                assert p.resolve().is_relative_to(ROOT.resolve())
                p.parent.mkdir(parents=True, exist_ok=True)
                if p.exists():
                    assert p.read_bytes() == b, str(p)
                else:
                    with p.open("xb") as f:
                        f.write(b)
                extracted.append(x)
    # Structural validation is read-only and computes no count/GT metrics.
    validator = WS / "kaggle_runs_20261206/n_v3_private/validate_artifacts.py"
    spec = importlib.util.spec_from_file_location("n_structure_guard", validator)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    structural = mod.validate(ROOT, RUN_IDS)
    structural.pop("effectiveness_evaluation", None)  # historical hold text is no longer current
    sys.path.insert(0, str(ROOT / "experiments/n_negative"))
    import common_n as N
    N.check_lock()
    N.PD.check_lock()
    exposure = ("Triệu: theo phieu_nop_TRIEU.json đã khóa 2026-12-08T04:52:39.019Z, tự khai chưa xem "
                "blind_key.json, candidates.jsonl, selection.jsonl, output PΔ chi tiết và outcome N trước khi gán "
                "(cả 5 trường exposure=no). Đây là lời khai của người gán, không phải xác minh độc lập. "
                "Oracle chỉ dùng 198 nhãn Triệu; 40 nhãn Trí không dùng chọn mẫu. Trí khai qua chat đã mở "
                "candidates/selection, output PΔ chi tiết và output N trước khi gán; đồng thuận không gọi là mù.")
    commands = [
        ["experiments/p_delta/summarize_human_eval.py", "--key-dir", HUMAN, "--labels", f"{HUMAN}/labels.csv",
         "--labels-subset", f"{HUMAN}/labels_subset.csv", "--selection", SEL],
        ["experiments/n_negative/make_oracle_manifest.py", "--labels", f"{HUMAN}/labels.csv", "--labeler-exposure", exposure],
        ["experiments/n_negative/evaluate_n.py", "--runs", *[f"results/countgdpp/{r}" for r in RUN_IDS], "--out", NOUT],
    ]
    forbidden_existing = [ROOT / HUMAN / "summary.json", ROOT / "experiments/n_negative/ORACLE_LOCK.json",
                          ROOT / "experiments/n_negative/oracle_manifest_v3.json", ROOT / NOUT]
    assert not any(p.exists() for p in forbidden_existing)
    save(AUDIT / "SOURCE_SNAPSHOT.json", {"created_vn": now(), "source_repo": str(SOURCE), "base_commit": REF,
         "files": inventory, "extracted_shard_files": extracted})
    save(AUDIT / "PRE_EVALUATION_RECORD.json", {
        "created_vn": now(), "author": "Codex (AI execution record, not human signature)",
        "authorization": "Triệu, chat 09/12/2026: làm phần 2,3 đi — O0/oracle và chấm N đã có",
        "scope": "CPU only; no inference, O1, retest, tuning, commit or push",
        "baseline_commit": REF, "n_inference_commit": "c0a55b796ea7cae1dccac7fe3adf8910f970dc85",
        "n_inference_before_labels": True, "chronology_note": "N suy luận 07/12; Triệu khóa nhãn 08/12; Trí nộp 09/12; nay mới chấm N.",
        "tri_exposure_source": tri_rel, "tri_receipt_is_app_export": False,
        "tri_n_output_identity_and_access_time_independently_verified": False,
        "trieu_exposure_self_report": receipt["exposure"], "oracle_exposure_argument": exposure,
        "protocols_verified": ["PDelta v2", "N v3"], "archive_crc": "PASS", "archive_files_verified": 258,
        "structural_validation": structural, "structural_validator_sha256": digest(validator.read_bytes()),
        "labels": {"trieu_rows": 198, "tri_rows": 40, "exact_fixed_crop_ids": True, "valid_values": True},
        "frozen_n_primary": ["N_pm", "N0_img"], "frozen_n_bootstrap": {"draws": 10000, "seed": 20261204, "unit": "image_id"},
        "frozen_n_guardrail": {"MAE_gap": -0.30, "present_slack": 0.25, "no_increase_in_absent_FPR_and_mean": True},
        "python": sys.version, "python_executable": sys.executable, "cwd": str(ROOT), "commands_argv": commands,
        "no_evaluation_outputs_before_run": True,
        "preflight_setup_retry": "First structural check stopped because snapshot lacked make_lock.py. Added exact committed file; no evaluator had run; preflight resumed without replacing any bytes.",
    })
    print(json.dumps({"status": "PRE_EVALUATION_PASS", "snapshot": str(ROOT), "source_files": len(inventory),
                      "archive_manifest_files": 258, "extracted_shard_files": len(extracted), "structural": structural}, ensure_ascii=False))

if __name__ == "__main__":
    main()
