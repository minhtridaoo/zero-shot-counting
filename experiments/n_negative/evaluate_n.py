"""Chấm họ N (bản 3 §7) — CPU, chỉ đọc file. Gộp các shard của run_n_negative.py, áp F ĐÃ KHÓA cho C6 / P+F (không fit lại).

Kiểm trước: run hoàn tất và đúng khóa; B0 / B2 / P chạy lại trùng số khung và cosine CLIP (< 1e-3) với bundle dev gốc. Lệch thì dừng.
Thiếu query ở nhánh nào thì nhánh đó không có metric và mọi tiêu chí dùng nó là INSUFFICIENT (không bỏ query để có bảng đạt).
Bootstrap ghép cặp theo ảnh: 10.000 lần, seed 20261204. Tiêu chí §7.4: PASS / FAIL / INSUFFICIENT (AND: có điều kiện sai -> FAIL).

  python experiments/n_negative/evaluate_n.py --runs results/countgdpp/n_negative_dev_kaggle_2xt4_<stamp>_g0 \
      results/countgdpp/n_negative_dev_kaggle_2xt4_<stamp>_g1 --out results/countgdpp/n_negative_dev_kaggle_2xt4_<stamp>_eval
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402

sys.path.insert(0, str(N.CG))
from apply_freeze_v2 import counts_for, metrics, bootstrap  # noqa: E402  (chỉ import)

PASS, FAIL, INS = "PASS", "FAIL", "INSUFFICIENT"


def all_of(conds):
    vals = list(conds)
    if any(v is False for v in vals):
        return FAIL
    if any(v is None for v in vals):
        return INS
    return PASS


def load_runs(runs, lock, check_lock_hash=True):
    man = N.read_manifest()
    qids = [r["query_id"] for r in man]
    rows, cfgs = {v: {} for v in N.N_VARIANTS}, []
    for run in runs:
        d = N.ROOT / run
        cfg = json.loads((d / "run_config.json").read_text(encoding="utf-8"))
        if check_lock_hash and cfg.get("lock_sha256") != N.sha(N.LOCK):
            raise SystemExit(f"{run}: chạy với khóa khác PROTOCOL_LOCK.json hiện tại. Dừng.")
        cfgs.append(cfg)
        for v in N.N_VARIANTS:
            p = d / f"predictions_{v}.jsonl"
            for r in (N.read_jsonl(p) if p.exists() else []):
                if r["query_id"] in rows[v]:
                    raise SystemExit(f"Trùng query {r['query_id']} giữa các shard. Dừng.")
                rows[v][r["query_id"]] = r
    complete = {v: set(rows[v]) == set(qids) for v in N.N_VARIANTS}
    return man, qids, rows, cfgs, complete


def evaluate(man, qids, rows, cfgs, complete, n_boot=N.N_BOOT):
    src = {v: {q: dict(query_id=q, image_id=r["image_id"], boxes=r["final_boxes"], scores=r["final_scores"], clip=r["final_clip"])
               for q, r in rows[v].items()} for v in N.N_VARIANTS if complete[v]}
    # B0 / B2 / P phải trùng bundle dev gốc (số khung + cosine CLIP khung cuối)
    old = {k: {r["query_id"]: r for r in rs} for k, rs in json.loads(N.DEV_BUNDLE.read_text(encoding="utf-8"))["sources"].items()}
    worst = 0.
    for v, k in (("B0", "B0"), ("B2", "B2"), ("P", "tau0.200")):
        if v not in src:
            continue
        for q in qids:
            n, o = src[v][q], old[k][q]
            if len(n["scores"]) != len(o["scores"]):
                raise SystemExit(f"{v} {q}: số khung khác bundle gốc. Dừng.")
            if n["clip"]:
                worst = max(worst, max(abs(x - y) for x, y in zip(n["clip"], o["clip"])))
    if worst >= N.PD.TOL_CLIP:
        raise SystemExit(f"Cosine CLIP khung cuối lệch bundle gốc {worst:.2e}. Dừng.")

    fz = json.loads(N.FREEZE.read_text(encoding="utf-8"))
    counts = {v: counts_for(dict(filter=None), src[v]) for v in src}
    if "B0" in src:
        counts["C6"] = counts_for(fz["companions_report_only"]["C6 = B0+F"], src["B0"])
    if "P" in src:
        counts["P+F"] = counts_for(fz["main"], src["P"])
    table = {k: metrics(c, man) for k, c in counts.items()}
    strata = json.loads(N.META.read_text(encoding="utf-8"))["strata"]
    kind = {img: s.split(":")[0] for s, imgs in strata.items() for img in imgs}
    pres = [r for r in man if r["presence_status"] == "present"]
    for k, c in counts.items():
        e = [c[r["query_id"]] - int(r["gt_count"]) for r in pres]
        table[k]["present_errors"] = dict(signed_mean=sum(e) / len(e), over_sum=sum(x for x in e if x > 0), under_sum=-sum(x for x in e if x < 0))
        table[k]["by_pair_type"] = {}
        for pt in ("distinct", "confusable"):
            sub = [r for r in man if kind.get(r["image_id"]) == pt]
            if sub:
                m = metrics(c, sub); m["n_images"] = len({r["image_id"] for r in sub}); table[k]["by_pair_type"][pt] = m

    proto = json.loads(N.PROTOCOL_JSON.read_text(encoding="utf-8"))["contrasts_n"]
    pairs = [tuple(proto["primary"]), tuple(proto["ablation_negative_exemplar"]), tuple(proto["ablation_positive_exemplar"]),
             *map(tuple, proto["text_secondary"]), *map(tuple, proto["practical_secondary"])]
    comps = {}
    for x, y in pairs:
        if x in counts and y in counts:
            b = bootstrap(counts[y], counts[x], man, n=n_boot, seed=N.SEED_BOOT)   # diff = MAE(x) − MAE(y)
            b["ci_contains_0"] = b["ci95"][0] <= 0 <= b["ci95"][1]
            comps[f"{x} - {y}"] = b
        else:
            comps[f"{x} - {y}"] = INS

    mae = lambda k: table[k]["all"]["MAE"] if k in table else None
    def gap(x, y):
        return None if mae(x) is None or mae(y) is None else mae(x) - mae(y) <= -N.GAP
    def guard(x, y):
        if x not in table or y not in table:
            return None
        X, Y = table[x], table[y]
        return (X["present"]["MAE"] <= Y["present"]["MAE"] + N.PRESENT_SLACK and X["absent"]["FPR_absent"] <= Y["absent"]["FPR_absent"]
                and X["absent"]["MeanAbsentCount"] <= Y["absent"]["MeanAbsentCount"])
    def note(x, y, state):
        c = comps.get(f"{x} - {y}")
        if state == PASS and isinstance(c, dict) and c["ci_contains_0"]:
            return "tín hiệu chưa chắc (CI 95% chứa 0)"
        return None
    main_s = all_of([gap("N_pm", "N0_img"), guard("N_pm", "N0_img")])
    neg_s = all_of([gap("N_pm", "N_plus"), guard("N_pm", "N_plus")])
    prac_s = all_of([gap("N_pm", "N0_img"), guard("N_pm", "N0_img"), gap("N_pm", "C6"), guard("N_pm", "C6"), gap("N_pm", "P+F"), guard("N_pm", "P+F")])
    if mae("N0_img") is None or mae("B0") is None:
        text_s = INS
    elif mae("N0_img") < mae("B0") and FAIL in (main_s, neg_s):
        text_s = PASS
    elif mae("N0_img") < mae("B0") and INS in (main_s, neg_s):
        text_s = INS
    else:
        text_s = FAIL
    g = guard("N_pm", "N0_img")
    trade = None if g is None else bool(mae("N_pm") < mae("N0_img") and not g)
    criteria = dict(
        main_signal=dict(state=main_s, rule="MAE(N±) − MAE(N0-img) ≤ −0.30 và guardrail so N0-img", note=note("N_pm", "N0_img", main_s)),
        negative_exemplar_signal=dict(state=neg_s, rule="MAE(N±) − MAE(N+) ≤ −0.30 và guardrail so N+", note=note("N_pm", "N_plus", neg_s)),
        practical_signal=dict(state=prac_s, rule="main_signal và N± hơn cả C6, P+F ≥ 0.30 MAE, guardrail so từng mốc"),
        text_only_signal=dict(state=text_s, rule="N0-img tốt hơn B0 nhưng main hoặc negative_exemplar không đạt"),
        tradeoff=dict(flag=trade, rule="MAE(N±) < MAE(N0-img) nhưng vi phạm guardrail so N0-img"),
        incomplete_variants=[v for v, ok in complete.items() if not ok])

    stats = {}
    for v in N.N_VARIANTS:
        rs = list(rows[v].values())
        if not rs:
            continue
        ms = [r.get("ms") or r.get("stage2_ms") for r in rs if (r.get("ms") or r.get("stage2_ms"))]
        stats[v] = dict(n_queries=len(rs), stage2_runs=sum(bool(r["stage2_executed"]) for r in rs),
                        fallback=dict((f, sum(r.get("fallback") == f for r in rs)) for f in sorted({r.get("fallback") for r in rs if r.get("fallback")})),
                        n_pos_distribution={str(k): sum(r.get("n_pos", 0) == k for r in rs) for k in range(4)},
                        n_neg_total=sum(sum(r.get("n_neg") or []) for r in rs),
                        mean_ms=sum(ms) / len(ms) if ms else None,
                        max_peak_gpu_mb=max((r.get("peak_gpu_mb") or 0) for r in rs))
    return dict(summary=table, comparisons_image_bootstrap=comps, criteria=criteria, exemplar_and_runtime=stats,
                clip_replay_max_abs_diff=worst, per_query_counts=counts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lock = N.check_lock()
    out = N.ROOT / a.out
    if out.exists():
        raise SystemExit("Đã có thư mục chấm. Không ghi đè.")
    man, qids, rows, cfgs, complete = load_runs(a.runs, lock)
    res = evaluate(man, qids, rows, cfgs, complete)
    out.mkdir(parents=True)
    N.write_json(out / "result.json", dict(
        status="N_NEGATIVE_DEV_EXPLORATORY", scope="chỉ dev tái sử dụng; không thay kết quả chính P+F; không chạy test",
        protocol=N.rel(N.PROTOCOL), lock_sha256=N.sha(N.LOCK), runs=a.runs, run_status=[c.get("status") for c in cfgs],
        devices=[c.get("device") for c in cfgs], elapsed_minutes=[c.get("elapsed_minutes") for c in cfgs],
        peak_gpu_memory_mb=[c.get("peak_gpu_memory_mb") for c in cfgs], empty_entry_contract=[c.get("empty_entry_contract") for c in cfgs],
        freeze_sha256=N.sha(N.FREEZE), tool_sha256=N.sha(__file__), **res))
    t = res["summary"]
    print(f"{'cách':<9}{'MAE':>7}{'RMSE':>7}{'có mặt':>8}{'FPR':>6}{'TB vắng':>8}{'thừa':>6}{'thiếu':>6}")
    for k, m in t.items():
        print(f"{k:<9}{m['all']['MAE']:>7.2f}{m['all']['RMSE']:>7.2f}{m['present']['MAE']:>8.2f}{m['absent']['FPR_absent']:>6.2f}"
              f"{m['absent']['MeanAbsentCount']:>8.2f}{m['present_errors']['over_sum']:>6}{m['present_errors']['under_sum']:>6}")
    for k, c in res["comparisons_image_bootstrap"].items():
        print(f"{k:<16} " + (f"{c['diff']:+.2f} CI [{c['ci95'][0]:+.2f}; {c['ci95'][1]:+.2f}] tốt/kém/bằng {c['better']}/{c['worse']}/{c['same']}"
                             if isinstance(c, dict) else c))
    for k, c in res["criteria"].items():
        print(f"{k}: {c}")
    print("Saved:", out)


if __name__ == "__main__":
    main()
