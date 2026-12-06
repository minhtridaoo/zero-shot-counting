"""Dựng negative_names_v3.json (bản 3 §6.2) — CPU, chỉ đọc dev/inputs.jsonl (input-only) và vocabulary. Không nạp mô hình, không đọc GT.

  N0-img : tên query còn lại của cùng ảnh, áp prompt_fix, bỏ tên đích (+ bảng loại), sắp chữ cái.
  N0-rand: 2 tên giả ngẫu nhiên từ 45 tên (SHA-256 "20261204|image_id|query_id|target|c"), bỏ tên đích (+ bảng loại), sắp chữ cái.
Bảng loại đồng nghĩa/bao hàm lấy từ protocol_v3.json (mặc định rỗng: chỉ loại chính tên đích).

  python experiments/n_negative/make_negative_names.py            # ghi file (dừng nếu đã có)
  python experiments/n_negative/make_negative_names.py --check    # dựng lại trong bộ nhớ, so với file đã có
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402


def build():
    proto = json.loads(N.PROTOCOL_JSON.read_text(encoding="utf-8"))
    exclude = proto["negative_names"]["synonym_exclusion"]
    rows = [json.loads(l) for l in N.DEV_INPUTS.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    if any(set(r) != {"schema_version", "image_id", "query_id", "image_path", "prompt"} for r in rows):
        raise SystemExit("dev/inputs.jsonl có cột ngoài input-only. Dừng.")
    meta = json.loads(N.META.read_text(encoding="utf-8"))
    for f in ("dev/inputs.jsonl", "dev/manifest.csv"):
        if N.sha(N.CG / "dev_test_v2" / f) != meta["locked_file_sha256"][f]:
            raise SystemExit(f"{f} khác hash đã khóa. Dừng.")
    fix, vocab = N.prompt_fix(), N.vocabulary_from_meta()
    out = []
    for r in rows:
        target = fix.get(r["prompt"], r["prompt"])
        if target not in vocab:
            raise SystemExit(f"Tên đích '{target}' không nằm trong 45 tên. Dừng.")
        img = N.n0_img_names(rows, r, fix, exclude)
        rnd = N.n0_rand_names(r, vocab, fix, exclude)
        if not img:
            raise SystemExit(f"{r['query_id']}: N0-img không có tên âm. Dừng để sửa đặc tả (§6.2).")
        if len(rnd) != N.N_RAND or target in rnd or target in img:
            raise SystemExit(f"{r['query_id']}: danh sách tên âm sai quy tắc. Dừng.")
        out.append(dict(query_id=r["query_id"], image_id=r["image_id"], prompt=r["prompt"], target=target,
                        n0_img=img, n0_rand=rnd, overlap_img_rand=sorted(set(img) & set(rnd))))
    return dict(status="NEGATIVE_NAMES_V3", protocol=N.rel(N.PROTOCOL), seed=N.SEED_NAMES,
                rule_n0_rand="sha256('20261204|image_id|query_id|target|c') tăng dần, hòa theo tên; lấy 2 tên đầu; sắp chữ cái",
                synonym_exclusion=exclude, vocabulary=vocab, prompt_fix=fix,
                inputs_sha256={N.rel(N.DEV_INPUTS): N.sha(N.DEV_INPUTS), N.rel(N.META): N.sha(N.META)},
                queries=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    res = build()
    text = json.dumps(res, ensure_ascii=False, indent=2) + "\n"
    if a.check:
        same = N.NEG_NAMES.exists() and N.NEG_NAMES.read_text(encoding="utf-8") == text
        print("negative_names_v3.json dựng lại:", "KHỚP" if same else "KHÁC")
        raise SystemExit(0 if same else 1)
    if N.NEG_NAMES.exists():
        raise SystemExit("Đã có negative_names_v3.json. Không ghi đè (dùng --check để đối chiếu).")
    N.NEG_NAMES.write_text(text, encoding="utf-8", newline="\n")
    n_ov = sum(bool(q["overlap_img_rand"]) for q in res["queries"])
    print(f"Đã ghi {N.rel(N.NEG_NAMES)}: {len(res['queries'])} query; N0-rand trùng ít nhất 1 tên với N0-img ở {n_ov} query")
    print("sha256", N.sha(N.NEG_NAMES))


if __name__ == "__main__":
    main()
