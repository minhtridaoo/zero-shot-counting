# Kế hoạch triển khai hướng O → N theo bản 3 — 06/12/2026

*Assistant (Claude) soạn. **Trí chốt dùng bản 3 của Triệu làm hướng chính** (chat 06/12: "chốt hướng đề xuất đã sửa của Triệu rồi plan cho tôi hướng triển khai"). Đề xuất: [HUONG_THU_N_NEGATIVE_V3_20261205.md](HUONG_THU_N_NEGATIVE_V3_20261205.md) (chép nguyên byte, sha256 `6bb3e7c5…`). Roadmap và bảng tiến độ live: [roadmap/ROADMAP_HUONG_N_20261204.md](../roadmap/ROADMAP_HUONG_N_20261204.md).*

*Cập nhật 06/12 (tối): **đã triển khai B (code) và khóa A4**: `experiments/n_negative/` (commit `c0a55b7`), tự kiểm dữ liệu giả PASS. Runbook: [experiments/n_negative/README.md](../experiments/n_negative/README.md). Việc tiếp: Trí chạy Kaggle `MODE="n"`.*

*File này chỉ nói **làm thế nào**. Mọi quy tắc khoa học (biến thể, contrast, ngưỡng, bootstrap) theo bản 3; chỗ nào hai file khác nhau thì bản 3 thắng. Chưa khóa, chưa viết code, chưa chạy gì.*

## 1. Bản 3 thay đổi gì cho việc triển khai

| Điểm | Hệ quả khi làm |
|---|---|
| Bỏ cổng G1; N không phụ thuộc O1 | **Họ N chạy được ngay khi có code + khóa, không cần chờ nhãn.** Nhãn chỉ cần cho O1. Đường găng chuyển từ "gán nhãn" sang "viết code + kiểm parity" |
| Contrast chính cố định N± − N0-img | Code chạy đủ 4 biến thể N trong **một job** cùng B0, B2, P |
| Q_change, Q_ok/40, Q_ok/37 | Cần một script dựng `oracle_manifest_v3.json` từ nhãn đã khóa, trước khi chạy O1 |
| N0-rand bằng SHA-256 | Danh sách tên âm dựng trên CPU, khóa vào file **trước** khi chạy |
| Evaluator ba trạng thái | `evaluate_n.py` trả `PASS` / `FAIL` / `INSUFFICIENT` cho từng tiêu chí |

## 2. Các giai đoạn

```
A. Chốt + khóa (S0) ──► B. Code + tự kiểm (S2) ──► D. Chạy N trên Kaggle (S5) ──┐
                                                                                ├─► F. Báo cáo (S6)
C. Gán nhãn (S1, song song) ──► E1. O0 + manifest O (S3) ──► E2. O1 Kaggle (S4) ┘
```

### A. Chốt và khóa (S0) — Trí, Triệu, assistant

| Việc | Ai | Ghi chú |
|---|---|---|
| A1. Tick checklist §11 bản 3 | Trí, Triệu | Assistant không tick hộ. Đề xuất mặc định cho các ô còn mở ở mục 3 dưới đây |
| A2. Triệu ghi mức tiếp xúc trước khi gán nhãn | Triệu | `blind_key.json` đã nằm trên Git từ 03/12 (commit `c45e862`). Triệu ghi rõ đã mở hay chưa: `blind_key.json`, `candidates.jsonl`, `selection.jsonl`, output PΔ. Nếu đã mở thì gọi là "gán nhãn có tiếp xúc một phần" |
| A3. Dựng `negative_names_v3.json` | assistant (CPU, chỉ đọc `dev/inputs.jsonl` + vocabulary) | Không phải thí nghiệm: không nạp mô hình, không đọc GT |
| A4. Tạo `protocol_v3.json` + `PROTOCOL_LOCK.json` | assistant | Hash: bản 3, `negative_names_v3.json`, dev inputs/manifest, checkpoint (theo audit 14/10), freeze v2, code `experiments/n_negative/*.py` (sau khi viết xong B), danh sách gói pip |
| A5. Ghi người/ngày duyệt thật vào lock | Trí | Theo checklist §11 |

### B. Viết code và tự kiểm (S2) — assistant viết, Triệu rà

Thư mục mới `experiments/n_negative/`. Không sửa `experiments/p_delta/` hay `.py` đã khóa; chỉ **import** hàm thuần (đã kiểm `common.py` và `apply_freeze_v2.py` không tự chạy gì khi import).

