"""PΔ (đề xuất reports/HUONG_THU_P_DELTA_V2_20261203.md): hằng số, ngân hàng tên lớp và ba bộ chọn P / PΔ / P-gate.

Chỉ dùng thư viện chuẩn để chạy được cả trên máy cá nhân lẫn Kaggle. Không đọc GT để chọn mẫu.
Không sửa file cũ; chỉ import từ experiments/countgdpp khi cần.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CG = ROOT / "experiments/countgdpp"
DEV_RUN = ROOT / "results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5"           # run P/B2 dev gốc (M = 5)
CANDIDATES = DEV_RUN / "candidates.jsonl"
DEV_BUNDLE = ROOT / "results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5_offline_T/bundle.json"
XY_CACHE = ROOT / "results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json"
FREEZE = ROOT / "results/countgdpp/freeze_v2_20261111.json"
META = CG / "dev_test_v2/selection_meta.json"
DEV_INPUTS = CG / "dev_test_v2/dev/inputs.jsonl"
DEV_MANIFEST = CG / "dev_test_v2/dev/manifest.csv"
PROTOCOL = ROOT / "reports/HUONG_THU_P_DELTA_V2_20261203.md"
LOCK = Path(__file__).with_name("PROTOCOL_LOCK.json")

SHA_ANN = "95d9908c367d43184fb1bda392b173107793f90b4595ba74e7e61c3cdbf2eb3f"       # MUCCA annotations.json
SHA_CLASSES = "4a9daeaef21b27e13db42c986a397fb97035f886d0094ea55bc409be1a9b355d"   # MUCCA class_mapping.json

TAU_PSEUDO = 0.20      # ngưỡng cosine của P gốc (freeze v2)
MAX_PSEUDO = 3
M = 5
SEED = 331
N_BOOT = 5000
TOL_CLIP = 1e-3        # sai số cho phép khi so cosine giữa hai lần tính
TOL_BOX = 1e-3         # px, khi khớp ứng viên với khung B0 của cache

# Luật dừng bước 0 (v2 §5.0) — khóa trước khi chạy
STOP_SAME_AS_P = 37          # PΔ = P ở >= 37 / 41 query có ứng viên -> dừng
STOP_FALLBACK_PRESENT = 34   # PΔ fallback ở >= 34 / 37 query có mặt có ứng viên -> dừng
STOP_MIN_DIFF_PGATE = 5      # PΔ khác P-gate ở < 5 query -> dừng


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path, rows):
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_manifest(path=DEV_MANIFEST):
    return list(csv.DictReader(open(path, encoding="utf-8", newline="")))


def check_lock():
    """Bản khai báo v2 phải đúng hash đã khóa; trả về nội dung PROTOCOL_LOCK.json."""
    if not LOCK.exists():
        raise SystemExit("Chưa có PROTOCOL_LOCK.json: bản khai báo v2 chưa khóa. Dừng.")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    got = sha(PROTOCOL)
    if got != lock["protocol_sha256"]:
        raise SystemExit(f"Bản khai báo v2 đã đổi sau khi khóa ({got} != {lock['protocol_sha256']}). Dừng.")
    for rel, digest in lock.get("input_sha256", {}).items():
        if sha(ROOT / rel) != digest:
            raise SystemExit(f"Sai hash đầu vào đã khóa: {rel}. Dừng.")
    return lock


def vocabulary(mucca):
    """45 tên lớp MUCCA sau prompt_fix của selection_meta (cigaretts->cigarettes, sheeps->sheep), sắp xếp chữ cái."""
    mucca = Path(mucca)
    if sha(mucca / "class_mapping.json") != SHA_CLASSES:
        raise SystemExit("Sai hash class_mapping.json của MUCCA. Dừng.")
    fix = json.loads(META.read_text(encoding="utf-8"))["prompt_fix"]
    raw = sorted(set(json.loads((mucca / "class_mapping.json").read_text(encoding="utf-8")).values()))
    vocab = sorted(fix.get(n, n) for n in raw)
    if len(vocab) != 45 or len(set(vocab)) != 45:
        raise SystemExit("Ngân hàng tên lớp không đủ 45 tên khác nhau. Dừng.")
    return vocab, fix


def super_category(mucca):
    """Tên lớp (đã sửa) -> siêu nhóm, lấy từ selection_meta (dùng để báo fallback theo nhóm, không dùng để chọn)."""
    meta = json.loads(META.read_text(encoding="utf-8"))
    fix = meta["prompt_fix"]
    return {fix.get(n, n): g for g, names in meta["super_categories"].items() for n in names}


# ---------------------------------------------------------------- bộ chọn
def select_p(cands, tau=TAU_PSEUDO, maximum=MAX_PSEUDO):
    """P gốc = pseudo_clip_verifier.choose: hợp lệ, cosine đích >= tau, giữ thứ tự CountGD++ (rank), lấy tối đa 3."""
    return [c["proposal_id"] for c in cands if c["valid"] and c["clip_cosine"] is not None and c["clip_cosine"] >= tau][:maximum]


def margins(cands, cos, target, vocab):
    """cos[proposal_id][text] -> cosine. Trả mỗi ứng viên: cosine đích, lớp đối chứng mạnh nhất, margin."""
    if target not in vocab:
        raise SystemExit(f"Query '{target}' không có trong ngân hàng tên lớp. Dừng (không tự suy ra lớp).")
    out = []
    for c in cands:
        row = dict(proposal_id=c["proposal_id"], rank=c["rank"], countgd_score=c["countgd_score"], valid=c["valid"])
        if c["valid"]:
            s = cos[str(c["proposal_id"])]
            neg = max((t for t in vocab if t != target), key=lambda t: (s[t], t))
            row.update(target_cos=s[target], top_negative=neg, top_negative_cos=s[neg], margin=s[target] - s[neg])
        else:
            row.update(target_cos=None, top_negative=None, top_negative_cos=None, margin=None)
        out.append(row)
    return out


def select_pdelta(info, tau=TAU_PSEUDO, maximum=MAX_PSEUDO):
    """PΔ: hợp lệ, cosine đích >= tau, margin > 0; xếp margin giảm, rồi điểm CountGD++ giảm, rồi proposal_id tăng."""
    ok = [x for x in info if x["valid"] and x["target_cos"] >= tau and x["margin"] > 0]
    ok.sort(key=lambda x: (-x["margin"], -x["countgd_score"], x["proposal_id"]))
    return [x["proposal_id"] for x in ok[:maximum]]


def reject_reason(x, tau=TAU_PSEUDO):
    if not x["valid"]:
        return "invalid_box"
    if x["target_cos"] < tau:
        return "target_cos_below_0.20"
    if x["margin"] <= 0:
        return f"loses_to:{x['top_negative']}"
    return None


def select_pgate(cands, k, tau=TAU_PSEUDO):
    """P-gate (v2 §4): cùng k với PΔ; lấy k ứng viên đầu tiên của danh sách P (hợp lệ, cosine >= 0.20) theo thứ tự CountGD++.
    Vì tập nhận của PΔ nằm trong tập nhận của P nên luôn đủ k ứng viên."""
    pool = [c["proposal_id"] for c in cands if c["valid"] and c["clip_cosine"] is not None and c["clip_cosine"] >= tau]
    if k > len(pool):
        raise SystemExit("P-gate không đủ ứng viên — vi phạm giả định thiết kế. Dừng.")
    return pool[:k]
