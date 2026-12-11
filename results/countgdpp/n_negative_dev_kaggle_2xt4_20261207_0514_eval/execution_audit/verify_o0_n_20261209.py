"""Codex: verify saved CPU results and add descriptive audits. No evaluator/CI rerun."""
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "o0_n_eval_20261209"
ROOT = BASE / "repo"
H = "results/countgdpp/p_delta_human_eval_dev_20261203_1651"
E = "results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_eval"

def read(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))

def csvread(rel):
    with (ROOT / rel).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def jsonl(rel):
    return [json.loads(l) for l in (ROOT / rel).read_text(encoding="utf-8").splitlines() if l]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def close(x, y):
    assert math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-12), (x, y)

def main():
    source = json.loads((BASE / "audit/SOURCE_SNAPSHOT.json").read_text(encoding="utf-8"))
    for rel, record in source["files"].items():
        assert sha(ROOT / rel) == record["sha256"], rel
    for row in source["extracted_shard_files"]:
        assert sha(ROOT / "results/countgdpp" / row["path"]) == row["sha256"]
    sys.path.insert(0, str(ROOT / "experiments/n_negative"))
    import common_n as N
    N.check_lock(); N.PD.check_lock(); N.check_oracle_lock()
    o0 = read(f"{H}/summary.json")
    oracle = read("experiments/n_negative/oracle_manifest_v3.json")
    result = read(f"{E}/result.json")
    man = csvread("experiments/countgdpp/dev_test_v2/dev/manifest.csv")
    byq = {r["query_id"]: r for r in man}
    assert len(man) == 60 and len({r["image_id"] for r in man}) == 20
    pair = {i: s.split(":")[0] for s, imgs in read("experiments/countgdpp/dev_test_v2/selection_meta.json")["strata"].items() for i in imgs}
    def verify_metrics(counts, rows, table):
        present = [r for r in rows if r["presence_status"] == "present"]
        absent = [r for r in rows if r["presence_status"] == "absent"]
        for group, subset in [("all", rows), ("present", present)]:
            errors = [counts[r["query_id"]] - int(r["gt_count"]) for r in subset]
            assert table[group]["n"] == len(errors)
            close(table[group]["MAE"], sum(map(abs, errors)) / len(errors))
            close(table[group]["RMSE"], math.sqrt(sum(e * e for e in errors) / len(errors)))
        close(table["absent"]["FPR_absent"], sum(counts[r["query_id"]] > 0 for r in absent) / len(absent))
        close(table["absent"]["MeanAbsentCount"], sum(counts[r["query_id"]] for r in absent) / len(absent))
    raw = {v: {} for v in N.N_VARIANTS}
    for i in (0, 1):
        d = f"results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_g{i}"
        for v in raw:
            raw[v].update({r["query_id"]: r for r in jsonl(f"{d}/predictions_{v}.jsonl")})
    freeze = read("results/countgdpp/freeze_v2_20261111.json")
    for v, counts in result["per_query_counts"].items():
        assert set(counts) == set(byq)
        if v in raw:
            assert counts == {q: r["final_count"] for q, r in raw[v].items()}
        else:
            cfg, src = (freeze["main"], "P") if v == "P+F" else (freeze["companions_report_only"]["C6 = B0+F"], "B0")
            def normalize(x, bounds):
                low, high = bounds
                return .5 if low == high else min(1.0, max(0.0, (x - low) / (high - low)))
            assert counts == {q: sum(.5 * normalize(s, cfg["bounds"]["countgd"]) + .5 * normalize(c, cfg["bounds"]["clip"]) >= cfg["threshold"]
                                      for s, c in zip(r["final_scores"], r["final_clip"])) for q, r in raw[src].items()}
        table = result["summary"][v]
        verify_metrics(counts, man, table)
        for pt in ("distinct", "confusable"):
            subset = [r for r in man if pair[r["image_id"]] == pt]
            verify_metrics(counts, subset, table["by_pair_type"][pt])
        errors = [counts[r["query_id"]] - int(r["gt_count"]) for r in man if r["presence_status"] == "present"]
        close(table["present_errors"]["signed_mean"], sum(errors) / len(errors))
        assert table["present_errors"]["over_sum"] == sum(max(e, 0) for e in errors)
        assert table["present_errors"]["under_sum"] == sum(max(-e, 0) for e in errors)
    for contrast, c in result["comparisons_image_bootstrap"].items():
        x, y = contrast.split(" - ")
        dx = {q: abs(result["per_query_counts"][x][q] - int(byq[q]["gt_count"])) - abs(result["per_query_counts"][y][q] - int(byq[q]["gt_count"])) for q in byq}
        close(c["diff"], sum(dx.values()) / len(dx))
        assert (c["better"], c["worse"], c["same"]) == tuple(sum(predicate(d) for d in dx.values()) for predicate in (lambda d: d < 0, lambda d: d > 0, lambda d: d == 0))
    la = {r["crop_id"]: r["label"].strip() for r in csvread(f"{H}/labels.csv")}
    lb = {r["crop_id"]: r["label"].strip() for r in csvread(f"{H}/labels_subset.csv")}
    key = {r["crop_id"]: r for r in read(f"{H}/blind_key.json")}
    assert Counter(la.values()) == o0["label_counts"]
    disagreements = [{"crop_id": q, "query_id": key[q]["query_id"], "Trieu": la[q], "Tri": lb[q]} for q in sorted(lb) if la[q] != lb[q]]
    assert len(disagreements) == 2
    po = 1 - len(disagreements) / len(lb)
    ac, bc = Counter(la[q] for q in lb), Counter(lb.values())
    pe = sum(ac[k] * bc[k] for k in set(ac) | set(bc)) / len(lb)**2
    close(o0["agreement"]["observed_agreement"], po)
    close(o0["agreement"]["kappa"], (po - pe) / (1 - pe))
    assert len(oracle["Q_ok"]) == 33 and len(oracle["Q_change"]) == 3 and len(oracle["Q_same"]) == 30
    assert set(oracle["Q_change"]) | set(oracle["Q_same"]) == {r["query_id"] for r in oracle["Q_ok"]}
    assert not set(oracle["Q_change"]) & set(oracle["Q_same"])
    genuine = [q for q, r in raw["N_pm"].items() if not r.get("fallback")]
    assert len(genuine) == 20
    assert all(raw["N_pm"][q]["pos_boxes"] == raw["N_plus"][q]["pos_boxes"] for q in byq)
    assert all(raw["N_pm"][q]["n_pos"] == raw["N_plus"][q]["n_pos"] for q in byq)
    assert all(raw["N_pm"][q]["negative_texts"] == raw["N_plus"][q]["negative_texts"] for q in byq)
    runtime = {}
    for v, rows in raw.items():
        actual = [r for r in rows.values() if r.get("ms") is not None and not r.get("fallback")]
        runtime[v] = {"records_without_fallback_with_ms": len(actual), "mean_forward_ms": sum(r["ms"] for r in actual) / len(actual),
                      "max_record_peak_mib": max(r.get("peak_gpu_mb") or 0 for r in rows.values()),
                      "positive_exemplars_total": sum(r["n_pos"] for r in rows.values()),
                      "negative_exemplars_total": sum(sum(r.get("n_neg") or []) for r in rows.values())}
    guards = {}
    for baseline in ("N0_img", "N_plus", "C6", "P+F"):
        x, y = result["summary"]["N_pm"], result["summary"][baseline]
        guards[baseline] = {"mae_gap": x["all"]["MAE"] - y["all"]["MAE"],
                            "present_gap": x["present"]["MAE"] - y["present"]["MAE"],
                            "absent_fpr_gap": x["absent"]["FPR_absent"] - y["absent"]["FPR_absent"],
                            "absent_mean_gap": x["absent"]["MeanAbsentCount"] - y["absent"]["MeanAbsentCount"]}
    report = {"status": "POST_EVALUATION_VERIFIED", "created_vn": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"),
              "author": "Codex (AI); descriptive audit only; no model or bootstrap rerun", "source_files_unchanged": len(source["files"]),
              "extracted_shard_files_unchanged": len(source["extracted_shard_files"]), "locked_hashes_pass": True,
              "metrics_independently_recomputed_from_saved_counts": "9 branches, all/present/absent and both pair types; frozen F verified",
              "bootstrap_point_differences_and_pairwise_signs_verified": True, "ci_resampled_again": False,
              "agreement_disagreements": disagreements, "no_relabeling": True,
              "actual_added_negative_exemplar_queries": {"n": len(genuine), "images": len({byq[q]["image_id"] for q in genuine}), "queries": sorted(genuine)},
              "N_pm_and_N_plus_same_positive_boxes_k_and_negative_texts": True, "forward_measurements": runtime,
              "runtime_caveats": ["N_pm stage2_runs=29 includes 9 cached copies of N_plus; only 20 N_pm forwards add negative exemplars.",
                                  "Original mean_ms for N+/N_pm mixes fallback and cache timings; supplemental means exclude fallback records.",
                                  "run_config peak_gpu_memory_mb is sampled after reset_peak_memory_stats on each predict; use max per-record peaks, not final config value, for observed peak."],
              "guards_N_pm_minus_baseline": guards,
              "output_sha256": {r: sha(ROOT / r) for r in [f"{H}/summary.json", "experiments/n_negative/oracle_manifest_v3.json", "experiments/n_negative/ORACLE_LOCK.json", f"{E}/result.json"]}}
    target = ROOT / E / "POST_EVALUATION_AUDIT_20261209.json"
    with target.open("x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