| File | Việc | Dùng lại |
|---|---|---|
| `common_n.py` | Hằng số bản 3 (0.23, tối đa 3 mẫu, seed 42 / 20261204); tìm span token của từng tên; dựng entry âm (kể cả **entry rỗng đúng vị trí**); hàm so parity | `experiments/p_delta/common.py` (`vocabulary`, `read_manifest`, `sha`) |
| `make_negative_names.py` | Dựng N0-img (tên query còn lại của ảnh, áp `prompt_fix`, sắp chữ cái) và N0-rand (SHA-256 của `20261204\|image_id\|query_id\|target\|c`, lấy 2 tên đầu, sắp chữ cái) → `negative_names_v3.json` | — |
| `run_n_negative.py` | Một job cho mỗi shard ảnh. Mỗi query: (1) B0 + kiểm parity với B0 cũ; (2) B2, P tái lập + CLIP khung cuối (cho C6, P+F); (3) N0-img, N0-rand một lượt; (4) chọn mẫu dương/âm từ raw N0-img theo §6.3; (5) N+ và N± lượt 2, khôi phục RNG sau lượt 1. Ghi raw logits, `input_ids` trước/sau chèn exemplar, span token, mẫu có thứ tự, lý do loại, thời gian, VRAM | Đường gọi mô hình giống `run_p_delta.py` (exec định nghĩa gốc của `process_folder.py`, ghi đè `get_boxes_from_prediction` để bắt raw) |
| `make_oracle_manifest.py` | Sau khi nhãn khóa: nối `labels.csv` + `blind_key.json` + `candidates.jsonl` → Q_ok, Q_change, Q_same, mẫu O-top1/O-true → `oracle_manifest_v3.json` + bảng coverage 40/37 | — |
| `run_oracle_o1.py` | O-top1, O-true, B0 trên Q_ok; k = 1, không negative; cache khi hai mẫu trùng | Như `run_n_negative.py` |
| `evaluate_n.py` | MAE, RMSE, MAE có mặt, FPR vắng mặt, MeanAbsentCount, thừa/thiếu, theo cặp dễ nhầm/khác hẳn; bootstrap 10.000 lần theo ảnh, seed 20261204; C6 và P+F dùng F đã khóa; bảng quyết định §7.4 với trạng thái `PASS`/`FAIL`/`INSUFFICIENT` | `apply_freeze_v2.py` (`counts_for`, `metrics`, `bootstrap`), cách áp F của `evaluate_p_delta.py` |
| `kaggle_n_negative_dev.ipynb` | `MODE = "n"` hoặc `"o1"`; `REPO_REF` = **mã commit cụ thể** (không dùng tên nhánh); 2×T4 chia 10 ảnh mỗi GPU, mọi nhánh của một query nằm cùng shard; xuất `for_repo_<stamp>.zip` | Ô cài môi trường, tải MUCCA/checkpoint, đóng gói của `kaggle_p_delta_dev.ipynb` |
| `README.md` | Runbook từng bước cho Trí/Triệu | — |

**Tự kiểm trên dữ liệu giả** (chạy CPU, **cần Trí cho phép** theo AGENTS.md quy tắc 4):

- `make_negative_names.py` tất định: chạy hai lần ra cùng sha256.
- Bộ chọn mẫu §6.3 trên logits giả: hòa lớp bị loại; một proposal không vừa dương vừa âm; tối đa 3; không nhân bản.
- Dựng entry âm: lớp âm không có mẫu vẫn giữ entry rỗng đúng vị trí.
- `evaluate_n.py`: dựng lại đúng các số đã khóa trên prediction cũ (B0 6.28, B2 9.15, P 8.85, C6 4.02, P+F 3.53); kiểm ba trạng thái quyết định bằng số giả.

**Kiểm trên GPU, tự động trong job, dừng nếu lệch** (§8 bản 3):

1. Không truyền negative → khớp B0 cũ (box atol 0.001 px, score atol 1e-5, cùng số box).
2. B2, P khớp prediction dev cũ; CLIP khung cuối khớp bundle gốc.
3. N± khi không có mẫu âm → trùng N+; N+ và N± cùng mẫu dương có thứ tự và cùng k.
4. Đổi vai đích/âm → `input_ids` đổi thật; số nhóm âm = số tên âm.
5. Runner N không có tham số nào trỏ tới nhãn, GT hay `presence_status`.

### C. Gán nhãn (S1) — song song với A, B

1. Trí gửi `HANDOFF/p_delta_label_package_20261203_1651.zip` cho Triệu. Gói không có trên Git; trên máy Trí, gói chỉ nằm ở `.claude/worktrees/kind-chaplygin-249b83/HANDOFF/`.
2. Triệu gán 198 crop, Trí gán 40 (`label_tool.html?subset=1`). Làm theo [experiments/p_delta/README.md](../experiments/p_delta/README.md), mục Bước 1.
3. Đưa `labels.csv`, `labels_subset.csv` vào `results/countgdpp/p_delta_human_eval_dev_20261203_1651/`, commit. **Từ lúc này nhãn đã khóa**, không sửa.

