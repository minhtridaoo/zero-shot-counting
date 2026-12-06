"""Hướng O → N bản 3 (reports/HUONG_THU_N_NEGATIVE_V3_20261205.md): hằng số, khóa, tên âm, bộ chọn mẫu dương/âm.

Chỉ dùng thư viện chuẩn để chạy được cả trên máy cá nhân (không có numpy/torch) lẫn Kaggle.
Không sửa file cũ. Chỉ import hàm thuần từ experiments/p_delta/common.py (file đó chỉ định nghĩa hằng số và hàm).
Runner N không có đường nào đọc nhãn người, GT count hay presence_status (bản 3 §4, §8.6).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p_delta"))
import common as PD  # noqa: E402  (p_delta/common.py — chỉ dùng hàm thuần, không gọi check_lock của PΔ)

ROOT = PD.ROOT
CG = PD.CG
PROTOCOL = ROOT / "reports/HUONG_THU_N_NEGATIVE_V3_20261205.md"
PROTOCOL_JSON = HERE / "protocol_v3.json"
NEG_NAMES = HERE / "negative_names_v3.json"
LOCK = HERE / "PROTOCOL_LOCK.json"
ORACLE_LOCK = HERE / "ORACLE_LOCK.json"
ORACLE_MANIFEST = HERE / "oracle_manifest_v3.json"
HUMAN_EVAL_DIR = ROOT / "results/countgdpp/p_delta_human_eval_dev_20261203_1651"

# Đầu vào dùng lại (đã có trong repo)
DEV_INPUTS, DEV_MANIFEST, META = PD.DEV_INPUTS, PD.DEV_MANIFEST, PD.META
DEV_RUN, CANDIDATES, DEV_BUNDLE, FREEZE = PD.DEV_RUN, PD.CANDIDATES, PD.DEV_BUNDLE, PD.FREEZE
REF_B2 = DEV_RUN / "predictions_B2.jsonl"
REF_P = DEV_RUN / "predictions_tau0.200.jsonl"
CHECKPOINT_AUDIT = ROOT / "results/countgdpp/checkpoint_audit_2026-10-14.json"

# Hằng số bản 3 (§5.2, §6.3, §7.3)
TAU = 0.23                 # ngưỡng score chọn mẫu và ngưỡng cuối gốc
MAX_PER_CLASS = 3          # tối đa 3 mẫu mỗi lớp (dương / mỗi lớp âm)
SEED_MODEL = 42            # seed suy luận như các run trước
SEED_NAMES = "20261204"    # chuỗi seed cho N0-rand (SHA-256)
SEED_BOOT = 20261204
N_BOOT = 10000
GAP = 0.30                 # ngưỡng thực dụng MAE
PRESENT_SLACK = 0.25       # guardrail MAE có mặt
N_RAND = 2                 # số tên âm ngẫu nhiên mỗi query
GPU_BUDGET_MIN = 60        # trần phút suy luận cho mỗi chế độ (sau cài môi trường)
TOL_BOX, TOL_SCORE = 1e-3, 1e-5

SPECIAL_IDS = {0, 101, 102, 1012, 1029}   # [PAD], [CLS], [SEP], ".", "?" — loại khỏi score chọn mẫu (§6.3 bước 2)
DOT_ID = 1012
EXEMPLAR_ID = 1008                        # token "*" CountGD++ chèn cho mỗi exemplar

N_VARIANTS = ("B0", "B2", "P", "N0_img", "N0_rand", "N_plus", "N_pm")
O_VARIANTS = ("B0", "O_top1", "O_true")

sha = PD.sha
read_jsonl, write_jsonl, write_json, read_manifest = PD.read_jsonl, PD.write_jsonl, PD.write_json, PD.read_manifest


def sha_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


# ---------------------------------------------------------------- khóa
def check_lock(need_names=True):
    """Bản 3, protocol_v3.json, danh sách tên âm và đầu vào phải đúng hash đã khóa. Trả nội dung PROTOCOL_LOCK.json."""
    if not LOCK.exists():
        raise SystemExit("Chưa có experiments/n_negative/PROTOCOL_LOCK.json: giao thức chưa khóa. Dừng.")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    for rel_path, digest in lock["sha256"].items():
        if not need_names and rel_path.endswith("negative_names_v3.json"):
            continue
        got = sha(ROOT / rel_path)
        if got != digest:
            raise SystemExit(f"Sai hash đã khóa: {rel_path} ({got[:12]} != {digest[:12]}). Dừng.")
    for rel_path, digest in lock.get("sha256_lf", {}).items():
        got = sha_lf(ROOT / rel_path)
        if got != digest:
            raise SystemExit(f"Sai hash (chuẩn hóa xuống dòng LF) đã khóa: {rel_path}. Dừng.")
    return lock


def sha_lf(path):
    """sha256 sau khi đưa xuống dòng về LF — cho file code cũ không đặt -text (Windows CRLF, Kaggle/Linux LF)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_oracle_lock():
    if not ORACLE_LOCK.exists():
        raise SystemExit("Chưa có ORACLE_LOCK.json: manifest O chưa khóa (chạy make_oracle_manifest.py sau khi nhãn đã nộp). Dừng.")
    ol = json.loads(ORACLE_LOCK.read_text(encoding="utf-8"))
    for rel_path, digest in ol["sha256"].items():
        if sha(ROOT / rel_path) != digest:
            raise SystemExit(f"Sai hash manifest O / nhãn đã khóa: {rel_path}. Dừng.")
    return ol


