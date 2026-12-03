# PΔ — hướng dẫn chạy từng bước (Trí / Triệu / assistant đều làm theo được)

- **Đề xuất đã khóa:** [reports/HUONG_THU_P_DELTA_V2_20261203.md](../../reports/HUONG_THU_P_DELTA_V2_20261203.md)
- **Hash khóa:** [PROTOCOL_LOCK.json](PROTOCOL_LOCK.json)
- **Kế hoạch và checklist live:** [reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md](../../reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md)

Mọi script đều kiểm hash bản khai báo và đầu vào trước khi làm gì. Lệch là dừng. **Không sửa file khai báo hay `PROTOCOL_LOCK.json`**: muốn đổi thiết kế thì viết bản v3.

Lệnh dưới đây chạy từ thư mục gốc CS331. `<MUCCA>` là thư mục `data_external/mucca_zenodo_19231375/MUCCA_1.0`. Trên máy Trí đó là `D:/MINHTRIHOCCODE/HOCKI5/CS331/data_external/...`.

## Các file

| File | Bước | Máy | Làm gì |
|---|---|---|---|
| `common.py` | — | — | Hằng số, ngân hàng 45 tên (+ `prompt_fix`), bộ chọn P / PΔ / P-gate, luật dừng |
| `export_blind_crops.py` | 1 | máy cá nhân | Xuất 198 crop + `label_tool.html`; khóa `blind_key.json` để riêng |
| `summarize_human_eval.py` | 1 | máy cá nhân | Tổng hợp nhãn sau khi nộp: độ phủ nguồn, chất lượng mẫu, κ |
| `step0_clip_scores.py` | 0 | **Kaggle T4** | CLIP 198 crop × 45 tên, kiểm K1/K2 |
| `simulate_selector.py` | 0 | Kaggle hoặc máy cá nhân | Mô phỏng bộ chọn → `STOP` / `RUN_STAGE2` |
| `run_p_delta.py` | 3 | **Kaggle 2×T4** | CountGD++ hai lượt cho B0, B2, P, PΔ, P-gate (mỗi GPU một nửa ảnh) |
| `evaluate_p_delta.py` | 3 | Kaggle hoặc máy cá nhân | Gộp shard, áp F đã khóa, metric, bootstrap, tự kiểm Mức A/B |
| `kaggle_p_delta_dev.ipynb` | 0, 3 | Kaggle | Notebook chạy nền; `MODE = "step0"` hoặc `"stage2"` |
| `../xy_clip_assign/contested_only_dev.py` | 4 | máy cá nhân | Phân xử khung tranh chấp (**đã chạy 03/12**) |

## Bước 1 — gán nhãn mù (đang chờ người gán)

**Gói đã xuất (03/12):**

- `HANDOFF/p_delta_label_package_20261203_1651.zip`, nằm trong checkout có thư mục `HANDOFF` này. Gói không đưa vào git vì có ảnh.
- Khóa: `results/countgdpp/p_delta_human_eval_dev_20261203_1651/blind_key.json`.

1. Trí gửi file zip cho **Triệu**. Triệu giải nén, mở `label_tool.html` bằng Chrome/Edge và gán cả 198 crop theo `HUONG_DAN_GAN_NHAN.md` (khoảng 2–3 giờ). Xong thì bấm **Tải labels.csv**.
2. **Trí** mở `label_tool.html?subset=1` và gán 40 crop đo đồng thuận, rồi tải `labels_subset.csv`.
   - Nếu trình duyệt chặn tham số `?subset=1` khi mở bằng `file://`, chạy `python -m http.server 8000` trong thư mục gói rồi mở `http://localhost:8000/label_tool.html?subset=1`.
3. **Không ai mở** `blind_key.json`, `candidates.jsonl` hay kết quả bước 0 trước khi nộp nhãn.
4. Đưa hai file csv vào thư mục khóa, rồi tổng hợp (chạy **một lần**):

```
python experiments/p_delta/summarize_human_eval.py --key-dir results/countgdpp/p_delta_human_eval_dev_20261203_1651 \
    --labels results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv \
    --labels-subset results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels_subset.csv \
    --selection results/countgdpp/p_delta_step0_dev_<stamp>/selection.jsonl
```

