"""Bước 0, phần mô phỏng (v2 §5.0): áp bộ chọn P / PΔ / P-gate lên ứng viên đã lưu và cosine 45 tên. Chỉ đọc JSON.

Đầu ra: selection.jsonl (từng query: margin từng ứng viên, mẫu P / PΔ / P-gate, lý do loại/fallback), summary.json và
QUYẾT ĐỊNH theo luật dừng đã khóa (common.STOP_*). presence_status chỉ dùng để đếm mẫu số của luật dừng và để báo cáo,
không dùng để chọn mẫu.

  python experiments/p_delta/simulate_selector.py --mucca <MUCCA_1.0> --step0 results/countgdpp/p_delta_step0_dev_<stamp>
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--step0", required=True, help="Thư mục của step0_clip_scores.py")
    a = ap.parse_args()
    lock = C.check_lock()
    d = C.ROOT / a.step0
    if (d / "selection.jsonl").exists():
        raise SystemExit("Đã có selection.jsonl. Không ghi đè.")
    cfg = json.loads((d / "clip_config.json").read_text(encoding="utf-8"))
    if cfg["status"] != "STEP0_CLIP_OK":
        raise SystemExit("Phần CLIP của bước 0 chưa đạt. Dừng.")
    vocab, _ = C.vocabulary(a.mucca)
    clip = json.loads((d / "clip_scores.json").read_text(encoding="utf-8"))
    if clip["texts"] != vocab:
        raise SystemExit("Ngân hàng tên trong clip_scores.json khác ngân hàng đã khóa. Dừng.")
    group = C.super_category(a.mucca)
    man = {r["query_id"]: r for r in C.read_manifest()}
    out_rows = []
    for r in C.read_jsonl(C.CANDIDATES):
        q, cands = r["query_id"], r["candidates"]
        p = C.select_p(cands)
        if p != r["chosen"]["tau0.200"]:
            raise SystemExit(f"{q}: tái lập P khác lựa chọn đã lưu. Dừng.")
        info = C.margins(cands, clip["scores"][q], r["prompt"], vocab) if cands else []
        for x in info:
            x["reject_reason"] = C.reject_reason(x)
        pd = C.select_pdelta(info)
        pg = C.select_pgate(cands, len(pd))
        out_rows.append(dict(query_id=q, image_id=r["image_id"], prompt=r["prompt"], super_category=group[r["prompt"]],
                             presence_status=man[q]["presence_status"], n_candidates=len(cands), candidates=info,
                             b2=r["chosen"]["B2"], p=p, pdelta=pd, pgate=pg, k=len(pd), pdelta_fallback_b0=not pd,
                             same_pdelta_p=sorted(pd) == sorted(p), same_pdelta_pgate=sorted(pd) == sorted(pg)))

    wc = [x for x in out_rows if x["n_candidates"]]
    pres_wc = [x for x in wc if x["presence_status"] == "present"]
    same_p = sum(x["same_pdelta_p"] for x in wc)
    fb_pres = sum(x["pdelta_fallback_b0"] for x in pres_wc)
    diff_pg = sum(not x["same_pdelta_pgate"] for x in out_rows)
    stops = []
    if same_p >= C.STOP_SAME_AS_P:
        stops.append(f"PΔ = P ở {same_p}/{len(wc)} query có ứng viên (>= {C.STOP_SAME_AS_P})")
    if fb_pres >= C.STOP_FALLBACK_PRESENT:
        stops.append(f"PΔ fallback B0 ở {fb_pres}/{len(pres_wc)} query có mặt có ứng viên (>= {C.STOP_FALLBACK_PRESENT})")
    if diff_pg < C.STOP_MIN_DIFF_PGATE:
        stops.append(f"PΔ khác P-gate chỉ ở {diff_pg} query (< {C.STOP_MIN_DIFF_PGATE})")
    by_group = {}
    for x in pres_wc:
        g = by_group.setdefault(x["super_category"], dict(queries=0, fallback=0, changed_vs_p=0))
        g["queries"] += 1; g["fallback"] += x["pdelta_fallback_b0"]; g["changed_vs_p"] += not x["same_pdelta_p"]
    reasons = Counter(x["reject_reason"].split(":")[0] for r in wc for x in r["candidates"] if x["reject_reason"])
    losers = Counter(x["top_negative"] for r in wc for x in r["candidates"] if (x["reject_reason"] or "").startswith("loses_to"))
    summary = dict(
        status="STEP0_DECISION", decision="STOP" if stops else "RUN_STAGE2", stop_reasons=stops,
        protocol_sha256=lock["protocol_sha256"], n_queries=len(out_rows), n_with_candidates=len(wc), n_present_with_candidates=len(pres_wc),
        same_pdelta_p=same_p, pdelta_fallback_present=fb_pres, pdelta_ne_pgate=diff_pg,
        pdelta_ne_p_queries=[x["query_id"] for x in wc if not x["same_pdelta_p"]],
        k_distribution={"P": dict(Counter(len(x["p"]) for x in out_rows)), "PDelta": dict(Counter(x["k"] for x in out_rows))},
        stage2_runs={"P": sum(bool(x["p"]) for x in out_rows), "PDelta": sum(bool(x["pdelta"]) for x in out_rows)},
        absent_with_exemplars={"P": sum(bool(x["p"]) for x in out_rows if x["presence_status"] == "absent"),
                               "PDelta": sum(bool(x["pdelta"]) for x in out_rows if x["presence_status"] == "absent")},
        present_by_super_category=by_group, reject_reasons=dict(reasons), top_negative_when_rejected=dict(losers.most_common(15)),
        thresholds=dict(same_as_p=C.STOP_SAME_AS_P, fallback_present=C.STOP_FALLBACK_PRESENT, min_diff_pgate=C.STOP_MIN_DIFF_PGATE),
        clip_scores_sha256=C.sha(d / "clip_scores.json"), tool_sha256=C.sha(__file__))
    C.write_jsonl(d / "selection.jsonl", out_rows)
    C.write_json(d / "summary.json", summary)
    print(f"Query có ứng viên: {len(wc)} | PΔ = P: {same_p} | PΔ fallback (có mặt): {fb_pres}/{len(pres_wc)} | PΔ ≠ P-gate: {diff_pg}")
    print("k:", summary["k_distribution"], "| lượt 2:", summary["stage2_runs"], "| vắng mặt có mẫu:", summary["absent_with_exemplars"])
    print("Fallback theo nhóm (có mặt):", by_group)
    print("QUYẾT ĐỊNH:", summary["decision"], *stops, sep="\n  ")


if __name__ == "__main__":
    main()