# ---------------------------------------------------------------- tên âm (§6.2)
def prompt_fix():
    return json.loads(META.read_text(encoding="utf-8"))["prompt_fix"]


def vocabulary_from_meta():
    """45 tên lớp từ super_categories của selection_meta (đã áp prompt_fix), sắp chữ cái.
    Kaggle dùng PD.vocabulary(mucca) để đối chiếu với class_mapping.json của MUCCA; hai cách phải trùng."""
    meta = json.loads(META.read_text(encoding="utf-8"))
    fix = meta["prompt_fix"]
    vocab = sorted({fix.get(n, n) for names in meta["super_categories"].values() for n in names})
    if len(vocab) != 45:
        raise SystemExit(f"Ngân hàng tên có {len(vocab)} tên, cần 45. Dừng.")
    return vocab


def n0_img_names(rows, row, fix, exclude):
    """Tên query còn lại của cùng ảnh (input-only), áp prompt_fix, bỏ tên đích và tên trong bảng loại, sắp chữ cái."""
    target = fix.get(row["prompt"], row["prompt"])
    names = {fix.get(r["prompt"], r["prompt"]) for r in rows if r["image_id"] == row["image_id"] and r["query_id"] != row["query_id"]}
    bad = set(exclude.get(target, [])) | {target}
    return sorted(n for n in names if n not in bad)


def n0_rand_names(row, vocab, fix, exclude, k=N_RAND, seed=SEED_NAMES):
    """§6.2: SHA-256 của "seed|image_id|query_id|target|c", sắp digest tăng (hòa theo tên), lấy k tên đầu, rồi sắp chữ cái."""
    target = fix.get(row["prompt"], row["prompt"])
    bad = set(exclude.get(target, [])) | {target}
    pool = [c for c in vocab if c not in bad]
    keyed = sorted(pool, key=lambda c: (sha_text(f"{seed}|{row['image_id']}|{row['query_id']}|{target}|{c}"), c))
    return sorted(keyed[:k])


# ---------------------------------------------------------------- token và bộ chọn (§6.3)
def token_groups(ids):
    """Chia input_ids theo dấu "." (1012): nhóm 0 = tên đích, nhóm i = tên âm thứ i.
    Mỗi nhóm trả các vị trí token chữ thật (bỏ SPECIAL_IDS và token exemplar 1008)."""
    groups, cur = [], []
    for pos, t in enumerate(ids):
        if t == DOT_ID:
            groups.append(cur)
            cur = []
        elif t not in SPECIAL_IDS and t != EXEMPLAR_ID:
            cur.append(pos)
    return [g for g in groups]


