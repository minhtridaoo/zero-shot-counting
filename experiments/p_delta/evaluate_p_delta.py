"""Bước 3, chấm ngoại tuyến (v2 §5.3–5.4): gộp 2 shard của run_p_delta.py, áp F ĐÃ KHÓA (không chỉnh), tính metric dev.

Biến thể: B0, B2, P, PΔ, P-gate (không F); P+F, PΔ+F, P-gate+F (F của cấu hình chính freeze v2);
B2+F và C6 = B0+F (F đã khóa riêng của từng cấu hình trong freeze); B2+Fmain (B2 + F chính, chỉ báo kèm).
Kiểm trước: B0 / B2 / P chạy lại phải trùng số khung và cosine CLIP (< 1e-3) với bundle dev gốc. Lệch thì dừng.
Tiêu chí Mức A / Mức B tự kiểm theo v2 §5.4; tiêu chí A3 cần summary.json của bước 1 chạy với --selection.

  python experiments/p_delta/evaluate_p_delta.py --runs results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_g0 \
      results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_g1 --out results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_eval \
      [--human-eval results/countgdpp/p_delta_human_eval_dev_<stamp>/summary.json]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.CG))
from apply_freeze_v2 import counts_for, metrics, bootstrap  # noqa: E402  (chỉ import)

VARIANTS = ("B0", "B2", "P", "PDelta", "P_gate")
GAP = 0.3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--human-eval")
    a = ap.parse_args()
    lock = C.check_lock()
    out = C.ROOT / a.out
    if out.exists():
        raise SystemExit("Đã có thư mục chấm. Không ghi đè.")
    man = C.read_manifest()
    qids = [r["query_id"] for r in man]
    rows, cfgs = {v: {} for v in VARIANTS}, []
    for run in a.runs:
        d = C.ROOT / run
        cfg = json.loads((d / "run_config.json").read_text(encoding="utf-8"))
        if cfg["status"] != "complete" or cfg["protocol_sha256"] != lock["protocol_sha256"]:
            raise SystemExit(f"{run}: run chưa xong hoặc khác bản khai báo. Dừng.")
        cfgs.append(cfg)
        for v in VARIANTS:
            for r in C.read_jsonl(d / f"predictions_{v}.jsonl"):
                if r["query_id"] in rows[v]:
                    raise SystemExit(f"Trùng query {r['query_id']} giữa các shard. Dừng.")
                rows[v][r["query_id"]] = r
    for v in VARIANTS:
        if set(rows[v]) != set(qids):
            raise SystemExit(f"{v}: thiếu query so với manifest dev. Dừng.")
    src = {v: {q: dict(query_id=q, image_id=r["image_id"], boxes=r["final_boxes"], scores=r["final_scores"], clip=r["final_clip"])
               for q, r in rows[v].items()} for v in VARIANTS}

    old = {k: {r["query_id"]: r for r in rs} for k, rs in json.loads(C.DEV_BUNDLE.read_text(encoding="utf-8"))["sources"].items()}
    worst = 0.
    for v, k in (("B0", "B0"), ("B2", "B2"), ("P", "tau0.200")):
        for q in qids:
            n, o = src[v][q], old[k][q]
            if len(n["scores"]) != len(o["scores"]):
                raise SystemExit(f"{v} {q}: số khung khác bundle gốc. Dừng.")
            if n["clip"]:
                worst = max(worst, max(abs(x - y) for x, y in zip(n["clip"], o["clip"])))
    if worst >= C.TOL_CLIP:
        raise SystemExit(f"Cosine CLIP khung cuối lệch bundle gốc {worst:.2e}. Dừng.")

    fz = json.loads(C.FREEZE.read_text(encoding="utf-8"))
    mainF, c6 = fz["main"], fz["companions_report_only"]["C6 = B0+F"]
    counts = {v: counts_for(dict(filter=None), src[v]) for v in VARIANTS}
    for v in ("P", "PDelta", "P_gate"):
        counts[f"{v}+F"] = counts_for(mainF, src[v])
    # B2+F: cấu hình đã khóa riêng trong freeze (dev 3.73, đúng số v2 §5.4 trích và số báo trên test). Chặt hơn B2 + F chính
    # (dev 3.87), nên Mức B dùng bản này; B2+Fmain chỉ báo kèm. Quyết định ghi 03/12 khi tự kiểm, trước mọi kết quả PΔ.
    counts["B2+F"] = counts_for(fz["companions_report_only"]["B2+F"], src["B2"])
    counts["B2+Fmain"] = counts_for(mainF, src["B2"])
    counts["C6"] = counts_for(c6, src["B0"])
    table = {k: metrics(c, man) for k, c in counts.items()}

    strata = json.loads(C.META.read_text(encoding="utf-8"))["strata"]
    kind = {img: s.split(":")[0] for s, imgs in strata.items() for img in imgs}
    for k, c in counts.items():
        pres = [r for r in man if r["presence_status"] == "present"]
        e = [c[r["query_id"]] - int(r["gt_count"]) for r in pres]
        table[k]["present_errors"] = dict(over_sum=sum(x for x in e if x > 0), under_sum=-sum(x for x in e if x < 0))
        table[k]["by_pair_type"] = {}
        for pt in ("distinct", "confusable"):
            sub = [r for r in man if kind.get(r["image_id"]) == pt]
            if sub:
                table[k]["by_pair_type"][pt] = metrics(c, sub)

    pairs = [("PDelta", "P"), ("PDelta", "P_gate"), ("PDelta", "B0"), ("P_gate", "P"),
             ("PDelta+F", "P+F"), ("PDelta+F", "B2+F"), ("PDelta+F", "C6"), ("P_gate+F", "P+F")]
    comps = {f"{x} - {y}": bootstrap(counts[y], counts[x], man) for x, y in pairs}   # diff = MAE(x) − MAE(y)

    T = lambda k: table[k]
    def no_worse(x, y):
        return T(x)["present"]["MAE"] <= T(y)["present"]["MAE"] and T(x)["absent"]["FPR_absent"] <= T(y)["absent"]["FPR_absent"]
    A1 = all(T("PDelta")["all"]["MAE"] <= T(y)["all"]["MAE"] - GAP for y in ("P", "P_gate"))
    A2 = all(no_worse("PDelta", y) for y in ("P", "P_gate"))
    A3 = None
    if a.human_eval:
        he = json.loads((C.ROOT / a.human_eval).read_text(encoding="utf-8"))["selectors"]
        if "PDelta" in he:
            qp, qd = he["P"]["strict_quality"], he["PDelta"]["strict_quality"]
            A3 = bool(qd["rate"] is not None and qp["rate"] is not None and qd["rate"] >= qp["rate"] + 0.10
                      and he["PDelta"]["selector_coverage"]["num"] >= he["P"]["selector_coverage"]["num"])
    B = all(T("PDelta+F")["all"]["MAE"] <= T(y)["all"]["MAE"] - GAP and no_worse("PDelta+F", y) for y in ("P+F", "B2+F"))
    levelA = A1 and A2 and A3 is True
    criteria = dict(A1_mae_gap_vs_P_and_Pgate=A1, A2_present_fpr_not_worse=A2, A3_quality_plus10pp_and_coverage=A3,
                    level_A=levelA if A3 is not None else "chưa đủ (thiếu A3 — chạy summarize_human_eval.py --selection)",
                    level_B_conditions=B, level_B=(levelA and B) if A3 is not None else "chưa đủ")
    runtime = {v: dict(stage2_runs=sum(r["stage2_executed"] for r in rows[v].values()),
                       mean_stage2_ms=(lambda xs: sum(xs) / len(xs) if xs else None)([r["stage2_ms"] for r in rows[v].values() if r["stage2_ms"]]))
               for v in VARIANTS}
    out.mkdir(parents=True)
    C.write_json(out / "result.json", dict(
        status="P_DELTA_DEV_EXPLORATORY", scope="chỉ dev (đã dùng nhiều lần); không thay kết quả chính P+F; không chạy test",
        protocol_sha256=lock["protocol_sha256"], runs=a.runs, freeze_sha256=C.sha(C.FREEZE), clip_replay_max_abs_diff=worst,
        summary=table, comparisons_image_bootstrap=comps, criteria=criteria, runtime=runtime,
        peak_gpu_memory_mb=[c.get("peak_gpu_memory_mb") for c in cfgs], devices=[c.get("device") for c in cfgs],
        per_query_counts=counts, tool_sha256=C.sha(__file__)))
    print(f"{'cách':<12}{'MAE':>7}{'MAE có mặt':>12}{'FPR':>6}{'thừa':>7}{'thiếu':>7}")
    for k, m in table.items():
        print(f"{k:<12}{m['all']['MAE']:>7.2f}{m['present']['MAE']:>12.2f}{m['absent']['FPR_absent']:>6.2f}"
              f"{m['present_errors']['over_sum']:>7}{m['present_errors']['under_sum']:>7}")
    for k, c in comps.items():
        print(f"{k:<22} {c['diff']:+.2f} CI [{c['ci95'][0]:+.2f}, {c['ci95'][1]:+.2f}]")
    print("Tiêu chí:", criteria)
    print("Saved:", out)


if __name__ == "__main__":
    main()
