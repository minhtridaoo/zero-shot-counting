"""Tự kiểm trên DỮ LIỆU GIẢ — CPU, thư viện chuẩn, không nạp mô hình, không ghi file. Không phải kết quả.

  1. negative_names_v3.json dựng lại đúng byte (tất định).
  2. Bộ chọn mẫu §6.3: loại hòa lớp, dưới ngưỡng, box suy biến; tối đa 3; thứ tự score giảm rồi proposal_id; một proposal một lớp.
  3. Token: chia nhóm theo ".", đếm token exemplar theo nhóm; entry âm rỗng giữ vị trí.
  4. evaluate_n dựng lại đúng số đã khóa từ prediction PΔ (B0 6.28, B2 9.15, P 8.85, C6 4.02, P+F 3.53) và đủ ba trạng thái quyết định.
  5. evaluate_o1 trên số giả: Q_change rỗng, một ảnh, đủ ảnh.

  python experiments/n_negative/selftest_fake.py
"""
import copy
import glob
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_n as N  # noqa: E402
import evaluate_n as EN  # noqa: E402
import evaluate_o1 as EO  # noqa: E402

FAILS = []


def check(name, cond):
    print(("  OK   " if cond else "  FAIL ") + name)
    if not cond:
        FAILS.append(name)


def t_names():
    print("1. Tên âm")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(N.HERE / "make_negative_names.py"), "--check"], capture_output=True, text=True)
    check("negative_names_v3.json dựng lại khớp byte", r.returncode == 0)
    d = json.loads(N.NEG_NAMES.read_text(encoding="utf-8"))
    check("60 query, mỗi query 2 tên N0-img và 2 tên N0-rand", len(d["queries"]) == 60 and all(len(q["n0_img"]) == 2 and len(q["n0_rand"]) == 2 for q in d["queries"]))
    check("không tên âm nào trùng tên đích", all(q["target"] not in q["n0_img"] + q["n0_rand"] for q in d["queries"]))
    check("danh sách âm đã sắp chữ cái", all(q["n0_img"] == sorted(q["n0_img"]) and q["n0_rand"] == sorted(q["n0_rand"]) for q in d["queries"]))
    row = dict(image_id="mcac_9", query_id="d01_1", prompt="plates")
    a = N.n0_rand_names(row, N.vocabulary_from_meta(), N.prompt_fix(), {})
    b = N.n0_rand_names(row, N.vocabulary_from_meta(), N.prompt_fix(), {})
    check("N0-rand tất định", a == b)


def t_selector():
    print("2. Bộ chọn mẫu")
    # caption: [CLS] plates . cups . key holders . [SEP] + đệm
    ids = [101, 5001, 1012, 5002, 1012, 5003, 5004, 1012, 102] + [0] * 7
    L = len(ids)
    def row(target, a, b, c):   # score theo vị trí token: plates=1, cups=3, key=5, holders=6
        r = [0.0] * L; r[1] = target; r[3] = a; r[5] = b; r[6] = c; r[2] = 0.99; r[8] = 0.99   # "." và [SEP] điểm cao: phải bị bỏ qua
        return r
    good = [0.5, 0.5, 0.2, 0.2]
    scores = [row(.9, .1, .1, .1), row(.8, .1, .1, .1), row(.7, .1, .1, .1), row(.6, .1, .1, .1),   # 4 dương -> giữ 3
              row(.5, .5, .1, .1),                                                                   # hòa đích/cups -> loại
              row(.2, .1, .1, .1),                                                                   # dưới 0.23 -> loại
              row(.1, .6, .1, .1),                                                                   # âm 1 (cups)
              row(.1, .1, .2, .7),                                                                   # âm 2 (key holders, max subword)
              row(.95, .1, .1, .1)]                                                                  # box suy biến -> loại
    boxes = [good] * 8 + [[0.5, 0.5, 0.0, 0.2]]
    s = N.select_exemplars(scores, boxes, ids, (100, 100), 3)
    pos = [x["proposal_id"] for x in s["per_class"][0]]
    check("giữ tối đa 3 mẫu dương, xếp score giảm", pos == [0, 1, 2])
    check("hòa lớp bị loại", s["rejected"]["tie"] == 1)
    check("dưới ngưỡng bị loại", s["rejected"]["below_tau"] == 1)
    check("box suy biến bị loại", s["rejected"]["invalid_box"] == 1)
    check("mẫu âm đúng nhóm (cups / key holders theo max subword)",
          [x["proposal_id"] for x in s["per_class"][1]] == [6] and [x["proposal_id"] for x in s["per_class"][2]] == [7])
    s2 = N.select_exemplars([row(.8, .1, .1, .1), row(.8, .1, .1, .1)], [good, good], ids, (100, 100), 3)
    check("hòa thứ hạng xử lý bằng proposal_id tăng", [x["proposal_id"] for x in s2["per_class"][0]] == [0, 1])
    try:
        N.select_exemplars(scores, boxes, ids, (100, 100), 4); ok = False
    except ValueError:
        ok = True
    check("sai số lớp so với số nhóm token -> dừng", ok)