def exemplar_counts(ids):
    """Số token exemplar (1008) trong từng nhóm (trước mỗi dấu ".")."""
    out, n = [], 0
    for t in ids:
        if t == DOT_ID:
            out.append(n)
            n = 0
        elif t == EXEMPLAR_ID:
            n += 1
    return out


def cxcywh_to_xyxy(b, width, height):
    cx, cy, w, h = b[0] * width, b[1] * height, b[2] * width, b[3] * height
    x0, y0 = min(max(cx - w / 2, 0), width), min(max(cy - h / 2, 0), height)
    x1, y1 = min(max(cx + w / 2, 0), width), min(max(cy + h / 2, 0), height)
    return [x0, y0, x1, y1]


def class_scores(scores, groups):
    """scores: list[proposal][token] (sigmoid). Trả list[proposal][lớp] = max score trên token chữ của lớp đó."""
    out = []
    for row in scores:
        out.append([max(row[i] for i in g) if g else float("-inf") for g in groups])
    return out


def select_exemplars(scores, boxes, ids, image_size, n_classes, tau=TAU, maximum=MAX_PER_CLASS):
    """Bộ chọn mẫu dương/âm của họ N (§6.3), trên raw của forward N0-img (tên đích + các tên âm, chưa có exemplar).

    Proposal đủ điều kiện cho lớp c khi: box hợp lệ, s_c > tau, và s_c lớn hơn score của MỌI lớp khác (hòa thì loại).
    Xếp s_c giảm, hòa theo proposal_id tăng; lấy tối đa `maximum` mỗi lớp. Một proposal chỉ thuộc một lớp.
    Trả dict(per_class=[[proposal...]...], rejected=Counter-like dict, groups=...)."""
    groups = token_groups(ids)
    if len(groups) != n_classes:
        raise ValueError(f"Số nhóm token {len(groups)} khác số lớp {n_classes} (1 đích + {n_classes - 1} âm). Dừng.")
    if any(not g for g in groups):
        raise ValueError("Có lớp không có token chữ nào. Dừng.")
    cs = class_scores(scores, groups)
    width, height = image_size
    per_class = [[] for _ in range(n_classes)]
    rejected = {"invalid_box": 0, "below_tau": 0, "tie": 0}
    for pid, (s, b) in enumerate(zip(cs, boxes)):
        best = max(s)
        if best <= tau:
            rejected["below_tau"] += 1
            continue
        winners = [c for c, v in enumerate(s) if v == best]
        if len(winners) > 1:
            rejected["tie"] += 1
            continue
        box = cxcywh_to_xyxy(b, width, height)
        if not (box[2] > box[0] and box[3] > box[1]):
            rejected["invalid_box"] += 1
            continue
        c = winners[0]
        others = max((v for j, v in enumerate(s) if j != c), default=float("-inf"))
        per_class[c].append(dict(proposal_id=pid, score=s[c], margin=s[c] - others, box_xyxy=box))
    for c in range(n_classes):
        per_class[c].sort(key=lambda x: (-x["score"], x["proposal_id"]))
        per_class[c] = per_class[c][:maximum]
    used = [x["proposal_id"] for lst in per_class for x in lst]
    if len(used) != len(set(used)):
        raise ValueError("Một proposal vừa là mẫu của hai lớp. Dừng.")
    return dict(per_class=per_class, rejected=rejected, n_groups=len(groups))


def negative_entries(neg_boxes_per_class, image):
    """Một entry cho MỖI tên âm, đúng thứ tự (entry rỗng nếu lớp đó không có mẫu) — §6.3 bước 7.
    Exemplar âm thứ i được CountGD++ gắn vào tên âm thứ i qua nhãn nhóm ind + 1 (groundingdino_app.py:498-521)."""
    return [{"image": image, "points": [[b[0], b[1], 2.0, b[2], b[3], 3.0] for b in boxes]} for boxes in neg_boxes_per_class]
