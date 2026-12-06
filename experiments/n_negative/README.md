# O → N bản 3 — hướng dẫn chạy từng bước (Trí / Triệu / assistant)

- **Đề xuất (Trí chốt 06/12):** [reports/HUONG_THU_N_NEGATIVE_V3_20261205.md](../../reports/HUONG_THU_N_NEGATIVE_V3_20261205.md)
- **Kế hoạch triển khai:** [reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md](../../reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md)
- **Roadmap + tiến độ live:** [roadmap/ROADMAP_HUONG_N_20261204.md](../../roadmap/ROADMAP_HUONG_N_20261204.md)
- **Khóa:** [PROTOCOL_LOCK.json](PROTOCOL_LOCK.json). Mọi script kiểm hash trước khi làm gì; lệch là dừng. **Không sửa file đã khóa.** Muốn đổi thì xóa khóa, sửa, khóa lại **trước** khi chạy Kaggle, và ghi WORKLOG.

**Quy ước máy:** bước nào nạp mô hình (CountGD++, CLIP) thì chạy **Kaggle GPU T4 x2**. Máy cá nhân chỉ đọc JSON, dựng danh sách, chấm điểm (vài giây).

## Các file

| File | Máy | Làm gì |
|---|---|---|
| `common_n.py` | — | Hằng số bản 3, kiểm khóa, quy tắc tên âm N0-img / N0-rand, chia nhóm token, bộ chọn mẫu dương/âm §6.3, entry âm rỗng |
| `protocol_v3.json` | — | Bản máy đọc của bản 3: hằng số, biến thể, contrast, tiêu chí, ghi nhận quyết định |
| `make_negative_names.py` → `negative_names_v3.json` | máy cá nhân | Danh sách tên âm cố định cho 60 query (**đã dựng 06/12**) |
| `make_lock.py` → `PROTOCOL_LOCK.json` | máy cá nhân | Băm mọi file cần khóa (**đã khóa 06/12**) |
| `model_io.py` | Kaggle | Nạp CountGD++ đã audit; `predict` có negative text / negative exemplar qua API gốc |
| `run_n_negative.py` | **Kaggle 2×T4** | Họ N + B0/B2/P cùng job, kiểm parity, ghi raw + mẫu |
| `evaluate_n.py` | Kaggle / máy cá nhân | Gộp shard, C6 / P+F với F đã khóa, metric, bootstrap 10.000 lần, PASS / FAIL / INSUFFICIENT |
| `make_oracle_manifest.py` → `oracle_manifest_v3.json` + `ORACLE_LOCK.json` | máy cá nhân | Sau khi nhãn nộp: Q_ok / Q_change / Q_same, coverage 40/37, khóa manifest O |
| `run_oracle_o1.py` | **Kaggle T4** | O-top1, O-true, B0 trên Q_ok |
| `evaluate_o1.py` | Kaggle / máy cá nhân | Δ_select trên Q_change, hai so sánh trên Q_ok, bootstrap theo ảnh |
| `selftest_fake.py` | máy cá nhân / Kaggle | Tự kiểm dữ liệu giả, không nạp mô hình (**đã chạy 06/12: PASS**) |
| `kaggle_n_negative_dev.ipynb` | Kaggle | Notebook: `MODE = "n"` hoặc `"o1"` |

## Bước 1 — Chạy họ N trên Kaggle (Trí) — làm được ngay, không cần nhãn

1. Kaggle → **Create → New Notebook** → **File → Import Notebook** → chọn file `experiments/n_negative/kaggle_n_negative_dev.ipynb` (tải từ GitHub hoặc lấy trong máy).
2. Cột phải → **Session options**: Accelerator = **GPU T4 x2**, Internet = **On**.
3. Ô 1: giữ `MODE = "n"`; `REPO_REF` đã điền sẵn mã commit đã khóa (xem mục "Mã commit để chạy" cuối file). Không đổi gì khác.
4. **Save Version → Save & Run All (Commit)**. Khoảng 20–40 phút, phần lớn là cài môi trường và build CUDA ops (chưa đo).
5. Xong → mở version → tab **Output** → tải `for_repo_<stamp>.zip`.
6. Giải nén vào `results/countgdpp/` (được 3 thư mục `n_negative_dev_kaggle_2xt4_<stamp>_g0`, `_g1`, `_eval`), commit, push. Hoặc gửi zip cho assistant.
7. Gửi assistant phần in ra của Ô 2, Ô 5, Ô 6.

**Notebook tự dừng nếu:** checkout sai commit; hash khóa lệch; tự kiểm dữ liệu giả không đạt; Kiểm A (CLIP) lệch; B0/B2/P khác bản đã lưu; ứng viên/cosine khác `candidates.jsonl`; sai số nhóm token hoặc số token exemplar; hợp đồng entry rỗng sai; vượt 60 phút suy luận. Khi đó **không chạy lại để thử may**: gửi zip (có log) cho assistant.