def t_tokens():
    print("3. Token và entry âm")
    ids = [101, 5001, 1008, 1008, 1012, 5002, 1008, 1012, 5003, 1012, 102]
    check("đếm token exemplar theo nhóm", N.exemplar_counts(ids) == [2, 1, 0])
    check("nhóm token bỏ token exemplar và token đặc biệt", N.token_groups(ids) == [[1], [5], [8]])
    e = N.negative_entries([[], [[1, 2, 3, 4]]], image="IMG")
    check("một entry cho mỗi tên âm, entry rỗng giữ vị trí", len(e) == 2 and e[0]["points"] == [] and e[1]["points"] == [[1, 2, 2.0, 3, 4, 3.0]])
    check("cxcywh -> xyxy có kẹp biên", N.cxcywh_to_xyxy([0.05, 0.5, 0.2, 0.2], 100, 100) == [0, 40.0, 15.0, 60.0])


def pdelta_rows():
    rows = {}
    for v in ("B0", "B2", "P"):
        rows[v] = {}
        for f in glob.glob(str(N.ROOT / f"results/countgdpp/p_delta_dev_kaggle_2xt4_20261204_0032_g*/predictions_{v}.jsonl")):
            for r in N.read_jsonl(f):
                rows[v][r["query_id"]] = r
    return rows


def t_evaluate_n():
    print("4. evaluate_n (B0/B2/P thật từ PΔ; nhánh N giả)")
    man = N.read_manifest(); qids = [r["query_id"] for r in man]
    base = pdelta_rows()
    if not all(len(base[v]) == 60 for v in base):
        check("có prediction PΔ để dựng lại", False); return
    gt = {r["query_id"]: int(r["gt_count"]) for r in man}
    def fake_exact():
        return {q: dict(base["B0"][q], final_scores=[0.5] * gt[q], final_boxes=[[0, 0, 1, 1]] * gt[q], final_clip=None) for q in qids}
    rows = dict(B0=base["B0"], B2=base["B2"], P=base["P"], N0_img=base["B0"], N0_rand=base["B0"], N_plus=base["P"], N_pm=base["P"])
    comp = {v: True for v in N.N_VARIANTS}
    res = EN.evaluate(man, qids, rows, [], comp, n_boot=500)
    t = res["summary"]
    want = dict(B0=6.28, B2=9.15, P=8.85, C6=4.02, **{"P+F": 3.53})
    check("dựng lại MAE đã khóa " + ", ".join(f"{k} {t[k]['all']['MAE']:.2f}" for k in want),
          all(abs(t[k]["all"]["MAE"] - v) < 0.005 for k, v in want.items()))
    check("N± tệ hơn N0-img -> main_signal FAIL", res["criteria"]["main_signal"]["state"] == "FAIL")
    rows2 = dict(rows, N_pm=fake_exact(), N_plus=base["B0"])
    res2 = EN.evaluate(man, qids, rows2, [], comp, n_boot=500)
    check("N± đếm đúng GT -> main_signal PASS", res2["criteria"]["main_signal"]["state"] == "PASS")
    check("N± đếm đúng GT -> practical_signal PASS", res2["criteria"]["practical_signal"]["state"] == "PASS")
    rows3 = dict(rows, N_pm={q: r for q, r in fake_exact().items() if q != qids[0]})
    comp3 = dict(comp, N_pm=False)
    res3 = EN.evaluate(man, qids, {k: v for k, v in rows3.items()}, [], comp3, n_boot=500)
    check("N± thiếu 1 query -> INSUFFICIENT, không bỏ query", res3["criteria"]["main_signal"]["state"] == "INSUFFICIENT"
          and "N_pm" in res3["criteria"]["incomplete_variants"])
    bad = copy.deepcopy(base["B0"]); bad[qids[0]]["final_scores"] = bad[qids[0]]["final_scores"] + [0.5]
    bad[qids[0]]["final_clip"] = (bad[qids[0]]["final_clip"] or []) + [0.2]
    try:
        EN.evaluate(man, qids, dict(rows, B0=bad), [], comp, n_boot=200); ok = False
    except SystemExit:
        ok = True
    check("B0 lệch bundle gốc -> dừng", ok)


