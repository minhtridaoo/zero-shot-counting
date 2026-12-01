"""Method/dataset illustration figures for the slides (derived; reads saved outputs only, no model run).

Usage (from repo root):
  python final/shared/figures/make_method_figures.py --data-root D:/MINHTRIHOCCODE/HOCKI5/CS331

--data-root must contain data_external/mucca_zenodo_19231375/MUCCA_1.0 (gitignored data).
Prediction file read from the repo: results/countgdpp/p1_test_kaggle_t4_20261111_1430/predictions_B2.jsonl
(test run 11/11: stage-1 = B0 boxes, pseudo-exemplar boxes, stage-2 boxes) for query t01_2 "bowls" on mcac_12.
Outputs (next to this script): m_b0_bowls.png, m_pseudo_bowls.png, m_pseudo_crop_{1,2,3}.png, m_b2_bowls.png,
m_gt_mcac12.png, make_method_figures_report.json
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PRED = REPO / "results/countgdpp/p1_test_kaggle_t4_20261111_1430/predictions_B2.jsonl"
SCALE = 3  # source image is 349x280; upscale so it stays sharp on a projector

RED, ORANGE, GREEN, BLUE, GRAY = (220, 40, 40), (245, 130, 0), (20, 150, 70), (30, 90, 200), (160, 160, 160)


def big(img):
    return img.resize((img.width * SCALE, img.height * SCALE), Image.LANCZOS)


def draw_boxes(img, bxs, color, width):
    im = big(img)
    dr = ImageDraw.Draw(im)
    for b in bxs:
        dr.rectangle([c * SCALE for c in b], outline=color, width=width)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True)
    mucca = Path(ap.parse_args().data_root) / "data_external/mucca_zenodo_19231375/MUCCA_1.0"

    row = None
    for line in open(PRED, encoding="utf-8"):
        d = json.loads(line)
        if d["query_id"] == "t01_2":
            row = d
    img = Image.open(mucca / "images" / f"{row['image_id']}.jpg").convert("RGB")
    assert img.size == (row["image_width"], row["image_height"])

    draw_boxes(img, row["stage1_boxes"], RED, 3).save(OUT / "m_b0_bowls.png")
    im = draw_boxes(img, row["stage1_boxes"], GRAY, 2)
    dr = ImageDraw.Draw(im)
    for b in row["pseudo_boxes"]:
        dr.rectangle([c * SCALE for c in b], outline=ORANGE, width=7)
    im.save(OUT / "m_pseudo_bowls.png")
    for i, (x1, y1, x2, y2) in enumerate(row["pseudo_boxes"], 1):
        pad = 6
        crop = img.crop((max(0, x1 - pad), max(0, y1 - pad), min(img.width, x2 + pad), min(img.height, y2 + pad)))
        big(crop).save(OUT / f"m_pseudo_crop_{i}.png")
    draw_boxes(img, row["stage2_boxes"], RED, 3).save(OUT / "m_b2_bowls.png")

    ann = json.load(open(mucca / "annotations.json", encoding="utf-8"))[f"{row['image_id']}.jpg"]
    names = json.load(open(mucca / "class_mapping.json", encoding="utf-8"))
    im = big(img)
    dr = ImageDraw.Draw(im)
    counts = {}
    colors = {"plates": BLUE, "bowls": GREEN}
    for (x, y), c in zip(ann["points"], ann["classes"]):
        name = names[str(c)]
        counts[name] = counts.get(name, 0) + 1
        r = 9
        dr.ellipse([x * SCALE - r, y * SCALE - r, x * SCALE + r, y * SCALE + r],
                   fill=colors.get(name, ORANGE), outline=(255, 255, 255), width=3)
    im.save(OUT / "m_gt_mcac12.png")

    report = {"query": row["query_id"], "image": row["image_id"], "B0_stage1_count": row["stage1_count"],
              "pseudo_scores": row["pseudo_scores"], "B2_final_count": row["final_count"],
              "gt_points_per_class": counts}
    (OUT / "make_method_figures_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