## Bước 2 — Gán nhãn (Triệu 198 crop, Trí 40 crop) — song song với bước 1

1. Trí gửi `p_delta_label_package_20261203_1651.zip` cho Triệu. Zip **không có trên Git**; trên máy Trí, file nằm ở `.claude/worktrees/kind-chaplygin-249b83/HANDOFF/`.
2. Trước khi gán, **Triệu ghi mức tiếp xúc**: đã mở hay chưa mở `results/countgdpp/p_delta_human_eval_dev_20261203_1651/blind_key.json`, `candidates.jsonl`, `selection.jsonl`, output PΔ. File `blind_key.json` đã nằm trên Git từ 03/12.
3. Gán theo `HUONG_DAN_GAN_NHAN.md` trong gói (mở `label_tool.html` bằng Chrome/Edge). Triệu gán 198, Trí gán 40 (`label_tool.html?subset=1`). Người gán **không xem output N** trước khi nộp.
4. Đưa `labels.csv` và `labels_subset.csv` vào `results/countgdpp/p_delta_human_eval_dev_20261203_1651/`, commit, push. Từ lúc này nhãn đã khóa.

## Bước 3 — Tổng hợp nhãn và khóa manifest O (assistant, máy cá nhân, vài giây)

```
python experiments/p_delta/summarize_human_eval.py --key-dir results/countgdpp/p_delta_human_eval_dev_20261203_1651 \
    --labels results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv \
    --labels-subset results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels_subset.csv \
    --selection results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl
python experiments/n_negative/make_oracle_manifest.py --labels results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv \
    --labeler-exposure "<câu Triệu ghi ở bước 2.2>"
```

Lệnh thứ nhất chỉ chạy **một lần**. Lệnh thứ hai tạo `oracle_manifest_v3.json` và `ORACLE_LOCK.json`. Commit hai file này rồi push. Ghi lại **mã commit mới** để chạy O1.

## Bước 4 — Chạy O1 trên Kaggle (Trí)

Như bước 1, nhưng Ô 1 đặt `MODE = "o1"` và `REPO_REF` = **mã commit có `ORACLE_LOCK.json`** (từ bước 3). 1 GPU là đủ. Tải zip, giải nén vào `results/countgdpp/`, commit.

## Bước 5 — Báo cáo (assistant viết, Triệu rà)

Đọc `..._eval/result.json` của N và O1 theo bảng kết luận §10 bản 3. Viết `reports/N_NEGATIVE_DEV_KET_QUA_<ngày>.md`, giữ cả kết quả âm. Thêm slide dự phòng. Cập nhật roadmap, WORKLOG, BAT_DAU.

## Chi tiết kỹ thuật đáng nhớ

- **Entry âm rỗng:** exemplar âm thứ i được gắn vào tên âm thứ i (nhãn nhóm `ind + 1`, `groundingdino_app.py:498-521`). Lớp âm không có mẫu vẫn có một entry rỗng đúng vị trí. Mỗi shard có một lần kiểm: N± với toàn entry rỗng phải trùng N+.
- **Hai định nghĩa điểm:** bộ chọn mẫu chỉ lấy max trên token chữ thật của từng tên. Bộ lọc cuối gốc thì lấy max trên cả token đặc biệt và token exemplar. Không sửa bộ lọc gốc.
- **Nguồn mẫu của N:** raw proposals của forward N0-img, không giới hạn top-5 của P. So sánh N± − N+ tách được phần thêm exemplar âm.
- **Tên âm:** N0-img = hai query còn lại của ảnh. Dev có cấu trúc 2 có mặt + 1 vắng mặt mỗi ảnh, nên đây là giới hạn điều kiện đầu vào. N0-rand trùng ít nhất một tên với N0-img ở 10/60 query; theo bản 3, không rút lại.

## Mã commit để chạy

| Chế độ | `REPO_REF` | Ghi chú |
|---|---|---|
| `MODE = "n"` | `c0a55b796ea7cae1dccac7fe3adf8910f970dc85` | Commit chứa code + `PROTOCOL_LOCK.json` (khóa 06/12/2026 18:01). Notebook đã điền sẵn giá trị này |
| `MODE = "o1"` | *(mã commit mới sau bước 3, có `ORACLE_LOCK.json`)* | Chưa có: chờ nhãn |

Commit `c0a55b7` nằm trên nhánh `claude/delta-p-research-direction-1a9100`. Khi merge PR, dùng **Create a merge commit** (không squash) và không xóa nhánh, để Kaggle luôn lấy được đúng commit này.