def t_evaluate_o1():
    print("5. evaluate_o1 (số giả)")
    man = N.read_manifest()
    pres = [r for r in man if r["presence_status"] == "present"]
    gt = {r["query_id"]: int(r["gt_count"]) for r in man}
    def om(qs, change):
        return dict(counts={}, labeler_exposure="giả", Q_ok=[dict(query_id=q) for q in qs], Q_change=change)
    def rows(qs, true_fn):
        return dict(B0={q: dict(final_count=gt[q] + 5) for q in qs}, O_top1={q: dict(final_count=gt[q] + 4) for q in qs},
                    O_true={q: dict(final_count=true_fn(q)) for q in qs})
    qs = [r["query_id"] for r in pres[:12]]
    r1 = EO.evaluate(om(qs, []), rows(qs, lambda q: gt[q]), n_boot=200)
    check("Q_change rỗng -> không xác định", r1["delta_select_Q_change"]["state"] == "UNDEFINED")
    one = [q for q in qs if man[[r["query_id"] for r in man].index(q)]["image_id"] == man[[r["query_id"] for r in man].index(qs[0])]["image_id"]]
    r2 = EO.evaluate(om(qs, one), rows(qs, lambda q: gt[q]), n_boot=200)
    check("Q_change 1 ảnh -> chỉ mô tả, không CI", r2["delta_select_Q_change"]["ci95"] is None)
    r3 = EO.evaluate(om(qs, qs), rows(qs, lambda q: gt[q]), n_boot=200)
    check("O-true đúng GT -> Δ_select ≤ −0.30 và Δ_use ≤ 0", r3["delta_select_Q_change"]["diff"] <= -0.3 and r3["delta_use_Q_ok"]["diff"] <= 0)
    r4 = EO.evaluate(om(qs, qs), dict(rows(qs, lambda q: gt[q]), O_true={}), n_boot=200)
    check("thiếu nhánh -> INSUFFICIENT", r4["status"] == "INSUFFICIENT")


def t_oracle():
    print("6. make_oracle_manifest (nhãn giả, file tạm ngoài repo)")
    import csv
    import tempfile
    import make_oracle_manifest as MO
    key_path = N.HUMAN_EVAL_DIR / "blind_key.json"
    key = json.loads(key_path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        def write(fn):
            p = Path(tmp) / "labels.csv"
            with open(p, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f); w.writerow(["crop_id", "label"])
                for k in key:
                    w.writerow([k["crop_id"], fn(k)])
            return p
        r1 = MO.build(write(lambda k: "single_target"), key_path, "giả")
        check("mọi crop single_target -> Q_change rỗng, Q_ok = query có mặt có ứng viên hợp lệ",
              r1["counts"]["Q_change"] == 0 and r1["counts"]["Q_ok"] == r1["counts"]["Q_cand"] and r1["counts"]["Q_present"] == 40)
        r2 = MO.build(write(lambda k: "wrong_class" if k["rank"] == 1 else "single_target"), key_path, "giả")
        check("rank 1 sai lớp -> query có >1 ứng viên vào Q_change, O-true rank > 1",
              r2["counts"]["Q_change"] > 0 and all(x["O_true"]["rank"] > 1 for x in r2["Q_ok"] if x["in_Q_change"]))
        r3 = MO.build(write(lambda k: "uncertain"), key_path, "giả")
        check("không crop single_target -> Q_ok rỗng, có cảnh báo", r3["counts"]["Q_ok"] == 0 and r3["warnings"])


if __name__ == "__main__":
    t_names(); t_selector(); t_tokens(); t_evaluate_n(); t_evaluate_o1(); t_oracle()
    print("SELFTEST:", "PASS" if not FAILS else f"FAIL ({len(FAILS)}): {FAILS}")
    raise SystemExit(1 if FAILS else 0)
