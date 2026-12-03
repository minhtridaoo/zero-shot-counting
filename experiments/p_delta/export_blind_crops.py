"""Bước 1 (v2 §5.2): xuất 198 crop ứng viên top-5 của dev để gán nhãn MÙ. Không chạy mô hình, không đọc điểm cho người gán.

Tạo hai nơi:
  1. GÓI GÁN NHÃN (--package-dir, mặc định HANDOFF/p_delta_label_package_<stamp>/, đã .gitignore vì có ảnh):
       label_tool.html  — mở bằng trình duyệt, gán nhãn, bấm "Tải labels.csv"
       img/crop_XXX.png (đúng ô cắt CLIP/CountGD++ thấy), img/zoom_XXX.jpg (vùng quanh khung), img/full_XXX.jpg (cả ảnh)
       items.json — chỉ crop_id, tên lớp cần đếm, đường dẫn ảnh (KHÔNG có điểm, thứ hạng, query, biến thể)
  2. KHÓA (results/countgdpp/p_delta_human_eval_dev_<stamp>/, chỉ json/csv):
       blind_key.json — crop_id -> query_id, proposal_id. Người gán KHÔNG mở file này trước khi nộp nhãn.
       export_config.json — hash đầu vào, seed, danh sách 40 crop gán lại để đo đồng thuận.

Thứ tự crop xáo bằng seed 331. Cắt bằng p4_clip_score.crop_box (làm tròn + clamp, không đệm), giống CLIP verifier.

  python experiments/p_delta/export_blind_crops.py --mucca <MUCCA_1.0> --stamp 20261203_HHMM
"""
import argparse
import html
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.CG))
from p4_clip_score import crop_box  # noqa: E402  (chỉ import)

LABELS = [("single_target", "Một vật đích rõ ràng, dùng làm mẫu được"),
          ("wrong_class", "Vật thuộc loại khác, không có vật đích rõ ràng"),
          ("multi_object", "Chứa nhiều vật đáng kể (có thể có vật đích)"),
          ("uncertain", "Không đủ căn cứ để quyết")]
N_AGREEMENT = 40


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mucca", required=True, help="Thư mục MUCCA_1.0 (có images/)")
    ap.add_argument("--stamp", required=True, help="Ví dụ 20261203_2100")
    ap.add_argument("--package-dir", help="Nơi ghi gói gán nhãn (có ảnh). Mặc định HANDOFF/p_delta_label_package_<stamp>")
    a = ap.parse_args()
    from PIL import Image, ImageDraw

    C.check_lock()
    mucca = Path(a.mucca)
    rows = C.read_jsonl(C.CANDIDATES)
    if len(rows) != 60:
        raise SystemExit("candidates.jsonl dev phải có 60 query. Dừng.")
    items = [(r, c) for r in rows for c in r["candidates"]]
    if len(items) != 198 or not all(c["valid"] for _, c in items):
        raise SystemExit(f"Kỳ vọng 198 ứng viên hợp lệ, có {len(items)}. Dừng.")
    rng = random.Random(C.SEED)
    order = list(range(len(items))); rng.shuffle(order)
    agreement = sorted(random.Random(C.SEED + 1).sample(range(1, len(items) + 1), N_AGREEMENT))

    pkg = Path(a.package_dir) if a.package_dir else C.ROOT / f"HANDOFF/p_delta_label_package_{a.stamp}"
    key_dir = C.ROOT / f"results/countgdpp/p_delta_human_eval_dev_{a.stamp}"
    for d in (pkg, key_dir):
        if d.exists():
            raise SystemExit(f"Đã có {d}. Không ghi đè.")
    (pkg / "img").mkdir(parents=True); key_dir.mkdir(parents=True)

    key, public, cache = [], [], {}
    for n, idx in enumerate(order, start=1):
        r, c = items[idx]
        cid = f"crop_{n:03d}"
        if r["image_id"] not in cache:
            cache[r["image_id"]] = Image.open(mucca / "images" / f"{r['image_id']}.jpg").convert("RGB")
        im = cache[r["image_id"]]
        W, H = im.size
        x1, y1, x2, y2 = crop_box(c["box_xyxy"], W, H)
        im.crop((x1, y1, x2, y2)).save(pkg / "img" / f"{cid}.png")
        bw, bh = x2 - x1, y2 - y1
        pad = max(bw, bh, 40)
        zx1, zy1, zx2, zy2 = max(0, x1 - pad), max(0, y1 - pad), min(W, x2 + pad), min(H, y2 + pad)
        zoom = im.crop((zx1, zy1, zx2, zy2)).copy()
        ImageDraw.Draw(zoom).rectangle((x1 - zx1, y1 - zy1, x2 - zx1 - 1, y2 - zy1 - 1), outline=(255, 0, 0), width=2)
        zoom.save(pkg / "img" / f"zoom_{cid}.jpg", quality=92)
        full = im.copy()
        ImageDraw.Draw(full).rectangle((x1, y1, x2 - 1, y2 - 1), outline=(255, 0, 0), width=max(2, round(max(W, H) / 300)))
        full.thumbnail((1280, 1280)); full.save(pkg / "img" / f"full_{cid}.jpg", quality=88)
        key.append(dict(crop_id=cid, query_id=r["query_id"], image_id=r["image_id"], prompt=r["prompt"],
                        proposal_id=c["proposal_id"], rank=c["rank"], box_xyxy=c["box_xyxy"], crop_box=[x1, y1, x2, y2]))
        public.append(dict(crop_id=cid, prompt=r["prompt"], crop=f"img/{cid}.png", zoom=f"img/zoom_{cid}.jpg",
                           full=f"img/full_{cid}.jpg", crop_size=[bw, bh], agreement_subset=n in agreement))

    C.write_json(pkg / "items.json", public)
    (pkg / "label_tool.html").write_text(tool_html(public), encoding="utf-8", newline="\n")
    (pkg / "labels_template.csv").write_text("crop_id,label,note,labeler\n" + "".join(f"{p['crop_id']},,,\n" for p in public),
                                             encoding="utf-8", newline="\n")
    (pkg / "HUONG_DAN_GAN_NHAN.md").write_text(GUIDE, encoding="utf-8", newline="\n")
    C.write_json(key_dir / "blind_key.json", key)
    C.write_json(key_dir / "export_config.json", dict(
        status="BLIND_EXPORT", protocol="reports/HUONG_THU_P_DELTA_V2_20261203.md", protocol_sha256=C.sha(C.PROTOCOL),
        candidates=str(C.CANDIDATES.relative_to(C.ROOT).as_posix()), candidates_sha256=C.sha(C.CANDIDATES),
        n_crops=len(key), seed=C.SEED, agreement_subset=[f"crop_{i:03d}" for i in agreement], package_dir=str(pkg),
        labels=[l for l, _ in LABELS], tool_sha256=C.sha(__file__)))
    print(f"Gói gán nhãn: {pkg} ({len(public)} crop) | khóa: {key_dir / 'blind_key.json'}")
    print("Gửi người gán THƯ MỤC GÓI (nén zip). Không gửi blind_key.json.")