Người gán không xem output N trước khi nộp nhãn (bản 3 §9).

### D. Chạy họ N trên Kaggle (S5) — Trí bấm chạy

Điều kiện: A xong (đã khóa), B xong và tự kiểm đạt, Trí duyệt chạy.

1. Import `kaggle_n_negative_dev.ipynb`, chọn GPU T4 x2, Internet On, `MODE = "n"`, `REPO_REF = <commit đã khóa>`.
2. Save & Run All. Ngân sách tối đa 60 phút GPU cho phần suy luận (bản 3 §6.4); vượt hoặc OOM thì dừng, không tự giảm cấu hình.
3. Tải `for_repo_<stamp>.zip` → giải nén vào `results/countgdpp/` → commit → assistant kiểm hash và đọc `result.json`.

### E. Nhánh O (S3 → S4)

- **E1 (CPU, sau C):** chạy `summarize_human_eval.py` **một lần** với `--selection results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl`. Sau đó chạy `make_oracle_manifest.py` → khóa `oracle_manifest_v3.json` (thêm hash vào lock) **trước** O1.
- **E2 (Kaggle, Trí duyệt):** notebook `MODE = "o1"`. Kết quả đọc theo bảng §5.2 bản 3. Không dùng kết quả O1 để đổi bất kỳ thứ gì của N.

D và E độc lập: chạy N trước hay O1 trước đều được.

### F. Báo cáo (S6)

- `reports/N_NEGATIVE_DEV_KET_QUA_<ngày>.md` theo bảng kết luận §10 bản 3, giữ cả kết quả âm.
- Slide dự phòng / "Hướng phát triển": một slide PΔ (dùng số 14/24 thay cho 50/60), một slide O → N.
- Cập nhật roadmap, WORKLOG, BAT_DAU, commit.

## 3. Đề xuất mặc định cho các ô còn mở trong checklist §11

Trí/Triệu chọn; assistant không tick.

| Ô | Đề xuất | Lý do |
|---|---|---|
| Bảng đồng nghĩa/bao hàm | **Rỗng: chỉ loại chính tên đích.** Ghi chú, không loại: `keys` / `key holders`, `glasses` (nhiều nghĩa) | Đã rà 45 tên theo 13 siêu lớp trong `selection_meta.json`, không thấy cặp đồng nghĩa thật. "Dễ nhầm" không phải đồng nghĩa (bản 3 §6.2) |
| Ngân sách GPU | 60 phút suy luận cho N, 60 phút cho O1 | Theo bản 3 §6.4. PΔ dùng khoảng 0.8 s/lượt, chỉ để tham khảo |
| Người viết code | Assistant viết, Triệu rà diff trước khi khóa | Triệu ước lượng 6–10 giờ nếu tự làm |
| Thứ tự chạy | N trước, O1 sau khi có nhãn | N không cần nhãn, nên không phải chờ |

## 4. Lịch dự kiến (ước lượng, chưa cam kết)

| Mốc | Việc | Ai |
|---|---|---|
| Ngày 1 | A1–A2 (tick checklist, ghi tiếp xúc); gửi zip cho Triệu | Trí, Triệu |
| Ngày 1–2 | B: viết code + README; A3–A4 khóa | assistant |
| Ngày 2 | Triệu rà code; Trí cho phép tự kiểm dữ liệu giả | Triệu, Trí |
| Ngày 2–3 | D: chạy N trên Kaggle | Trí |
| Ngày 1–3 | C: gán nhãn (2–3 giờ Triệu, 30 phút Trí) | Triệu, Trí |
| Sau C | E1 → E2 (O1 trên Kaggle) | assistant, Trí |
| Cuối | F: báo cáo + slide | assistant, Triệu rà |

## 5. Điều kiện dừng (nhắc lại từ bản 3)

- Sai hash, sai parity, sai ánh xạ nhóm âm, OOM, vượt ngân sách → dừng **trước** khi đọc metric hiệu quả.
- Sửa lỗi triển khai thì lưu phiên bản mới + lịch sử lỗi; không chọn lần chạy theo MAE đẹp.
- Không loại query lỗi để có bảng đạt; thiếu thì trạng thái là `INSUFFICIENT`.
- Không chạy test, không dùng `p4_unseen_v1`, không fit lại F, không tạo N+F.
