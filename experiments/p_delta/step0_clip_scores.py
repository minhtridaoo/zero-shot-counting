"""Bước 0, phần CLIP (v2 §5.0) — chạy trên Kaggle T4. Không chạy CountGD++, không đọc GT.

Tính cosine CLIP của 198 crop ứng viên dev (candidates.jsonl của run M = 5) với 45 tên lớp MUCCA đã sửa chính tả.
Cùng model/revision, crop_box, mẫu câu và cách batch (2 crop/lần, theo thứ tự ứng viên của từng query) như ClipVerifier.

Kiểm trước khi ghi kết quả (lệch thì dừng, không ghi số):
  K1. cosine với tên đích = clip_cosine đã lưu trong candidates.jsonl (< 1e-3), cả 198 crop;
  K2. với các crop trùng khung B0 của cache xy_clip_assign (< 1e-3 px): cosine của 43 tên không đổi chính tả khớp cache (< 1e-3).

  python experiments/p_delta/step0_clip_scores.py --mucca <MUCCA_1.0> --out results/countgdpp/p_delta_step0_dev_<stamp>
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.CG))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--out", required=True, help="Thư mục mới, tương đối với CS331")
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    lock = C.check_lock()
    out = C.ROOT / a.out
    if out.exists():
        raise SystemExit("Đã có thư mục kết quả. Không ghi đè.")
    vocab, fix = C.vocabulary(a.mucca)
    rows = C.read_jsonl(C.CANDIDATES)

    import torch
    from PIL import Image
    from p4_clip_score import BATCH_SIZE, TEMPLATE, crop_box
    from pseudo_clip_verifier import ClipVerifier
    t0 = time.time()
    clip = ClipVerifier(a.device)
    with torch.inference_mode():
        tfeat = {}
        for t in vocab:   # từng câu một, giống ClipVerifier.score
            tok = clip.processor(text=[TEMPLATE.format(prompt=t)], return_tensors="pt", padding=True)
            tok = {k: v.to(clip.device) for k, v in tok.items()}
            tfeat[t] = torch.nn.functional.normalize(clip.model.get_text_features(**tok), dim=-1)
        T = torch.cat([tfeat[t] for t in vocab])

    scores, k1 = {}, 0.
    for r in rows:
        if r["prompt"] not in vocab:
            raise SystemExit(f"Query {r['query_id']} '{r['prompt']}' không có trong ngân hàng tên. Dừng.")
        scores[r["query_id"]] = {}
        if not r["candidates"]:
            continue
        image = Image.open(Path(a.mucca) / "images" / f"{r['image_id']}.jpg").convert("RGB")
        W, H = image.size
        crops = [image.crop(tuple(crop_box(c["box_xyxy"], W, H))) for c in r["candidates"]]
        feats = []
        with torch.inference_mode():
            for s in range(0, len(crops), BATCH_SIZE):
                px = clip.processor(images=crops[s:s + BATCH_SIZE], return_tensors="pt")["pixel_values"].to(clip.device)
                feats.append(torch.nn.functional.normalize(clip.model.get_image_features(pixel_values=px), dim=-1))
            sims = (torch.cat(feats) @ T.T).cpu().tolist()
        for c, s in zip(r["candidates"], sims):
            d = dict(zip(vocab, s))
            scores[r["query_id"]][str(c["proposal_id"])] = d
            k1 = max(k1, abs(d[r["prompt"]] - c["clip_cosine"]))
    if k1 >= C.TOL_CLIP:
        raise SystemExit(f"K1 KHÔNG ĐẠT: cosine đích lệch {k1:.2e} so với candidates.jsonl. Dừng, không ghi số.")

    # K2: so với cache 45 tên (tính trên CPU 22/11) cho các crop trùng khung B0
    cache = json.loads(C.XY_CACHE.read_text(encoding="utf-8"))
    ctexts = cache["texts"]
    b0 = {r["query_id"]: r for r in json.loads(C.DEV_BUNDLE.read_text(encoding="utf-8"))["sources"]["B0"]}
    shared = [t for t in vocab if t in ctexts]          # 43 tên không đổi chính tả
    k2, matched, unmatched = 0., 0, []
    for r in rows:
        for c in r["candidates"]:
            hit = [i for i, bb in enumerate(b0[r["query_id"]]["boxes"]) if max(abs(x - y) for x, y in zip(c["box_xyxy"], bb)) < C.TOL_BOX]
            if not hit:
                unmatched.append([r["query_id"], c["proposal_id"]]); continue
            matched += 1
            row = cache["cos"][f"B0|{r['query_id']}"][hit[0]]
            new = scores[r["query_id"]][str(c["proposal_id"])]
            k2 = max(k2, max(abs(new[t] - row[ctexts.index(t)]) for t in shared))
    if k2 >= C.TOL_CLIP:
        raise SystemExit(f"K2 KHÔNG ĐẠT: lệch cache {k2:.2e}. Dừng, không ghi số.")

    out.mkdir(parents=True)
    C.write_json(out / "clip_scores.json", dict(texts=vocab, template=TEMPLATE, scores=scores))
    C.write_json(out / "clip_config.json", dict(
        status="STEP0_CLIP_OK", protocol_sha256=lock["protocol_sha256"], device=torch.cuda.get_device_name() if a.device == "cuda" else a.device,
        torch=torch.__version__, transformers=clip.transformers_version, clip_revision=clip.revision, prompt_fix=fix,
        n_crops=sum(len(v) for v in scores.values()), k1_max_abs_diff_vs_candidates=k1, k2_max_abs_diff_vs_xy_cache=k2,
        k2_matched=matched, k2_unmatched=unmatched, k2_texts=len(shared), seconds=round(time.time() - t0, 1),
        candidates_sha256=C.sha(C.CANDIDATES), tool_sha256=C.sha(__file__)))
    print(f"K1 đạt (lệch {k1:.2e}); K2 đạt (lệch {k2:.2e}, {matched} crop khớp cache, {len(unmatched)} không khớp). Saved: {out}")


if __name__ == "__main__":
    main()
