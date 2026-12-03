"""Bước 1 (v2 §5.2): tổng hợp nhãn người cho 198 crop dev SAU KHI nhãn đã nộp và khóa. Chỉ đọc file, không chạy mô hình.

Chỉ số (báo cùng nhau, kèm tử/mẫu số):
  - độ phủ nguồn: query có mặt có >= 1 single_target trong top-5
  - với từng bộ chọn (B2, P, và PΔ / P-gate nếu đưa --selection của bước 0):
      chất lượng mẫu (single_target / số mẫu được chọn ở query có mặt; uncertain nằm trong mẫu số),
      độ phủ bộ chọn (query có mặt chọn được >= 1 single_target), mẫu đúng bị bỏ, query vắng mặt vẫn chọn mẫu
  - đồng thuận (Cohen's kappa) nếu có --labels-subset của người gán thứ hai
  - phép đọc thăm dò (không chọn gì): thay đổi |lỗi| P − B0 theo nhóm "mẫu P đều single_target" / "có mẫu xấu"

  python experiments/p_delta/summarize_human_eval.py --key-dir results/countgdpp/p_delta_human_eval_dev_<stamp> \
      --labels <labels.csv> [--labels-subset <labels_subset.csv>] [--selection results/countgdpp/p_delta_step0_dev_<stamp>/selection.jsonl]
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

LABELS = ("single_target", "wrong_class", "multi_object", "uncertain")


def read_labels(path, expect):
    rows = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    lab = {r["crop_id"]: r["label"].strip() for r in rows}
    if set(lab) != set(expect):
        raise SystemExit(f"{path}: tập crop khác gói đã xuất. Dừng.")
    bad = [k for k, v in lab.items() if v not in LABELS]
    if bad:
        raise SystemExit(f"{path}: {len(bad)} crop chưa gán/nhãn lạ, ví dụ {bad[:5]}. Dừng.")
    return lab, sorted({r.get("labeler", "") for r in rows})


def kappa(a, b):
    keys = sorted(a)
    n = len(keys); po = sum(a[k] == b[k] for k in keys) / n
    ca, cb = Counter(a[k] for k in keys), Counter(b[k] for k in keys)
    pe = sum(ca[l] * cb[l] for l in LABELS) / (n * n)
    return dict(n=n, observed_agreement=po, kappa=(po - pe) / (1 - pe) if pe < 1 else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-dir", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--labels-subset")
    ap.add_argument("--selection", help="selection.jsonl của bước 0 (tùy chọn) để chấm thêm PΔ và P-gate")
    a = ap.parse_args()
    C.check_lock()
    key_dir = C.ROOT / a.key_dir
    out = key_dir / "summary.json"
    if out.exists():
        raise SystemExit("Đã có summary.json. Không ghi đè; nhãn đã khóa thì chỉ tổng hợp một lần.")
    key = {k["crop_id"]: k for k in json.loads((key_dir / "blind_key.json").read_text(encoding="utf-8"))}
    lab, labelers = read_labels(a.labels, key)
    by_pid = {(k["query_id"], k["proposal_id"]): lab[cid] for cid, k in key.items()}

    man = {r["query_id"]: r for r in C.read_manifest()}
    cands = {r["query_id"]: r for r in C.read_jsonl(C.CANDIDATES)}
    chosen = {"B2": {q: r["chosen"]["B2"] for q, r in cands.items()}, "P": {q: r["chosen"]["tau0.200"] for q, r in cands.items()}}
    if a.selection:
        sel = {r["query_id"]: r for r in C.read_jsonl(C.ROOT / a.selection)}
        chosen["PDelta"] = {q: sel[q]["pdelta"] for q in cands}
        chosen["P_gate"] = {q: sel[q]["pgate"] for q in cands}
        if any(sel[q]["p"] != chosen["P"][q] for q in cands):
            raise SystemExit("selection.jsonl: cột P khác candidates.jsonl. Dừng.")

    present = [q for q in cands if man[q]["presence_status"] == "present"]
    absent = [q for q in cands if man[q]["presence_status"] == "absent"]
    has_c = [q for q in present if cands[q]["candidates"]]
    good_src = [q for q in present if any(by_pid[(q, c["proposal_id"])] == "single_target" for c in cands[q]["candidates"])]
    res = dict(status="HUMAN_EVAL_DEV_EXPLORATORY", labelers=labelers, n_crops=len(key),
               label_counts=dict(Counter(lab.values())),
               label_counts_present=dict(Counter(by_pid[(q, c["proposal_id"])] for q in present for c in cands[q]["candidates"])),
               source_coverage=dict(num=len(good_src), den_present=len(present), den_present_with_candidates=len(has_c)), selectors={})
    for v, ch in chosen.items():
        picked = [(q, p) for q in present for p in ch[q]]
        cnt = Counter(by_pid[x] for x in picked)
        cov = [q for q in present if any(by_pid[(q, p)] == "single_target" for p in ch[q])]
        missed = [q for q in good_src if q not in cov]
        res["selectors"][v] = dict(
            exemplars_present=len(picked), label_counts=dict(cnt),
            strict_quality=dict(num=cnt["single_target"], den=len(picked), rate=cnt["single_target"] / len(picked) if picked else None),
            uncertain=cnt["uncertain"], selector_coverage=dict(num=len(cov), den=len(present)),
            good_available_but_not_chosen=missed, k_distribution=dict(Counter(len(ch[q]) for q in cands)),
            absent_with_exemplars=dict(queries=sum(bool(ch[q]) for q in absent), exemplars=sum(len(ch[q]) for q in absent), den=len(absent)))
    if a.labels_subset:
        sub = json.loads((key_dir / "export_config.json").read_text(encoding="utf-8"))["agreement_subset"]
        rows = list(csv.DictReader(open(a.labels_subset, encoding="utf-8", newline="")))
        b = {r["crop_id"]: r["label"].strip() for r in rows}
        if set(b) != set(sub):
            raise SystemExit("labels_subset.csv không đúng 40 crop đã định. Dừng.")
        res["agreement"] = kappa({k: lab[k] for k in sub}, b)

    # Phép đọc thăm dò: |lỗi| P − |lỗi| B0 theo chất lượng mẫu P (đếm thô, chưa F), từ bundle dev đã lưu
    bundle = json.loads(C.DEV_BUNDLE.read_text(encoding="utf-8"))
    cnt = {s: {r["query_id"]: len(r["scores"]) for r in bundle["sources"][s]} for s in ("B0", "tau0.200")}
    groups = {"all_single_target": [], "has_non_single": []}
    for q in present:
        if chosen["P"][q]:
            g = "all_single_target" if all(by_pid[(q, p)] == "single_target" for p in chosen["P"][q]) else "has_non_single"
            gt = int(man[q]["gt_count"])
            groups[g].append(abs(cnt["tau0.200"][q] - gt) - abs(cnt["B0"][q] - gt))
    res["exploratory_P_minus_B0_abs_error"] = {g: dict(n=len(v), mean=sum(v) / len(v) if v else None) for g, v in groups.items()}
    res["note"] = "Dev, thăm dò. Nhãn người chỉ để đánh giá, không đưa vào bộ chọn."
    res["inputs_sha256"] = {"labels": C.sha(a.labels), "blind_key": C.sha(key_dir / "blind_key.json"), "candidates": C.sha(C.CANDIDATES)}
    res["tool_sha256"] = C.sha(__file__)
    C.write_json(out, res)

    print(f"Nguồn: {len(good_src)}/{len(present)} query có mặt có >= 1 single_target trong top-5")
    print(f"{'bộ chọn':<8}{'single/mẫu':>12}{'tỉ lệ':>8}{'phủ':>8}{'bỏ sót':>8}{'vắng mặt chọn':>15}")
    for v, s in res["selectors"].items():
        q = s["strict_quality"]
        print(f"{v:<8}{q['num']:>5}/{q['den']:<6}{(q['rate'] or 0):>8.1%}{s['selector_coverage']['num']:>4}/{s['selector_coverage']['den']:<3}"
              f"{len(s['good_available_but_not_chosen']):>8}{s['absent_with_exemplars']['queries']:>15}")
    if "agreement" in res:
        print("Đồng thuận:", res["agreement"])
    print("Thăm dò |lỗi| P − B0:", res["exploratory_P_minus_B0_abs_error"])
    print("Saved:", out)


if __name__ == "__main__":
    main()
