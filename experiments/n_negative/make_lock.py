"""Tạo PROTOCOL_LOCK.json cho hướng O → N bản 3 — CPU, chỉ đọc và băm file. Tạo một lần; đã có thì dừng.

Khóa (sha256 nguyên byte, các file đặt -text trong .gitattributes): bản 3, protocol_v3.json, negative_names_v3.json, code experiments/n_negative/*.py,
dữ liệu dev đã khóa, candidates / predictions / bundle dev gốc, freeze v2, audit checkpoint.
Khóa thêm (sha256 sau chuẩn hóa LF) code cũ được import mà không đặt -text: helper experiments/countgdpp/*.py.
Notebook không nằm trong khóa (chỉ là vỏ chạy; notebook kiểm khóa trước khi chạy).

  python experiments/n_negative/make_lock.py
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402

RAW = [N.PROTOCOL, N.PROTOCOL_JSON, N.NEG_NAMES, *sorted(N.HERE.glob("*.py")),
       N.DEV_INPUTS, N.DEV_MANIFEST, N.META, N.CANDIDATES, N.REF_B2, N.REF_P, N.DEV_BUNDLE, N.FREEZE,
       N.ROOT / "experiments/p_delta/common.py", N.CG / "p4_clip_score.py",
       N.HUMAN_EVAL_DIR / "blind_key.json", N.HUMAN_EVAL_DIR / "export_config.json"]
LF = [N.CG / f for f in ("run_b0_batch.py", "run_b2_pilot.py", "run_b2_verified_pseudo.py", "pseudo_clip_verifier.py", "apply_freeze_v2.py")]
LF += [N.CHECKPOINT_AUDIT]


def main():
    if N.LOCK.exists():
        raise SystemExit("Đã có PROTOCOL_LOCK.json. Không ghi đè: muốn đổi thiết kế thì viết bản mới và khóa lại.")
    proto = json.loads(N.PROTOCOL_JSON.read_text(encoding="utf-8"))
    lock = dict(status="LOCKED", locked_at=datetime.datetime.now().isoformat(timespec="seconds"),
                protocol=N.rel(N.PROTOCOL), decisions_record=proto["decisions_record"],
                note=("Khóa trước khi chạy bất kỳ suy luận O/N nào. Assistant ghi; không ký thay. Checklist §11 bản 3 chưa tick. "
                      "Muốn đổi mặc định (bảng đồng nghĩa, ngân sách...) thì sửa protocol_v3.json, dựng lại negative_names_v3.json, "
                      "xóa file khóa này và khóa lại TRƯỚC khi chạy Kaggle."),
                sha256={N.rel(p): N.sha(p) for p in RAW if p != N.HERE / "make_lock.py"},
                sha256_lf={N.rel(p): N.sha_lf(p) for p in LF})
    N.write_json(N.LOCK, lock)
    N.check_lock()
    print(f"Đã khóa {len(lock['sha256'])} file nguyên byte + {len(lock['sha256_lf'])} file chuẩn hóa LF -> {N.rel(N.LOCK)}")


if __name__ == "__main__":
    main()
