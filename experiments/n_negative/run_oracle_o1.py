"""O1 (bản 3 §5.2) — can thiệp chẩn đoán CÓ THÔNG TIN ĐÚNG (nhãn người), tách khỏi suy luận tự động N. Kaggle T4.

Chỉ chạy trên Q_ok của oracle_manifest_v3.json (đã khóa trong ORACLE_LOCK.json sau khi nhãn nộp). Mỗi query:
  seed 42 -> B0 (phải khớp stage 1 đã lưu) -> RNG sau lượt 1
  O-top1 = lượt 2 với đúng 1 bbox hợp lệ rank nhỏ nhất top-5; O-true = lượt 2 với đúng 1 bbox single_target rank nhỏ nhất.
  Hai mẫu trùng proposal -> dùng lại kết quả, ghi cờ same_exemplar. Không negative, ngưỡng cuối 0.23.

  python experiments/n_negative/run_oracle_o1.py --run-id n_negative_o1_dev_kaggle_t4_<stamp> --mucca <MUCCA_1.0> [--check-inputs]
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402
import model_io as MIO  # noqa: E402

sys.path.insert(0, str(N.CG))
from PIL import Image  # noqa: E402
from run_b0_batch import ROOT, sha, load_inputs, project_path  # noqa: E402
from run_b2_verified_pseudo import read_predictions  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--check-inputs", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.run_id):
        raise ValueError("Invalid run ID")
    lock = N.check_lock()
    ol = N.check_oracle_lock()
    om = json.loads(N.ORACLE_MANIFEST.read_text(encoding="utf-8"))
    items = om["Q_ok"]
    if not items:
        raise SystemExit("Q_ok rỗng: O1 không thực hiện được với nguồn top-5 (bản 3 §5.2). Không chạy.")
    dev = {r["query_id"]: r for r in load_inputs(N.DEV_INPUTS)}
    rows = [dev[x["query_id"]] for x in items]
    refs = read_predictions([N.REF_P])
    audit = MIO.check_model_files()
    print(f"Validated O1: {len(items)} query Q_ok ({om['counts']['Q_change']} Q_change) / {len({r['image_id'] for r in rows})} ảnh", flush=True)
    if a.check_inputs:
        return

    out = ROOT / "results/countgdpp" / a.run_id; out.mkdir(exist_ok=False)
    config = dict(status="running", mode="o1", runner=N.rel(__file__), protocol_sha256=lock["sha256"][N.rel(N.PROTOCOL)],
                  lock_sha256=sha(N.LOCK), oracle_lock_sha256=sha(N.ORACLE_LOCK), oracle_manifest_sha256=sha(N.ORACLE_MANIFEST),
                  checkpoint_sha256=audit["checkpoint_sha256"], tool_sha256={p.name: sha(p) for p in sorted(N.HERE.glob("*.py"))},
                  seed=N.SEED_MODEL, tau=N.TAU, variants=list(N.O_VARIANTS), uses_human_labels=True,
                  note="Can thiệp chẩn đoán có thông tin đúng (nhãn người). Không phải zero-shot, không phải cận trên.")
    def save():
        N.write_json(out / "run_config.json", config)
    save()
    import numpy as np
    import torch
    M = MIO.Model()
    config.update(device=torch.cuda.get_device_name(), torch_version=torch.__version__); save()
    files = {v: (out / f"predictions_{v}.jsonl").open("w", encoding="utf-8") for v in N.O_VARIANTS}
    failed, done, t_start = False, 0, time.perf_counter()
    try:
        for i, (row, it) in enumerate(zip(rows, items)):
            q = row["query_id"]
            try:
                if (time.perf_counter() - t_start) / 60 > N.GPU_BUDGET_MIN:
                    raise RuntimeError(f"Vượt ngân sách {N.GPU_BUDGET_MIN} phút. Dừng.")
                image = Image.open(project_path(row["image_path"])).convert("RGB")
                M.seed()
                b0, s0, cap0, ms0, pk0 = M.predict(image, row["prompt"])
                after1 = M.rng_state()
                ref = refs[(row["image_id"], q)]
                if not MIO.matches(np, b0, s0, ref["stage1_boxes"], ref["stage1_scores"]):
                    raise ValueError("B0 khác stage 1 đã lưu")
                res = {"B0": (b0, s0, None, ms0, pk0)}
                M.set_rng(after1)
                f1, sc1, _, ms1, pk1 = M.predict(image, row["prompt"], [it["O_top1"]["box_xyxy"]])
                res["O_top1"] = (f1, sc1, it["O_top1"], ms1, pk1)
                same = it["O_true"]["proposal_id"] == it["O_top1"]["proposal_id"]
                if same:
                    res["O_true"] = (f1, sc1, it["O_true"], None, None)
                else:
                    M.set_rng(after1)
                    ft, st, _, mst, pkt = M.predict(image, row["prompt"], [it["O_true"]["box_xyxy"]])
                    res["O_true"] = (ft, st, it["O_true"], mst, pkt)
                for v in N.O_VARIANTS:
                    f, s, ex, ms, pk = res[v]
                    rec = dict(schema_version=1, run_id=a.run_id, variant=v, image_id=row["image_id"], query_id=q, execution_status="ok",
                               exemplar=ex, same_exemplar=same, in_Q_change=it["in_Q_change"], ms=ms, peak_gpu_mb=pk,
                               final_count=len(f), final_boxes=f.tolist(), final_scores=[float(x) for x in s], box_format="xyxy_pixels")
                    files[v].write(json.dumps(rec, ensure_ascii=False, allow_nan=False) + "\n"); files[v].flush()
                print(f"{i + 1}/{len(rows)} {q} {row['prompt']}: B0={len(b0)} O_top1={len(f1)} O_true={len(res['O_true'][0])}"
                      + (" (cùng mẫu)" if same else ""), flush=True)
                done = i + 1
            except Exception as exc:
                failed = True
                config["error"] = f"{q}: {type(exc).__name__}: {exc}"
                print(config["error"], flush=True)
                break
    finally:
        for f in files.values():
            f.close()
        config.update(status="failed" if failed else "complete", completed_queries=done,
                      elapsed_minutes=round((time.perf_counter() - t_start) / 60, 2),
                      peak_gpu_memory_mb=round(torch.cuda.max_memory_allocated() / 2 ** 20, 1))
        save()
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
