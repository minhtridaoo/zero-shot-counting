"""Chấm O1 (bản 3 §5.2, §7.3) — CPU, chỉ đọc file. Chẩn đoán có thông tin đúng; không quyết định có chạy N hay không.

  Δ_select = MAE(O-true) − MAE(O-top1) trên Q_change   (so sánh chính của O1; tín hiệu nếu ≤ −0.30)
  O-true − O-top1 trên Q_ok;  Δ_use = MAE(O-true) − MAE(B0) trên Q_ok (đọc độc lập, ≤ 0)
Bootstrap theo ẢNH thực có trong từng tập con (10.000 lần, seed 20261204). Tập 1 ảnh: chỉ mô tả. Tập rỗng: không xác định.

  python experiments/n_negative/evaluate_o1.py --run results/countgdpp/n_negative_o1_dev_kaggle_t4_<stamp> \
      --out results/countgdpp/n_negative_o1_dev_kaggle_t4_<stamp>_eval
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402

sys.path.insert(0, str(N.CG))
from apply_freeze_v2 import metrics, bootstrap  # noqa: E402


def contrast(counts, man_sub, x, y, n_boot=N.N_BOOT):
    if not man_sub:
        return dict(state="UNDEFINED", reason="tập rỗng")
    imgs = {r["image_id"] for r in man_sub}
    mx, my = metrics(counts[x], man_sub)["all"]["MAE"], metrics(counts[y], man_sub)["all"]["MAE"]
    out = dict(diff=mx - my, n_queries=len(man_sub), n_images=len(imgs), mae_x=mx, mae_y=my)
    if len(imgs) >= 2:
        b = bootstrap(counts[y], counts[x], man_sub, n=n_boot, seed=N.SEED_BOOT)
        out.update(ci95=b["ci95"], ci_contains_0=b["ci95"][0] <= 0 <= b["ci95"][1], better=b["better"], worse=b["worse"], same=b["same"])
    else:
        out.update(ci95=None, note="chỉ 1 ảnh: chỉ mô tả, không bootstrap")
    return out


def evaluate(om, rows, n_boot=N.N_BOOT):
    man = {r["query_id"]: r for r in N.read_manifest()}
    q_ok = [x["query_id"] for x in om["Q_ok"]]
    for v in N.O_VARIANTS:
        if set(rows[v]) != set(q_ok):
            return dict(status="INSUFFICIENT", reason=f"{v} thiếu query so với Q_ok")
    counts = {v: {q: r["final_count"] for q, r in rows[v].items()} for v in N.O_VARIANTS}
    sub_ok = [man[q] for q in q_ok]
    sub_ch = [man[q] for q in om["Q_change"]]
    d_sel = contrast(counts, sub_ch, "O_true", "O_top1", n_boot)
    res = dict(counts_subsets=om["counts"], labeler_exposure=om["labeler_exposure"],
               delta_select_Q_change=d_sel,
               otrue_minus_otop1_Q_ok=contrast(counts, sub_ok, "O_true", "O_top1", n_boot),
               delta_use_Q_ok=contrast(counts, sub_ok, "O_true", "B0", n_boot),
               per_query_counts=counts)
    sig = d_sel.get("diff")
    use = res["delta_use_Q_ok"].get("diff")
    if sig is None:
        reading = "Q_change rỗng: không có can thiệp thay mẫu thực sự; không đo được tác dụng sửa mẫu."
    elif sig <= -N.GAP and use is not None and use > 0:
        reading = "Thay mẫu có tín hiệu hữu ích trong can thiệp này, nhưng chưa đủ để lượt 2 vượt B0."
    elif sig <= -N.GAP:
        reading = "Có tín hiệu cho cả tác dụng thay mẫu và giá trị so B0 trên tập con được kiểm."
    else:
        reading = "Chưa đạt mức cải thiện đã đặt trong can thiệp top-5, k = 1; chưa xác lập nguyên nhân, chưa bác bỏ exemplar nói chung."
    if sig is not None and d_sel.get("ci_contains_0") in (True, None):
        reading += " (CI chứa 0 hoặc không có CI: tín hiệu chưa chắc.)"
    res["reading"] = reading
    res["status"] = "O1_DIAGNOSTIC_WITH_TRUE_LABELS"
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    N.check_lock(); N.check_oracle_lock()
    out = N.ROOT / a.out
    if out.exists():
        raise SystemExit("Đã có thư mục chấm. Không ghi đè.")
    d = N.ROOT / a.run
    cfg = json.loads((d / "run_config.json").read_text(encoding="utf-8"))
    if cfg.get("oracle_manifest_sha256") != N.sha(N.ORACLE_MANIFEST):
        raise SystemExit("Run O1 dùng manifest khác bản đã khóa. Dừng.")
    om = json.loads(N.ORACLE_MANIFEST.read_text(encoding="utf-8"))
    rows = {v: {r["query_id"]: r for r in N.read_jsonl(d / f"predictions_{v}.jsonl")} for v in N.O_VARIANTS}
    res = evaluate(om, rows)
    out.mkdir(parents=True)
    N.write_json(out / "result.json", dict(run=a.run, run_status=cfg.get("status"), device=cfg.get("device"),
                                          elapsed_minutes=cfg.get("elapsed_minutes"), tool_sha256=N.sha(__file__), **res))
    for k in ("delta_select_Q_change", "otrue_minus_otop1_Q_ok", "delta_use_Q_ok"):
        print(k, res.get(k) if k in res else res)
    print("Đọc:", res.get("reading"))
    print("Saved:", out)


if __name__ == "__main__":
    main()
