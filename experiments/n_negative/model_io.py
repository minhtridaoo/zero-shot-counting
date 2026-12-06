"""Nạp CountGD++ (bản đã audit 14/10) và hàm predict có negative — dùng chung cho run_n_negative.py và run_oracle_o1.py. Chỉ chạy trên GPU (Kaggle).

Đường gọi giống experiments/p_delta/run_p_delta.py: exec phần định nghĩa (import + def) của CountGDPlusPlus/process_folder.py,
ghi đè get_boxes_from_prediction để bắt raw logits/boxes/input_ids, KHÔNG sửa code gốc hay bộ lọc cuối.
Khác PΔ: truyền negative_texts / negative_prompts thật vào ns["predict"] (API gốc process_folder.py:241).
"""
import ast
import json
import os
import random
import sys
import time

import common_n as N

sys.path.insert(0, str(N.CG))
from run_b0_batch import REPO, SOURCE_HASH, sha  # noqa: E402
from run_b2_verified_pseudo import source_sha  # noqa: E402


def check_model_files():
    audit = json.loads(N.CHECKPOINT_AUDIT.read_text())
    checkpoint = REPO / "checkpoints/countgd_plusplus.pth"
    if sha(checkpoint) != audit["checkpoint_sha256"] or audit.get("review_decision") != "compatible_with_pinned_B0_app":
        raise ValueError("Checkpoint audit mismatch")
    if source_sha(REPO / "process_folder.py") != SOURCE_HASH:
        raise ValueError("Stock source changed")
    for source, digest in audit["review_source_sha256"].items():
        if source_sha(REPO / source) != digest:
            raise ValueError("Reviewed model code changed")
    return audit


class Model:
    def __init__(self):
        import numpy as np
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA required")
        self.np, self.torch = np, torch
        sys.path.insert(0, str(REPO)); os.chdir(REPO)
        source = REPO / "process_folder.py"; tree = ast.parse(source.read_text())
        tree.body = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
        ns = {"__name__": "pinned_stock_definitions"}; exec(compile(tree, str(source), "exec"), ns)
        self.ns = ns
        model, self.transform = ns["build_model_and_transforms"](ns["build_arg_parser"]().parse_args([]))
        self.device = torch.device("cuda"); self.model = model.to(self.device)
        original = ns["get_boxes_from_prediction"]; self.capture = {}
        def observe(output, text, keywords="", conf_thresh=N.TAU):
            returned = original(output, text, keywords, conf_thresh)
            self.capture.update(scores=output["pred_logits"][0].sigmoid().detach().cpu(), boxes=output["pred_boxes"][0].detach().cpu(),
                                ids=output["input_ids"][0].detach().cpu().tolist())
            return returned
        ns["get_boxes_from_prediction"] = observe

    def seed(self):
        self.torch.manual_seed(N.SEED_MODEL); self.np.random.seed(N.SEED_MODEL); self.ns["random"].seed(N.SEED_MODEL)

    def rng_state(self):
        t = self.torch
        return t.get_rng_state(), t.cuda.get_rng_state_all(), self.np.random.get_state(), self.ns["random"].getstate(), random.getstate()

    def set_rng(self, st):
        t = self.torch
        t.set_rng_state(st[0]); t.cuda.set_rng_state_all(st[1]); self.np.random.set_state(st[2]); self.ns["random"].setstate(st[3]); random.setstate(st[4])

    def predict(self, image, prompt, pos_boxes=(), neg_texts=(), neg_entries=()):
        """Trả (boxes_xyxy np, scores np, capture dict, ms, peak_mb). neg_entries: một dict cho mỗi tên âm (hoặc rỗng = không exemplar âm)."""
        np, torch = self.np, self.torch
        if neg_entries and len(neg_entries) != len(neg_texts):
            raise ValueError("Số entry exemplar âm phải bằng số tên âm (giữ entry rỗng đúng vị trí). Dừng.")
        prompts = {"image": image, "points": [[b[0], b[1], 2.0, b[2], b[3], 3.0] for b in pos_boxes]}
        torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats(); t = time.perf_counter()
        b, s = self.ns["predict"](self.model, self.transform, image, prompt, prompts, list(neg_texts), list(neg_entries), self.device, N.TAU)
        torch.cuda.synchronize()
        ms = round((time.perf_counter() - t) * 1000, 2); peak = round(torch.cuda.max_memory_allocated() / 2 ** 20, 1)
        x, y, w, h = self.ns["get_box_coords_from_boxes"](image, b)
        return np.stack((x, y, x + w, y + h), axis=1), s, dict(self.capture), ms, peak


def save_raw(np, path, cap):
    np.savez_compressed(path, scores=cap["scores"].numpy(), normalized_cxcywh=cap["boxes"].numpy(), input_ids=np.array(cap["ids"]))


def matches(np, boxes, scores, ref_boxes, ref_scores):
    b, rb = np.asarray(boxes).reshape(-1, 4), np.asarray(ref_boxes).reshape(-1, 4)
    return bool(len(b) == len(rb) and np.allclose(b, rb, atol=N.TOL_BOX, rtol=0)
                and np.allclose(np.asarray(scores), np.asarray(ref_scores), atol=N.TOL_SCORE, rtol=0))
