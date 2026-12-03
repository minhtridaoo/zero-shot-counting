"""Bước 4 — chỉ phân xử khung bị hai câu hỏi tranh nhau, CHỈ DEV (khai báo: KHAI_BAO_TRUOC_TRANH_CHAP_20261203.md).

Không chạy mô hình, không tính CLIP mới: dùng cosine đã lưu của thí nghiệm A (22/11). Chỉ import từ xy_clip_assign_dev.py.
Dừng (không báo số) nếu: bản khai báo khác hash đã khóa; hash đầu vào sai; MAE dev gốc không tái lập; cosine cache lệch bundle.

  python experiments/xy_clip_assign/contested_only_dev.py --mucca <MUCCA_1.0> --check-only
  python experiments/xy_clip_assign/contested_only_dev.py --mucca <MUCCA_1.0> --out results/countgdpp/xy_contested_dev_<stamp>
"""
import argparse, csv, json, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from xy_clip_assign_dev import (ROOT, SHA, SHA_ANN, SHA_CLASSES, DEV_MAE, IOU_T, N_BOOT, SEED, CLIP_TOL,  # noqa: E402
                                sha, load_inputs, keep_idx, iou, inside, mae_of)

DECL = HERE / "KHAI_BAO_TRUOC_TRANH_CHAP_20261203.md"
LOCK = ROOT / "experiments/p_delta/PROTOCOL_LOCK.json"
CACHE = ROOT / "results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json"
META = ROOT / "experiments/countgdpp/dev_test_v2/selection_meta.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mucca", required=True)
    ap.add_argument("--out")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if sha(DECL) != lock["step4_declaration_sha256"]:
        raise SystemExit("Bản khai báo bước 4 khác hash đã khóa. Dừng.")
    if sha(CACHE) != lock["input_sha256"]["results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json"]:
        raise SystemExit("Sai hash cache cosine. Dừng.")
    man, cfgs, src, ann, classes = load_inputs(Path(a.mucca))
    base = {n: {r["query_id"]: keep_idx(cfg, src[cfg["source"]][r["query_id"]]) for r in man} for n, cfg in cfgs.items()}
    for n, K in base.items():
        got = mae_of({q: len(v) for q, v in K.items()}, man)
        if abs(got - DEV_MAE[n]) > 1e-9:
            raise SystemExit(f"Không tái lập MAE dev của {n}: {got} != {DEV_MAE[n]}")
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    tidx = {t: i for i, t in enumerate(cache["texts"])}
    worst = 0.
    for source in ("B0", "tau0.200"):
        for r in man:
            sims, row = cache["cos"][f"{source}|{r['query_id']}"], src[source][r["query_id"]]
            if len(sims) != len(row["boxes"]):
                raise SystemExit(f"Cache không khớp số khung {source} {r['query_id']}. Dừng.")
            if sims:
                worst = max(worst, max(abs(s[tidx[r["prompt"]]] - c) for s, c in zip(sims, row["clip"])))
    if worst >= CLIP_TOL:
        raise SystemExit(f"Cosine cache lệch bundle {worst:.2e}. Dừng.")
    print(f"Khai báo khớp hash; đầu vào khớp; tái lập MAE dev {DEV_MAE}; cache lệch bundle tối đa {worst:.2e}")
    if a.check_only:
        print("CHECK-ONLY: dừng trước khi tính kết quả."); return
    if not a.out:
        raise SystemExit("Cần --out")
    out = ROOT / a.out
    if out.exists():
        raise SystemExit("Đã có thư mục kết quả. Chạy một lần; không ghi đè.")

    by_img = {}
    for r in man:
        by_img.setdefault(r["image_id"], []).append(r)
    boxes_of = lambda n, q, idx: [src[cfgs[n]["source"]][q]["boxes"][i] for i in idx]

    keep, contested_log = dict(base), {}
    for n, cfg in cfgs.items():
        K, log = {}, {}
        for img, rows in by_img.items():
            for r in rows:
                q = r["query_id"]; mine = base[n][q]
                sims = cache["cos"][f"{cfg['source']}|{q}"]
                kept, cont, dropped = [], 0, []
                for i in mine:
                    b = src[cfg["source"]][q]["boxes"][i]
                    rivals = [o for o in rows if o["query_id"] != q and
                              any(iou(b, bb) >= IOU_T for bb in boxes_of(n, o["query_id"], base[n][o["query_id"]]))]
                    if not rivals:
                        kept.append(i); continue
                    cont += 1
                    if all(sims[i][tidx[r["prompt"]]] >= sims[i][tidx[o["prompt"]]] for o in rivals):
                        kept.append(i)
                    else:
                        dropped.append(i)
                K[q] = kept; log[q] = dict(contested=cont, dropped=dropped)
        keep[f"{n}+T"] = K; contested_log[n] = log

    boxes = {n: {q: boxes_of(n.split("+T")[0], q, idx) for q, idx in K.items()} for n, K in keep.items()}
    counts = {n: {q: len(v) for q, v in K.items()} for n, K in keep.items()}
    pres = [r for r in man if r["presence_status"] == "present"]
    absn = [r for r in man if r["presence_status"] == "absent"]
    imgs = sorted(by_img)
    strata = json.loads(META.read_text(encoding="utf-8"))["strata"]
    kind = {img: s.split(":")[0] for s, ims in strata.items() for img in ims}

    def per_image(n):
        res = {}
        for i in imgs:
            P = [r for r in by_img[i] if r["presence_status"] == "present"]
            s = nn = 0
            if len(P) == 2:
                X, Y = (boxes[n][r["query_id"]] for r in P)
                s = sum(any(iou(b, o) >= IOU_T for o in Y) for b in X) + sum(any(iou(b, o) >= IOU_T for o in X) for b in Y)
                nn = len(X) + len(Y)
            e = sum(abs(counts[n][r["query_id"]] - int(r["gt_count"])) for r in P)
            res[i] = (s, nn, e, len(P))
        return res

    def point_class(r, b):
        pa = ann[r["image_id"] + ".jpg"]; cls = int(r["class_id"])
        own = [p for p, k in zip(pa["points"], pa["classes"]) if k == cls]
        oth = [p for p, k in zip(pa["points"], pa["classes"]) if k != cls]
        return "correct" if any(inside(b, p) for p in own) else "other_class_only" if any(inside(b, p) for p in oth) else "no_point"

    def point_check(n):
        c = dict(correct=0, other_class_only=0, no_point=0)
        for r in pres:
            for b in boxes[n][r["query_id"]]:
                c[point_class(r, b)] += 1
        tot = sum(c.values()); c["kept_boxes_present"] = tot
        c.update({k + "_rate": (c[k] / tot if tot else None) for k in ("correct", "other_class_only", "no_point")})
        return c

    PI = {n: per_image(n) for n in keep}
    summary = {}
    for n in keep:
        s = sum(v[0] for v in PI[n].values()); nn = sum(v[1] for v in PI[n].values())
        e = [counts[n][r["query_id"]] - int(r["gt_count"]) for r in pres]
        by_pt = {}
        for pt in ("distinct", "confusable"):
            pp = [r for r in pres if kind.get(r["image_id"]) == pt]
            ii = [i for i in imgs if kind.get(i) == pt]
            ss = sum(PI[n][i][0] for i in ii); n2 = sum(PI[n][i][1] for i in ii)
            by_pt[pt] = dict(n_images=len(ii), MAE_present=mae_of(counts[n], pp) if pp else None, shared_xy=ss / n2 if n2 else None)
        summary[n] = dict(MAE_all=mae_of(counts[n], man), MAE_present=mae_of(counts[n], pres),
                          FPR_absent=sum(counts[n][r["query_id"]] > 0 for r in absn) / len(absn),
                          overcount_present=sum(x for x in e if x > 0), undercount_present=-sum(x for x in e if x < 0),
                          shared_xy=(s / nn if nn else None), shared_boxes=s, xy_boxes=nn, point_check=point_check(n), by_pair_type=by_pt)
    for n, log in contested_log.items():
        dropped_cls = dict(correct=0, other_class_only=0, no_point=0)
        for r in pres:
            for i in log[r["query_id"]]["dropped"]:
                dropped_cls[point_class(r, src[cfgs[n]["source"]][r["query_id"]]["boxes"][i])] += 1
        summary[f"{n}+T"]["arbitration"] = dict(contested_boxes=sum(v["contested"] for v in log.values()),
                                                dropped_boxes=sum(len(v["dropped"]) for v in log.values()), dropped_present_by_point=dropped_cls)

    def boot(A, B):
        def stat(sample):
            sa = sum(PI[A][i][0] for i in sample); na = sum(PI[A][i][1] for i in sample)
            sb = sum(PI[B][i][0] for i in sample); nb = sum(PI[B][i][1] for i in sample)
            ea = sum(PI[A][i][2] for i in sample); eb = sum(PI[B][i][2] for i in sample); k = sum(PI[A][i][3] for i in sample)
            return ((sa / na if na else 0.) - (sb / nb if nb else 0.), (ea - eb) / k if k else 0.)
        rng = random.Random(SEED)
        bs = [stat([rng.choice(imgs) for _ in imgs]) for _ in range(N_BOOT)]
        d = stat(imgs); c0 = sorted(x[0] for x in bs); c1 = sorted(x[1] for x in bs)
        return dict(A=A, B=B, d_shared_xy=d[0], ci_shared_xy=[c0[124], c0[4874]], d_MAE_present=d[1], ci_MAE_present=[c1[124], c1[4874]])

    comps = []
    for role, A, B in (("primary", "P+F+T", "P+F"), ("secondary", "C6+T", "C6"), ("secondary", "B0+T", "B0")):
        c = boot(A, B); c["role"] = role
        helps = c["ci_shared_xy"][1] < 0 and c["d_MAE_present"] <= 0
        c["reading"] = ("có ích trên dev (thăm dò)" if helps else
                        "đánh đổi" if c["ci_shared_xy"][1] < 0 else "không giúp")
        comps.append(c)

    out.mkdir(parents=True)
    res = dict(status="XY_CONTESTED_ONLY_DEV_EXPLORATORY", declaration=str(DECL.relative_to(ROOT).as_posix()), declaration_sha256=sha(DECL),
               scope="chỉ dev (đã dùng để chọn F và cho thí nghiệm A); thăm dò; không thay kết quả chính; không chạy test",
               inputs={str(p.relative_to(ROOT)): h for p, h in SHA.items()}, cache=str(CACHE.relative_to(ROOT).as_posix()), cache_sha256=sha(CACHE),
               annotations_sha256=SHA_ANN, class_mapping_sha256=SHA_CLASSES, cache_vs_bundle_max_abs_diff=worst, base_mae_reproduced=DEV_MAE,
               summary=summary, comparisons=comps, per_query_counts=counts,
               dropped=({n: {q: v["dropped"] for q, v in log.items() if v["dropped"]} for n, log in contested_log.items()}), tool_sha256=sha(__file__))
    (out / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    with (out / "per_query.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["query_id", "image_id", "prompt", "presence_status", "gt_count", *keep])
        for r in man:
            w.writerow([r["query_id"], r["image_id"], r["prompt"], r["presence_status"], r["gt_count"], *(counts[n][r["query_id"]] for n in keep)])
    print(f"\n{'cách':<10}{'MAE':>7}{'MAE có mặt':>12}{'FPR':>6}{'dùng chung':>12}{'đúng loại':>11}{'thừa/thiếu':>12}")
    for n, m in summary.items():
        print(f"{n:<10}{m['MAE_all']:>7.2f}{m['MAE_present']:>12.2f}{m['FPR_absent']:>6.2f}{(m['shared_xy'] or 0):>12.1%}"
              f"{(m['point_check']['correct_rate'] or 0):>11.1%}{m['overcount_present']:>6}/{m['undercount_present']:<5}")
    for n in cfgs:
        print(n + "+T", summary[n + "+T"]["arbitration"])
    for c in comps:
        print(f"{c['role']:<10} {c['A']} − {c['B']}: dùng chung {c['d_shared_xy']:+.3f} [{c['ci_shared_xy'][0]:+.3f}, {c['ci_shared_xy'][1]:+.3f}]"
              f" | MAE có mặt {c['d_MAE_present']:+.2f} [{c['ci_MAE_present'][0]:+.2f}, {c['ci_MAE_present'][1]:+.2f}] → {c['reading']}")
    print("Saved:", out)


if __name__ == "__main__":
    main()