GUIDE = """# Hướng dẫn gán nhãn crop (bước 1 PΔ)

1. Giải nén gói, mở `label_tool.html` bằng Chrome/Edge. Gõ tên người gán ở ô trên cùng.
2. Mỗi crop có 3 hình: **ô cắt đúng như mô hình thấy** (phóng to), **vùng quanh khung** (khung đỏ), **cả ảnh** (khung đỏ).
   Câu hỏi: *ô cắt này có dùng làm MẪU cho tên lớp ghi bên trên được không?*
3. Chọn 1 trong 4 nhãn (phím tắt 1–4, ←/→ để chuyển crop):
   - `single_target` (1): một vật đích rõ ràng, phần lớn ô là vật đó. Vật bị cắt một phần nhưng vẫn nhận rõ thì vẫn tính.
   - `wrong_class` (2): vật thuộc loại khác, hoặc không có vật đích rõ ràng (nền, mảnh vụn).
   - `multi_object` (3): có nhiều vật đáng kể trong ô (nhiều vật đích dính nhau, hoặc vật đích + vật khác lớn). Không coi là sai loại.
   - `uncertain` (4): ảnh quá nhỏ/mờ, không đủ căn cứ.
4. Tiến độ tự lưu trong trình duyệt. Xong thì bấm **Tải labels.csv** và gửi file đó (không sửa tay sau khi nộp).
5. **Không mở** `blind_key.json`, `candidates.jsonl` hay kết quả bước 0 trước khi nộp nhãn.
6. Người gán thứ hai (đo đồng thuận): mở `label_tool.html?subset=1` để chỉ gán 40 crop đã định sẵn.
"""


