"""O0 phần 2 (bản 3 §5.1): dựng và KHÓA oracle_manifest_v3.json từ nhãn người đã nộp — CPU, chỉ đọc file, không nạp mô hình.

Chạy SAU summarize_human_eval.py (tổng hợp O0, một lần) và TRƯỚC O1. Tạo một lần; đã có thì dừng.
  Q_ok     = query có mặt có >= 1 crop hợp lệ gán single_target trong top-5
  O_top1   = crop hợp lệ rank nhỏ nhất; O_true = crop single_target hợp lệ rank nhỏ nhất
  Q_change = Q_ok có O_true khác O_top1; Q_same = phần còn lại
Báo coverage /40 (mọi query có mặt) và /37 (query có mặt có ứng viên), số ảnh riêng biệt của từng tập.

  python experiments/n_negative/make_oracle_manifest.py --labels results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv \
      --labeler-exposure "Triệu: ... (ghi đã mở / chưa mở blind_key.json, candidates.jsonl, selection.jsonl, output PΔ trước khi gán)"
"""
import argparse
import csv
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402

LABELS = ("single_target", "wrong_class", "multi_object", "uncertain")


def build(labels_path, key_path, exposure):
    key = {k["crop_id"]: k for k in json.loads(Path(key_path).read_text(encoding="utf-8"))}
    rows = list(csv.DictReader(open(labels_path, encoding="utf-8", newline="")))
    lab = {r["crop_id"]: r["label"].strip() for r in rows}
    if set(lab) != set(key):
        raise SystemExit("labels.csv: tập crop khác gói đã xuất. Dừng.")
    if any(v not in LABELS for v in lab.values()):
        raise SystemExit("labels.csv có crop chưa gán hoặc nhãn lạ. Dừng.")
    by_pid = {(k["query_id"], k["proposal_id"]): lab[c] for c, k in key.items()}
    man = {r["query_id"]: r for r in N.read_manifest()}
    cands = {r["query_id"]: r for r in N.read_jsonl(N.CANDIDATES)}
    present = [q for q in man if man[q]["presence_status"] == "present"]
    with_c = [q for q in present if cands.get(q, {}).get("candidates")]
    q_ok = []
    for q in with_c:
        valid = sorted((c for c in cands[q]["candidates"] if c["valid"]), key=lambda c: c["rank"])
        good = [c for c in valid if by_pid.get((q, c["proposal_id"])) == "single_target"]
        if not good:
            continue
        top1, true = valid[0], good[0]
        pick = lambda c: dict(proposal_id=c["proposal_id"], rank=c["rank"], box_xyxy=c["box_xyxy"], label=by_pid[(q, c["proposal_id"])])
        q_ok.append(dict(query_id=q, image_id=man[q]["image_id"], prompt=man[q]["prompt"], O_top1=pick(top1), O_true=pick(true),
                         in_Q_change=top1["proposal_id"] != true["proposal_id"],
                         reason=f"single_target hợp lệ rank nhỏ nhất = rank {true['rank']}; top-1 hợp lệ = rank {top1['rank']}"))
    imgs = lambda xs: len({x["image_id"] for x in xs})
    change = [x for x in q_ok if x["in_Q_change"]]; same = [x for x in q_ok if not x["in_Q_change"]]
    counts = dict(Q_present=len(present), Q_cand=len(with_c), Q_ok=len(q_ok), Q_change=len(change), Q_same=len(same),
                  images_Q_ok=imgs(q_ok), images_Q_change=imgs(change), images_Q_same=imgs(same),
                  coverage_over_present=f"{len(q_ok)}/{len(present)}", coverage_over_cand=f"{len(q_ok)}/{len(with_c)}")
    warn = []
    if 0 < len(q_ok) < 8:
        warn.append("0 < |Q_ok| < 8: mẫu nhỏ; 8 không phải ngưỡng power (bản 3 §5.2)")
    if not change:
        warn.append("Q_change rỗng: không có can thiệp thay mẫu thực sự")
    return dict(status="ORACLE_MANIFEST_V3", protocol=N.rel(N.PROTOCOL), created=datetime.datetime.now().isoformat(timespec="seconds"),
                labeler_exposure=exposure, counts=counts, warnings=warn, Q_ok=q_ok,
                Q_change=[x["query_id"] for x in change], Q_same=[x["query_id"] for x in same],
                note="Nhãn người chỉ dùng cho O1 (chẩn đoán có thông tin đúng). Không đưa sang runner N.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--labeler-exposure", required=True, help="Ghi rõ người gán đã mở những file nào trước khi gán (bản 3 §4)")
    a = ap.parse_args()
    N.check_lock()
    if N.ORACLE_MANIFEST.exists() or N.ORACLE_LOCK.exists():
        raise SystemExit("Đã có manifest O / ORACLE_LOCK.json. Không ghi đè.")
    if len(a.labeler_exposure.strip()) < 10:
        raise SystemExit("--labeler-exposure phải ghi cụ thể. Dừng.")
    labels = N.ROOT / a.labels
    key = N.HUMAN_EVAL_DIR / "blind_key.json"
    res = build(labels, key, a.labeler_exposure.strip())
    N.write_json(N.ORACLE_MANIFEST, res)
    N.write_json(N.ORACLE_LOCK, dict(status="ORACLE_LOCKED", locked_at=res["created"], sha256={
        N.rel(N.ORACLE_MANIFEST): N.sha(N.ORACLE_MANIFEST), N.rel(labels): N.sha(labels), N.rel(key): N.sha(key),
        N.rel(N.CANDIDATES): N.sha(N.CANDIDATES)}, tool_sha256=N.sha(__file__)))
    c = res["counts"]
    print(f"Q_ok {c['Q_ok']} (coverage {c['coverage_over_present']} có mặt; {c['coverage_over_cand']} có ứng viên), "
          f"Q_change {c['Q_change']} ({c['images_Q_change']} ảnh), Q_same {c['Q_same']}")
    for w in res["warnings"]:
        print("CẢNH BÁO:", w)
    print("Đã khóa:", N.rel(N.ORACLE_LOCK), "— commit cả hai file rồi mới chạy O1.")


if __name__ == "__main__":
    main()