Nếu chưa có bước 0 thì bỏ `--selection`. Nhưng `summary.json` chỉ ghi được một lần, nên tốt nhất **chờ bước 0 xong rồi mới tổng hợp**, để có luôn chất lượng mẫu của PΔ/P-gate (cần cho tiêu chí A3).

*(Stamp `1651` là giờ UTC lúc xuất, tức 23:51 giờ Việt Nam ngày 03/12.)*

## Bước 0 — Kaggle, `MODE = "step0"`

Điều kiện trước:

- Nhánh chứa `experiments/p_delta/` đã **push** lên GitHub.
- Ô 1 của notebook đặt `REPO_REF` = tên nhánh (hoặc `main` sau khi merge).

1. Tạo notebook Kaggle mới → **File → Import notebook** → chọn `experiments/p_delta/kaggle_p_delta_dev.ipynb`.
2. Session options: **GPU T4 x2**, **Internet On**. Ô 1 giữ `MODE = "step0"`.
3. **Save Version → Save & Run All (Commit)**. Mất khoảng 10–15 phút, chủ yếu là cài môi trường.
4. Tab Output → tải `for_repo_<stamp>.zip`. Giải nén thư mục `p_delta_step0_dev_<stamp>/` vào `results/countgdpp/`, commit.
5. Đọc `summary.json` → `decision`:
   - `STOP`: **dừng PΔ ở đây**. Ghi kết luận theo bảng ở v2 §5.4 (dòng "Bước 0 dừng…").
   - `RUN_STAGE2`: Trí ghi đồng ý vào checklist rồi mới sang bước 3.

## Bước 3 — Kaggle, `MODE = "stage2"` (chỉ khi `RUN_STAGE2` và Trí đồng ý)

1. Commit + push thư mục bước 0 trước, vì notebook đọc nó từ repo.
2. Ô 1: `MODE = "stage2"`, `STEP0_DIR = "results/countgdpp/p_delta_step0_dev_<stamp>"`.
3. Save & Run All. Notebook tự:
   - chia 20 ảnh thành 2 nửa và chạy song song trên GPU 0 và GPU 1;
   - kiểm tái lập (lượt 1, ứng viên, B2, P, mẫu PΔ/P-gate);
   - chấm F đã khóa.
4. Tải `for_repo_<stamp>.zip` → đưa `p_delta_dev_kaggle_2xt4_<stamp>_g0/`, `_g1/`, `_eval/` vào `results/countgdpp/`.
5. Nếu bước 1 đã có `summary.json` với PΔ, chấm lại tiêu chí A3 vào một thư mục mới:

```
python experiments/p_delta/evaluate_p_delta.py --runs results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_g0 \
    results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_g1 --out results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>_eval_A3 \
    --human-eval results/countgdpp/p_delta_human_eval_dev_20261203_1651/summary.json
```

## Ghi chú kỹ thuật đã chốt khi tự kiểm (03/12, trước mọi kết quả PΔ)

- **B2+F trong Mức B** dùng cấu hình B2+F đã khóa riêng trong freeze (dev 3.73, đúng số v2 §5.4 trích và số báo trên test). Cách này chặt hơn áp F chính lên B2 (dev 3.87). `B2+Fmain` chỉ báo kèm.
- **Tự kiểm bằng dữ liệu giả (không phải kết quả):**
  - `evaluate_p_delta.py` dựng lại từ output dev cũ cho đúng P+F 3.53, B2+F 3.73, C6 4.02, B0 6.28, B2 9.15;
  - bộ chọn tái lập đúng lựa chọn P đã lưu ở 60/60 query;
  - `simulate_selector.py` và `summarize_human_eval.py` chạy hết trên số ngẫu nhiên (đã xóa);
  - `label_tool.html` thử trên trình duyệt: hiện đủ 198 crop và 40 crop subset, lưu tiến độ được.
- **Chưa chạy thử được trên máy cá nhân:** `run_p_delta.py` và `step0_clip_scores.py`, vì cần GPU/checkpoint. Cả hai tự dừng nếu kiểm tái lập lệch, nên lần chạy Kaggle đầu tiên cũng là lần kiểm.
