"""Bước 3 (v2 §3–4): CountGD++ hai lượt trên dev cho B0, B2, P, PΔ, P-gate — CHỈ chạy khi bước 0 ra RUN_STAGE2. Kaggle T4.

Mỗi query (giống run_b2_verified_pseudo.py, không sửa file đó):
  seed 42 -> lượt 1 (= B0) -> top-5 ứng viên (score > 0.23) -> CLIP 45 tên -> chọn mẫu theo từng biến thể
  -> mỗi bộ mẫu khác nhau chạy lượt 2 một lần, trạng thái RNG đưa về đúng lúc xong lượt 1 -> không mẫu thì trả B0.
Sau đó chấm CLIP cosine (tên đích) cho mọi khung cuối để áp F đã khóa ngoại tuyến (evaluate_p_delta.py).

Kiểm tái lập (lệch thì dừng, không báo số):
  - lượt 1 khớp stage1 đã lưu của run dev gốc; ứng viên khớp candidates.jsonl;
  - B2 và P khớp predictions_B2 / predictions_tau0.200 đã lưu (box atol .001, score atol 1e-5);
  - mẫu PΔ và P-gate khớp selection.jsonl của bước 0.

Chia 2 GPU: notebook tách inputs theo ảnh thành 2 file, chạy 2 tiến trình với CUDA_VISIBLE_DEVICES=0 và 1.
  python experiments/p_delta/run_p_delta.py --inputs <shard.jsonl> --run-id p_delta_dev_kaggle_2xt4_<stamp>_g0 \
      --mucca <MUCCA_1.0> --step0 results/countgdpp/p_delta_step0_dev_<stamp> [--check-inputs]
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.CG))
from PIL import Image  # noqa: E402
from run_b0_batch import ROOT, REPO, SOURCE_HASH, sha, load_inputs, project_path  # noqa: E402
from run_b2_pilot import select_pseudo  # noqa: E402
from run_b2_verified_pseudo import source_sha, read_predictions, compare  # noqa: E402
from pseudo_clip_verifier import ClipVerifier, top_candidates  # noqa: E402
from p4_clip_score import BATCH_SIZE, TEMPLATE, crop_box  # noqa: E402

TAU = .23
VARIANTS = ("B0", "B2", "P", "PDelta", "P_gate")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True, help="Shard JSONL (con của dev/inputs.jsonl), tương đối với CS331")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--step0", required=True)
    ap.add_argument("--check-inputs", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.run_id):
        raise ValueError("Invalid run ID")
    lock = C.check_lock()
    step0 = C.ROOT / a.step0
    s0 = json.loads((step0 / "summary.json").read_text(encoding="utf-8"))
    if s0["decision"] != "RUN_STAGE2":
        raise SystemExit(f"Bước 0 ra {s0['decision']}: không chạy lượt 2 (luật dừng đã khóa).")
    sel = {r["query_id"]: r for r in C.read_jsonl(step0 / "selection.jsonl")}
    vocab, _ = C.vocabulary(a.mucca)
    inputs = project_path(a.inputs); rows = load_inputs(inputs)
    dev = {r["query_id"]: r for r in load_inputs(C.DEV_INPUTS)}
    if any(dev.get(r["query_id"]) != r for r in rows):
        raise SystemExit("Shard có dòng không thuộc dev/inputs.jsonl đã khóa. Dừng.")
    cands_ref = {r["query_id"]: r for r in C.read_jsonl(C.CANDIDATES)}
    refs = {"B2": read_predictions([C.DEV_RUN / "predictions_B2.jsonl"]), "P": read_predictions([C.DEV_RUN / "predictions_tau0.200.jsonl"])}
    audit = json.loads((ROOT / "results/countgdpp/checkpoint_audit_2026-10-14.json").read_text())
    checkpoint = REPO / "checkpoints/countgd_plusplus.pth"
    if sha(checkpoint) != audit["checkpoint_sha256"] or audit.get("review_decision") != "compatible_with_pinned_B0_app":
        raise ValueError("Checkpoint audit mismatch")
    if source_sha(REPO / "process_folder.py") != SOURCE_HASH:
        raise ValueError("Stock source changed")
    for source, digest in audit["review_source_sha256"].items():
        if source_sha(REPO / source) != digest:
            raise ValueError("Reviewed model code changed")
    print(f"Validated {len(rows)} queries / {len({r['image_id'] for r in rows})} images; step0={s0['decision']}", flush=True)
    if a.check_inputs:
        return

    out = ROOT / "results/countgdpp" / a.run_id; out.mkdir(exist_ok=False)
    config = dict(status="running", runner="experiments/p_delta/run_p_delta.py", protocol_sha256=lock["protocol_sha256"],
                  inputs=rows, input_sha256=sha(inputs), step0=a.step0, step0_summary_sha256=C.sha(step0 / "summary.json"),
                  checkpoint_sha256=audit["checkpoint_sha256"], source_sha256=SOURCE_HASH, tool_sha256=sha(Path(__file__)),
                  common_sha256=sha(Path(__file__).with_name("common.py")), tau_sample=TAU, tau_final=TAU, m=C.M, max_pseudo=C.MAX_PSEUDO,
                  tau_pseudo=C.TAU_PSEUDO, vocabulary=vocab, variants=list(VARIANTS), outputs={v: f"predictions_{v}.jsonl" for v in VARIANTS},
                  uses_ground_truth=False, seed=42)
    def save():
        C.write_json(out / "run_config.json", config)
    save()
    import random
    import ast
    import numpy as np
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA required")
    sys.path.insert(0, str(REPO)); os.chdir(REPO)
    source = REPO / "process_folder.py"; tree = ast.parse(source.read_text())
    tree.body = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
    ns = {"__name__": "pinned_stock_definitions"}; exec(compile(tree, str(source), "exec"), ns)
    model, transform = ns["build_model_and_transforms"](ns["build_arg_parser"]().parse_args([]))
    device = torch.device("cuda"); model = model.to(device)
    clip = ClipVerifier(device)
    with torch.inference_mode():
        tf = []
        for t in vocab:
            tok = clip.processor(text=[TEMPLATE.format(prompt=t)], return_tensors="pt", padding=True)
            tf.append(torch.nn.functional.normalize(clip.model.get_text_features(**{k: v.to(device) for k, v in tok.items()}), dim=-1))
        T = torch.cat(tf)
    config.update(device=torch.cuda.get_device_name(), torch_version=torch.__version__, transformers_version=clip.transformers_version,
                  clip_resolved_revision=clip.revision, cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"))
    save()
    original = ns["get_boxes_from_prediction"]; capture = {}
    def observe(output, text, keywords="", conf_thresh=TAU):
        returned = original(output, text, keywords, conf_thresh)
        capture.update(scores=output["pred_logits"][0].sigmoid().detach().cpu(), boxes=output["pred_boxes"][0].detach().cpu(),
                       ids=output["input_ids"][0].detach().cpu().tolist())
        return returned
    ns["get_boxes_from_prediction"] = observe
    def predict(image, prompt, exemplars):
        prompts = {"image": image, "points": [[b[0], b[1], 2.0, b[2], b[3], 3.0] for b in exemplars]}
        b, s = ns["predict"](model, transform, image, prompt, prompts, [], [], device, TAU)
        x, y, w, h = ns["get_box_coords_from_boxes"](image, b)
        return np.stack((x, y, x + w, y + h), axis=1), s, dict(capture)
    def rng_state():
        return torch.get_rng_state(), torch.cuda.get_rng_state_all(), np.random.get_state(), ns["random"].getstate(), random.getstate()
    def set_rng(st):
        torch.set_rng_state(st[0]); torch.cuda.set_rng_state_all(st[1]); np.random.set_state(st[2]); ns["random"].setstate(st[3]); random.setstate(st[4])
    def multi_cos(image, boxes):
        W, H = image.size
        crops = [image.crop(tuple(crop_box(b, W, H))) for b in boxes]
        feats = []
        with torch.inference_mode():
            for s in range(0, len(crops), BATCH_SIZE):
                px = clip.processor(images=crops[s:s + BATCH_SIZE], return_tensors="pt")["pixel_values"].to(device)
                feats.append(torch.nn.functional.normalize(clip.model.get_image_features(pixel_values=px), dim=-1))
        return (torch.cat(feats) @ T.T).cpu().tolist() if feats else []

    torch.cuda.reset_peak_memory_stats()
    files = {v: (out / f"predictions_{v}.jsonl").open("w", encoding="utf-8") for v in VARIANTS}
    log = (out / "candidates_multiclass.jsonl").open("w", encoding="utf-8")
    failed, done = False, 0
    try:
        for i, row in enumerate(rows):
            q = row["query_id"]; key = (row["image_id"], q)
            try:
                image = Image.open(project_path(row["image_path"])).convert("RGB")
                torch.manual_seed(42); np.random.seed(42); ns["random"].seed(42)
                torch.cuda.synchronize(); t = time.perf_counter()
                b0, s0b, cap0 = predict(image, row["prompt"], [])
                torch.cuda.synchronize(); stage1_ms = (time.perf_counter() - t) * 1000
                after1 = rng_state()
                ref1 = refs["P"][key]
                if not (len(b0) == ref1["stage1_count"] and np.allclose(b0.reshape(-1, 4), np.asarray(ref1["stage1_boxes"]).reshape(-1, 4), atol=.001, rtol=0)
                        and np.allclose(s0b, ref1["stage1_scores"], atol=1e-5, rtol=0)):
                    raise ValueError("Lượt 1 khác stage1 đã lưu")
                cands, _ = top_candidates(cap0["scores"], cap0["boxes"], cap0["ids"], image.size, TAU, C.M)
                rc = cands_ref[q]["candidates"]
                if [c["proposal_id"] for c in cands] != [c["proposal_id"] for c in rc] or not all(
                        np.allclose(c["box_xyxy"], d["box_xyxy"], atol=.001, rtol=0) for c, d in zip(cands, rc)):
                    raise ValueError("Ứng viên khác candidates.jsonl")
                sims = multi_cos(image, [c["box_xyxy"] for c in cands])
                cos = {str(c["proposal_id"]): dict(zip(vocab, s)) for c, s in zip(cands, sims)}
                for c in cands:
                    c["clip_cosine"] = cos[str(c["proposal_id"])][row["prompt"]] if c["valid"] else None
                info = C.margins(cands, cos, row["prompt"], vocab) if cands else []
                pick = {"B0": [], "P": C.select_p(cands), "PDelta": C.select_pdelta(info)}
                pick["P_gate"] = C.select_pgate(cands, len(pick["PDelta"]))
                pb2, _, b2ids, _ = select_pseudo(cap0["scores"], cap0["boxes"], cap0["ids"], image.size, threshold=TAU, maximum=C.MAX_PSEUDO)
                pick["B2"] = list(b2ids)
                for v, col in (("PDelta", "pdelta"), ("P_gate", "pgate"), ("P", "p")):
                    if pick[v] != sel[q][col]:
                        raise ValueError(f"Mẫu {v} {pick[v]} khác selection.jsonl {sel[q][col]}")
                byid = {c["proposal_id"]: c for c in cands}
                boxes_of = {v: ([byid[p]["box_xyxy"] for p in ids] if v != "B2" else pb2.tolist()) for v, ids in pick.items()}
                cache, recs = {}, {}
                for v in VARIANTS:
                    ex = boxes_of[v]
                    if ex:
                        ck = json.dumps(ex)
                        if ck not in cache:
                            set_rng(after1); t = time.perf_counter()
                            f, sf, _ = predict(image, row["prompt"], ex); torch.cuda.synchronize()
                            cache[ck] = (f, sf, round((time.perf_counter() - t) * 1000, 2))
                        final, sfinal, ms = cache[ck]
                    else:
                        final, sfinal, ms = b0, s0b, None
                    if v in refs:
                        m = compare(np, final, sfinal, refs[v][key])
                        if not m["matches"]:
                            raise ValueError(f"{v} khác predictions đã lưu {m}")
                    fclip = clip.score(image, final.tolist(), row["prompt"]) if len(final) else []
                    recs[v] = dict(schema_version=1, run_id=a.run_id, variant=v, image_id=row["image_id"], query_id=q, execution_status="ok",
                                   pseudo_proposal_ids=pick[v], pseudo_boxes=ex, n_pseudo=len(ex), stage2_executed=bool(ex), stage2_ms=ms,
                                   stage1_ms=round(stage1_ms, 2), final_count=len(final), final_boxes=final.tolist(),
                                   final_scores=[float(x) for x in sfinal], final_clip=fclip, box_format="xyxy_pixels",
                                   image_width=image.width, image_height=image.height)
                for v in VARIANTS:
                    files[v].write(json.dumps(recs[v], ensure_ascii=False, allow_nan=False) + "\n"); files[v].flush()
                log.write(json.dumps(dict(query_id=q, prompt=row["prompt"], candidates=info, chosen=pick), ensure_ascii=False) + "\n"); log.flush()
                print(f"{i + 1}/{len(rows)} {q} {row['prompt']}: " + ", ".join(f"{v}={recs[v]['final_count']}({recs[v]['n_pseudo']})" for v in VARIANTS), flush=True)
                done = i + 1
            except Exception as exc:
                failed = True
                config["error"] = f"{q}: {type(exc).__name__}: {exc}"
                print(config["error"], flush=True)
                break
    finally:
        for f in files.values():
            f.close()
        log.close()
        config.update(status="failed" if failed else "complete", completed_queries=done,
                      peak_gpu_memory_mb=round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)); save()
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
