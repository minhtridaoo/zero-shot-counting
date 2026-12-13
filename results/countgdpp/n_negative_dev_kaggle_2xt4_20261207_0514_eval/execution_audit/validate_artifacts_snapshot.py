"""Validate N run structure without calculating or printing effectiveness metrics.

Codex, 2026-12-06. Additive execution guard; does not modify locked repo code.
"""
import hashlib
import json
import math
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def validate(root, run_ids):
    root = Path(root)
    exp = root / "experiments/n_negative"
    protocol = json.loads((exp / "protocol_v3.json").read_text(encoding="utf-8"))
    variants = list(protocol["variants_n"])
    dev = {r["query_id"]: r for r in jsonl(root / "experiments/countgdpp/dev_test_v2/dev/inputs.jsonl")}
    lock = json.loads((exp / "PROTOCOL_LOCK.json").read_text(encoding="utf-8"))
    expected_hash = sha(exp / "PROTOCOL_LOCK.json")
    all_ids = set()
    for run_id in run_ids:
        folder = root / "results/countgdpp" / run_id
        cfg = json.loads((folder / "run_config.json").read_text(encoding="utf-8"))
        assert cfg["status"] == "complete", "Run did not finish normally"
        assert cfg["mode"] == "n" and "T4" in cfg["device"], "Wrong mode/device"
        assert cfg["lock_sha256"] == expected_hash, "Run used a different lock"
        assert cfg["protocol_sha256"] == lock["sha256"]["reports/HUONG_THU_N_NEGATIVE_V3_20261205.md"]
        assert cfg["negative_names_sha256"] == sha(exp / "negative_names_v3.json")
        assert cfg["seed"] == 42 and cfg["tau"] == 0.23 and cfg["max_per_class"] == 3
        assert cfg["uses_ground_truth"] is False and cfg["uses_human_labels"] is False
        assert set(cfg["variants"]) == set(variants)
        audit = json.loads((root / "results/countgdpp/checkpoint_audit_2026-10-14.json").read_text(encoding="utf-8"))
        assert cfg["checkpoint_sha256"] == audit["checkpoint_sha256"]
        for name, digest in cfg["tool_sha256"].items():
            assert sha(exp / name) == digest, "Runner source fingerprint changed"
        shard = cfg["inputs"]
        ids = [r["query_id"] for r in shard]
        assert len(ids) == len(set(ids)) == cfg["completed_queries"], "Incomplete or duplicate shard"
        assert not (all_ids & set(ids)), "Overlapping shards"
        assert all(dev.get(r["query_id"]) == r for r in shard), "Shard not from locked dev"
        all_ids.update(ids)
        rows = {}
        for variant in variants:
            items = jsonl(folder / f"predictions_{variant}.jsonl")
            item_ids = [r["query_id"] for r in items]
            assert len(item_ids) == len(set(item_ids)) and set(item_ids) == set(ids), "Missing/duplicate predictions"
            rows[variant] = {r["query_id"]: r for r in items}
            for r in items:
                assert r["execution_status"] == "ok" and r["variant"] == variant and r["run_id"] == run_id
                assert r["image_id"] == dev[r["query_id"]]["image_id"]
                assert r["final_count"] == len(r["final_boxes"]) == len(r["final_scores"])
                assert all(len(box) == 4 and all(math.isfinite(v) for v in box) for box in r["final_boxes"])
                assert all(math.isfinite(v) for v in r["final_scores"])
                if variant in ("B0", "B2", "P"):
                    assert len(r["final_clip"]) == len(r["final_scores"]), "CLIP array length mismatch"
                    assert all(math.isfinite(v) for v in r["final_clip"])
        has_positive = False
        for q in ids:
            p, m = rows["N_plus"][q], rows["N_pm"][q]
            assert p["pos_boxes"] == m["pos_boxes"] and p["pseudo_proposal_ids"] == m["pseudo_proposal_ids"]
            assert p["negative_texts"] == m["negative_texts"] and p["n_pos"] == m["n_pos"]
            has_positive |= p["n_pos"] > 0
            for v, base, reason in (("N_plus", "N0_img", "no_positive->N0_img"), ("N_pm", "N0_img", "no_positive->N0_img"), ("N_pm", "N_plus", "no_negative->N_plus")):
                if rows[v][q].get("fallback") == reason:
                    assert rows[v][q]["final_boxes"] == rows[base][q]["final_boxes"]
                    assert rows[v][q]["final_scores"] == rows[base][q]["final_scores"]
        if has_positive:
            assert cfg.get("empty_entry_contract", {}).get("matches_N_plus") is True
        if cfg["elapsed_minutes"] > 60:
            raise ValueError("Inference exceeded the locked 60-minute per-mode wall-time budget")
    assert all_ids == set(dev), "The full locked dev split was not completed"
    return {"status": "ARTIFACT_STRUCTURE_VALID", "n_shards": len(run_ids), "n_queries": len(dev),
            "n_images": len({r["image_id"] for r in dev.values()}), "effectiveness_evaluation": "WITHHELD_PENDING_LABEL_LOCK"}
