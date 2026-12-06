"""Họ N (bản 3 §6) + đối chứng B0 / B2 / P trong CÙNG job — Kaggle T4. Không đọc nhãn người, GT hay presence_status.

Mỗi query (mọi nhánh của một query chạy trên cùng GPU/shard):
  1. seed 42 -> B0 = một lượt, không exemplar, không negative. Phải khớp stage 1 đã lưu (box atol 1e-3, score atol 1e-5).
  2. B2, P tái lập như run dev gốc (top-5 ứng viên, CLIP tau 0.20) và phải khớp predictions đã lưu; CLIP khung cuối cho C6 / P+F.
  3. seed 42 -> N0-img = một lượt với tên đích + tên âm N0-img; seed 42 -> N0-rand tương tự với tên âm N0-rand.
  4. Từ raw N0-img: chọn <= 3 mẫu dương và <= 3 mẫu mỗi lớp âm (common_n.select_exemplars, §6.3).
  5. N+ = lượt 2 (RNG đưa về sau lượt 1 của N0-img) với mẫu dương + mọi tên âm, không exemplar âm.
     N± = như N+ thêm exemplar âm (một entry cho mỗi tên âm, entry rỗng giữ vị trí).
     Không mẫu dương -> N+ = N± = N0-img. Không mẫu âm -> N± = N+ (dùng lại kết quả).
Kiểm tự động (lệch là dừng, không báo số): B0/B2/P khớp bản lưu; ứng viên khớp candidates.jsonl; cosine CLIP ứng viên khớp;
nhóm token = 1 + số tên âm; token tên đích ở N0-img trùng B0; số token exemplar mỗi nhóm đúng số mẫu đưa vào;
một lần mỗi shard: N± với toàn entry rỗng phải trùng N+ (hợp đồng entry rỗng).

  python experiments/n_negative/run_n_negative.py --inputs <shard.jsonl> --run-id n_negative_dev_kaggle_2xt4_<stamp>_g0 --mucca <MUCCA_1.0> [--check-inputs]
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402
import model_io as MIO  # noqa: E402

sys.path.insert(0, str(N.CG))
from PIL import Image  # noqa: E402
from run_b0_batch import ROOT, sha, load_inputs, project_path  # noqa: E402
from run_b2_pilot import select_pseudo  # noqa: E402
from run_b2_verified_pseudo import read_predictions  # noqa: E402
from pseudo_clip_verifier import ClipVerifier, top_candidates  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True, help="Shard JSONL (con của dev/inputs.jsonl), tương đối với CS331")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--check-inputs", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.run_id):
        raise ValueError("Invalid run ID")
    lock = N.check_lock()
    vocab, _ = N.PD.vocabulary(a.mucca)
    if vocab != N.vocabulary_from_meta():
        raise SystemExit("45 tên từ class_mapping.json khác 45 tên của selection_meta. Dừng.")
    names = {q["query_id"]: q for q in json.loads(N.NEG_NAMES.read_text(encoding="utf-8"))["queries"]}
    inputs = project_path(a.inputs); rows = load_inputs(inputs)
    dev = {r["query_id"]: r for r in load_inputs(N.DEV_INPUTS)}
    if any(dev.get(r["query_id"]) != r for r in rows):
        raise SystemExit("Shard có dòng không thuộc dev/inputs.jsonl đã khóa. Dừng.")
    if any(r["query_id"] not in names for r in rows):
        raise SystemExit("Có query không có danh sách tên âm đã khóa. Dừng.")
    cands_ref = {r["query_id"]: r for r in N.read_jsonl(N.CANDIDATES)}
    refs = {"B2": read_predictions([N.REF_B2]), "P": read_predictions([N.REF_P])}
    audit = MIO.check_model_files()
    print(f"Validated {len(rows)} queries / {len({r['image_id'] for r in rows})} images; lock {lock['locked_at']}", flush=True)
    if a.check_inputs:
        return

    out = ROOT / "results/countgdpp" / a.run_id; out.mkdir(exist_ok=False)
    raw_dir = out / "raw"; raw_dir.mkdir()
    config = dict(status="running", mode="n", runner=N.rel(__file__), protocol_sha256=lock["sha256"][N.rel(N.PROTOCOL)],
                  lock_sha256=sha(N.LOCK), negative_names_sha256=sha(N.NEG_NAMES), inputs=rows, input_sha256=sha(inputs),
                  checkpoint_sha256=audit["checkpoint_sha256"], tool_sha256={p.name: sha(p) for p in sorted(N.HERE.glob("*.py"))},
                  tau=N.TAU, max_per_class=N.MAX_PER_CLASS, seed=N.SEED_MODEL, variants=list(N.N_VARIANTS),
                  outputs={v: f"predictions_{v}.jsonl" for v in N.N_VARIANTS}, uses_ground_truth=False, uses_human_labels=False,
                  gpu_budget_minutes=N.GPU_BUDGET_MIN)
    def save():
        N.write_json(out / "run_config.json", config)
    save()
    import numpy as np
    import torch
    M = MIO.Model()
    clip = ClipVerifier(M.device)
    config.update(device=torch.cuda.get_device_name(), torch_version=torch.__version__, transformers_version=clip.transformers_version,
                  clip_resolved_revision=clip.revision)
    save()

    files = {v: (out / f"predictions_{v}.jsonl").open("w", encoding="utf-8") for v in N.N_VARIANTS}
    sel_log = (out / "n_selection.jsonl").open("w", encoding="utf-8")
    failed, done, contract_checked = False, 0, False
    t_start = time.perf_counter()
    try:
        for i, row in enumerate(rows):
            q = row["query_id"]; key = (row["image_id"], q); nm = names[q]
            try:
                if (time.perf_counter() - t_start) / 60 > N.GPU_BUDGET_MIN:
                    raise RuntimeError(f"Vượt ngân sách {N.GPU_BUDGET_MIN} phút suy luận (bản 3 §6.4). Dừng, không tự giảm cấu hình.")
                image = Image.open(project_path(row["image_path"])).convert("RGB")
                prompt = row["prompt"]
                recs, meta = {}, {}

                # 1. B0
                M.seed()
                b0, s0, cap0, ms0, pk0 = M.predict(image, prompt)
                after1 = M.rng_state()
                ref1 = refs["P"][key]
                if not MIO.matches(np, b0, s0, ref1["stage1_boxes"], ref1["stage1_scores"]):
                    raise ValueError("B0 khác stage 1 đã lưu")
                MIO.save_raw(np, raw_dir / f"{q}_B0.npz", cap0)
                b0_groups = N.token_groups(cap0["ids"])

                # 2. B2, P
                cands, _ = top_candidates(cap0["scores"], cap0["boxes"], cap0["ids"], image.size, N.TAU, N.PD.M)
                rc = cands_ref[q]["candidates"]
                if [c["proposal_id"] for c in cands] != [c["proposal_id"] for c in rc] or not all(
                        np.allclose(c["box_xyxy"], d["box_xyxy"], atol=N.TOL_BOX, rtol=0) for c, d in zip(cands, rc)):
                    raise ValueError("Ứng viên khác candidates.jsonl")
                cos = clip.score(image, [c["box_xyxy"] if c["valid"] else [0, 0, 1, 1] for c in cands], prompt)
                for c, cs, d in zip(cands, cos, rc):
                    c["clip_cosine"] = cs if c["valid"] else None
                    if c["valid"] and abs(cs - d["clip_cosine"]) >= N.PD.TOL_CLIP:
                        raise ValueError("Cosine CLIP ứng viên khác candidates.jsonl")
                p_ids = N.PD.select_p(cands)
                if p_ids != cands_ref[q]["chosen"]["tau0.200"]:
                    raise ValueError("Mẫu P khác candidates.jsonl")
                byid = {c["proposal_id"]: c for c in cands}
                pb2, _, b2ids, _ = select_pseudo(cap0["scores"], cap0["boxes"], cap0["ids"], image.size, threshold=N.TAU, maximum=N.PD.MAX_PSEUDO)
                ctrl = {"B0": ([], b0, s0, None, None), "B2": (pb2.tolist(), None, None, None, None),
                        "P": ([byid[p]["box_xyxy"] for p in p_ids], None, None, None, None)}
                cache = {}
                for v in ("B2", "P"):
                    ex = ctrl[v][0]
                    if ex:
                        ck = json.dumps(ex)
                        if ck not in cache:
                            M.set_rng(after1)
                            cache[ck] = M.predict(image, prompt, ex)
                        f, sf, _, ms, pk = cache[ck]
                    else:
                        f, sf, ms, pk = b0, s0, None, None
                    ref = refs[v][key]
                    if not MIO.matches(np, f, sf, ref["final_boxes"], ref["final_scores"]):
                        raise ValueError(f"{v} khác predictions đã lưu")
                    ctrl[v] = (ex, f, sf, ms, pk)
                ctrl["B0"] = ([], b0, s0, ms0, pk0)
                for v in ("B0", "B2", "P"):
                    ex, f, sf, ms, pk = ctrl[v]
                    recs[v] = dict(final=f, scores=sf, pos=ex, neg=None, neg_texts=[], stage2=bool(ex) and v != "B0", ms=ms, peak=pk,
                                   clip=clip.score(image, f.tolist(), prompt) if len(f) else [],
                                   pseudo_ids=dict(B0=[], B2=list(b2ids), P=p_ids)[v])

                # 3. N0-img, N0-rand (một lượt, chỉ thêm tên âm)
                M.seed()
                fi, si, capi, msi, pki = M.predict(image, prompt, neg_texts=nm["n0_img"])
                after_n1 = M.rng_state()
                MIO.save_raw(np, raw_dir / f"{q}_N0_img.npz", capi)
                gi = N.token_groups(capi["ids"])
                if len(gi) != 1 + len(nm["n0_img"]):
                    raise ValueError(f"N0-img có {len(gi)} nhóm token, cần {1 + len(nm['n0_img'])}")
                if [capi["ids"][p] for p in gi[0]] != [cap0["ids"][p] for p in b0_groups[0]]:
                    raise ValueError("Token tên đích ở N0-img khác B0")
                if len({tuple(capi["ids"][p] for p in g) for g in gi}) != len(gi):
                    raise ValueError("Hai nhóm tên có token trùng nhau (tên đích/âm không tách được)")
                M.seed()
                fr, sr, capr, msr, pkr = M.predict(image, prompt, neg_texts=nm["n0_rand"])
                MIO.save_raw(np, raw_dir / f"{q}_N0_rand.npz", capr)
                if len(N.token_groups(capr["ids"])) != 1 + len(nm["n0_rand"]):
                    raise ValueError("N0-rand sai số nhóm token")
                recs["N0_img"] = dict(final=fi, scores=si, pos=[], neg=None, neg_texts=nm["n0_img"], stage2=False, ms=msi, peak=pki, clip=None, pseudo_ids=[])
                recs["N0_rand"] = dict(final=fr, scores=sr, pos=[], neg=None, neg_texts=nm["n0_rand"], stage2=False, ms=msr, peak=pkr, clip=None, pseudo_ids=[])

                # 4. chọn mẫu dương / âm từ raw N0-img
                sel = N.select_exemplars(capi["scores"].tolist(), capi["boxes"].tolist(), capi["ids"], image.size, 1 + len(nm["n0_img"]))
                pos = [x["box_xyxy"] for x in sel["per_class"][0]]
                negs = [[x["box_xyxy"] for x in lst] for lst in sel["per_class"][1:]]
                meta.update(pos_ids=[x["proposal_id"] for x in sel["per_class"][0]],
                            neg_ids=[[x["proposal_id"] for x in lst] for lst in sel["per_class"][1:]],
                            pos_scores=[x["score"] for x in sel["per_class"][0]], rejected=sel["rejected"])

                # 5. N+, N±
                if not pos:
                    recs["N_plus"] = dict(recs["N0_img"], pseudo_ids=[], fallback="no_positive->N0_img")
                    recs["N_pm"] = dict(recs["N0_img"], pseudo_ids=[], fallback="no_positive->N0_img")
                else:
                    M.set_rng(after_n1)
                    fp, sp, capp, msp, pkp = M.predict(image, prompt, pos, neg_texts=nm["n0_img"])
                    if N.exemplar_counts(capp["ids"]) != [len(pos)] + [0] * len(nm["n0_img"]):
                        raise ValueError(f"N+: số token exemplar theo nhóm {N.exemplar_counts(capp['ids'])} sai")
                    MIO.save_raw(np, raw_dir / f"{q}_N_plus.npz", capp)
                    recs["N_plus"] = dict(final=fp, scores=sp, pos=pos, neg=None, neg_texts=nm["n0_img"], stage2=True, ms=msp, peak=pkp,
                                          clip=None, pseudo_ids=meta["pos_ids"])
                    if not contract_checked:
                        M.set_rng(after_n1)
                        fe, se, _, _, _ = M.predict(image, prompt, pos, neg_texts=nm["n0_img"],
                                                    neg_entries=N.negative_entries([[] for _ in nm["n0_img"]], image))
                        if not MIO.matches(np, fe, se, fp, sp):
                            raise ValueError("Hợp đồng entry rỗng: N± với toàn entry rỗng khác N+")
                        contract_checked = True
                        config["empty_entry_contract"] = dict(query_id=q, matches_N_plus=True); save()
                    if not any(negs):
                        recs["N_pm"] = dict(recs["N_plus"], fallback="no_negative->N_plus")
                    else:
                        M.set_rng(after_n1)
                        fm, sm, capm, msm, pkm = M.predict(image, prompt, pos, neg_texts=nm["n0_img"], neg_entries=N.negative_entries(negs, image))
                        want = [len(pos)] + [len(x) for x in negs]
                        if N.exemplar_counts(capm["ids"]) != want:
                            raise ValueError(f"N±: số token exemplar theo nhóm {N.exemplar_counts(capm['ids'])} khác {want}")
                        MIO.save_raw(np, raw_dir / f"{q}_N_pm.npz", capm)
                        recs["N_pm"] = dict(final=fm, scores=sm, pos=pos, neg=negs, neg_texts=nm["n0_img"], stage2=True, ms=msm, peak=pkm,
                                            clip=None, pseudo_ids=meta["pos_ids"])

                for v in N.N_VARIANTS:
                    r = recs[v]
                    rec = dict(schema_version=1, run_id=a.run_id, variant=v, image_id=row["image_id"], query_id=q, execution_status="ok",
                               negative_texts=r["neg_texts"], pseudo_proposal_ids=r["pseudo_ids"], pos_boxes=r["pos"], n_pos=len(r["pos"]),
                               neg_boxes=r["neg"], n_neg=[len(x) for x in r["neg"]] if r["neg"] else [], stage2_executed=r["stage2"],
                               fallback=r.get("fallback"), ms=r["ms"], peak_gpu_mb=r["peak"], final_count=len(r["final"]),
                               final_boxes=r["final"].tolist(), final_scores=[float(x) for x in r["scores"]], final_clip=r["clip"],
                               box_format="xyxy_pixels", image_width=image.width, image_height=image.height)
                    files[v].write(json.dumps(rec, ensure_ascii=False, allow_nan=False) + "\n"); files[v].flush()
                sel_log.write(json.dumps(dict(query_id=q, prompt=prompt, n0_img=nm["n0_img"], n0_rand=nm["n0_rand"], **meta), ensure_ascii=False) + "\n")
                sel_log.flush()
                print(f"{i + 1}/{len(rows)} {q} {prompt}: " + ", ".join(f"{v}={len(recs[v]['final'])}" for v in N.N_VARIANTS)
                      + f" | mẫu +{len(pos)} −{[len(x) for x in negs]}", flush=True)
                done = i + 1
            except Exception as exc:
                failed = True
                config["error"] = f"{q}: {type(exc).__name__}: {exc}"
                print(config["error"], flush=True)
                break
    finally:
        for f in files.values():
            f.close()
        sel_log.close()
        config.update(status="failed" if failed else "complete", completed_queries=done,
                      elapsed_minutes=round((time.perf_counter() - t_start) / 60, 2),
                      peak_gpu_memory_mb=round(torch.cuda.max_memory_allocated() / 2 ** 20, 1))
        save()
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