def tool_html(items):
    data = json.dumps(items, ensure_ascii=False)
    buttons = "".join(f'<button data-l="{l}" title="{html.escape(d)}">{i}. {l}</button>' for i, (l, d) in enumerate(LABELS, 1))
    return """<!doctype html><html lang="vi"><meta charset="utf-8"><title>Gán nhãn crop PΔ</title>
<style>body{font-family:system-ui,sans-serif;margin:16px;background:#fafafa}#top{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.views{display:flex;gap:16px;align-items:flex-start;margin:12px 0}.views figure{margin:0;background:#fff;padding:8px;border:1px solid #ddd}
#crop{image-rendering:pixelated;min-width:160px;max-width:360px;max-height:360px;object-fit:contain}#zoom{max-width:420px;max-height:420px}
#full{max-width:560px;max-height:420px}h2{margin:4px 0}button{font-size:15px;padding:6px 12px;margin:2px;cursor:pointer}
button.on{background:#1565c0;color:#fff}#prog{font-weight:600}.done{color:#2e7d32}</style>
<div id="top"><label>Người gán: <input id="who" size="12"></label><span id="prog"></span>
<button id="prev">← Trước</button><button id="next">Sau →</button><button id="nextEmpty">Crop chưa gán</button>
<button id="dl">Tải labels.csv</button></div>
<h2>Tên lớp cần đếm: <span id="prompt" style="color:#c62828"></span> <small id="cid"></small></h2>
<div class="views"><figure><img id="crop"><figcaption>Ô cắt (mô hình thấy) <span id="sz"></span></figcaption></figure>
<figure><img id="zoom"><figcaption>Vùng quanh khung</figcaption></figure><figure><img id="full"><figcaption>Cả ảnh</figcaption></figure></div>
<div id="btns">""" + buttons + """</div><p><label>Ghi chú: <input id="note" size="60"></label></p>
<script>const ALL=""" + data + """;const subset=new URLSearchParams(location.search).get('subset')==='1';
const ITEMS=subset?ALL.filter(x=>x.agreement_subset):ALL;const KEY='pdelta_labels'+(subset?'_subset':'');
let st=JSON.parse(localStorage.getItem(KEY)||'{}');let i=0;const $=id=>document.getElementById(id);
$('who').value=localStorage.getItem(KEY+'_who')||'';$('who').oninput=e=>localStorage.setItem(KEY+'_who',e.target.value);
function save(){localStorage.setItem(KEY,JSON.stringify(st))}
function show(){const it=ITEMS[i];$('prompt').textContent=it.prompt;$('cid').textContent=it.crop_id+(subset?' (gán lại)':'');
$('crop').src=it.crop;$('zoom').src=it.zoom;$('full').src=it.full;$('sz').textContent=it.crop_size.join('×')+' px';
const cur=st[it.crop_id]||{};document.querySelectorAll('#btns button').forEach(b=>b.classList.toggle('on',b.dataset.l===cur.label));
$('note').value=cur.note||'';const n=ITEMS.filter(x=>st[x.crop_id]&&st[x.crop_id].label).length;
$('prog').innerHTML=`${i+1}/${ITEMS.length} · đã gán <span class="${n===ITEMS.length?'done':''}">${n}/${ITEMS.length}</span>`}
function setL(l){const id=ITEMS[i].crop_id;st[id]=Object.assign(st[id]||{},{label:l});save();if(i<ITEMS.length-1)i++;show()}
document.querySelectorAll('#btns button').forEach(b=>b.onclick=()=>setL(b.dataset.l));
$('note').oninput=e=>{const id=ITEMS[i].crop_id;st[id]=Object.assign(st[id]||{},{note:e.target.value});save()};
$('prev').onclick=()=>{if(i>0)i--;show()};$('next').onclick=()=>{if(i<ITEMS.length-1)i++;show()};
$('nextEmpty').onclick=()=>{const k=ITEMS.findIndex(x=>!(st[x.crop_id]&&st[x.crop_id].label));if(k>=0){i=k;show()}else alert('Đã gán hết')};
document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;const L=['single_target','wrong_class','multi_object','uncertain'];
if('1234'.includes(e.key))setL(L[+e.key-1]);if(e.key==='ArrowLeft')$('prev').click();if(e.key==='ArrowRight')$('next').click()});
$('dl').onclick=()=>{const miss=ITEMS.filter(x=>!(st[x.crop_id]&&st[x.crop_id].label)).length;
if(miss&&!confirm(`Còn ${miss} crop chưa gán. Vẫn tải?`))return;if(!$('who').value){alert('Gõ tên người gán trước');return}
const q=s=>'"'+String(s||'').replace(/"/g,'""')+'"';const lines=['crop_id,label,note,labeler'].concat(ITEMS.map(x=>{const v=st[x.crop_id]||{};
return [x.crop_id,v.label||'',q(v.note),q($('who').value)].join(',')}));const b=new Blob([lines.join('\\n')+'\\n'],{type:'text/csv'});
const u=document.createElement('a');u.href=URL.createObjectURL(b);u.download=subset?'labels_subset.csv':'labels.csv';u.click()};show();</script></html>
"""


if __name__ == "__main__":
    main()
