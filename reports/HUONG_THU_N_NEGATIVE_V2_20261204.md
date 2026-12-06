# Hướng thử tiếp sau PΔ — bản 2: kiểm mẫu đúng (O) rồi mới thử negative prompting gốc (N)

> **Đã thay bằng bản 3 (06/12):** [HUONG_THU_N_NEGATIVE_V3_20261205.md](HUONG_THU_N_NEGATIVE_V3_20261205.md). Trí chốt dùng bản 3. File này giữ để tra lịch sử; cổng G1 ở đây đã bỏ.

- **Ngày:** 04/12/2026. **Trạng thái:** đề xuất bản 2, **chưa khóa, chưa chạy gì**. Trí duyệt checklist ở §9, sau đó mới khóa sha256 (giống PΔ).
- **Nguồn:** bản gốc của Triệu (Codex soạn), chép nguyên ở [TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md](TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md). Bản này do assistant (Claude) sửa theo góp ý ngày 04/12, đã đối chiếu kết quả PΔ trên main và mã CountGD++.
- **Roadmap (sơ đồ + lịch):** [roadmap/ROADMAP_HUONG_N_20261204.md](../roadmap/ROADMAP_HUONG_N_20261204.md).
- Không đổi kết quả chính P+F đã khóa, freeze v2, test hay slide kết quả chính. Mọi phần dưới đây là **thăm dò trên dev**. Dev đã dùng nhiều lần (chọn F, thí nghiệm A, bước 4, PΔ).

## 1. Giữ gì từ bản của Triệu

Giữ: cách đọc paper CountGD++ và VA-Count; thiết kế ba biến thể N0 / N+ / N± (cùng mẫu dương, cùng k, cùng gate); quy tắc chọn mẫu dương/âm ở §5.3; các ngưỡng thực dụng −0.30 / +0.25; câu "N0 tốt mà N± kém thì là lợi ích của negative text, không phải P mới"; hoãn hướng P-S (bộ kiểm một vật VA-Count).

Đã kiểm trong mã (04/12), khớp với bản gốc:

- Runner P truyền hai danh sách negative rỗng: `experiments/countgdpp/run_b2_verified_pseudo.py:146`.
- API gốc nhận `negative_texts`, `negative_prompts`: `CountGDPlusPlus/process_folder.py:241`.
- Bộ lọc cuối: điểm dương > 0.23 **và** điểm dương > điểm âm: `process_folder.py:212-237`.

## 2. Bốn điểm sửa

### Sửa 1 — Artifact PΔ đã có; bỏ A0, viết lại §3

Bản gốc dựa trên checkout `880e5fa` (25/11) nên ghi "chưa có artifact". Main đã có đủ ([P_DELTA_DEV_KET_QUA_20261204.md](P_DELTA_DEV_KET_QUA_20261204.md), prediction theo query, CI ghép cặp 5000 lần):

| Câu hỏi của bản gốc | Đáp án từ artifact |
|---|---|
| PΔ − P-gate có CI không? | **+0.02 [−0.08; +0.12]**; 50/60 query số đếm bằng nhau |
| "16 query" là gì? | Query PΔ quay về B0 trong khi P vẫn chạy lượt 2. Tổng \|lỗi\| 292 → 198, tức −94 trên tổng −99 |
| P-gate khớp gì? | Khớp **cả gate lẫn k** (k mẫu đầu trong danh sách P nhận) |
| Chọn mẫu khác thì sao? | 19 query PΔ ≠ P-gate cùng k: số đếm chỉ lệch 0–3 vật |
| Lượt 2 có hại không? | 24 query cả hai đều chạy lượt 2: B0 = **141**, P = 201, PΔ = 196 |

→ A0 xong. Câu hỏi còn mở đúng như báo cáo PΔ ghi: **(a) lượt 2 không nhạy với chất lượng mẫu** hay **(b) top-5 hiếm có mẫu tốt**.

### Sửa 2 — A2 chính là bước 1 đang làm

Gói `HANDOFF/p_delta_label_package_20261203_1651.zip` đã là kiểm mù toàn bộ top-5 trên dev: **198 crop, 41 query có ứng viên (37 có mặt, 4 vắng mặt)**, 4 nhãn `single_target` / `wrong_class` / `multi_object` / `uncertain`. Không mở đợt "tối đa 300 crop" với bộ nhãn mới. Nhãn `multi_object` đã có, đủ cho câu hỏi "đúng một vật" ở mức thăm dò.

### Sửa 3 — Kiểm mẫu đúng (O1) phải đứng trước N±

Số PΔ ở bảng trên nghiêng về (a): đổi mẫu gần như không đổi số đếm. N+ và N± vẫn đưa exemplar vào lượt 2. Nếu (a) đúng thì N± rất khó đạt "N± − N0 ≤ −0.30". Vì vậy:

- Phép can thiệp mẫu đúng của Triệu (A3, nay gọi **O1** để khỏi trùng tên tiêu chí A3 của PΔ) chạy **trước**, làm **cổng G1** quyết định có chạy N+/N± hay không.
- N0 (chỉ thêm tên âm, một lượt) chạy được dù G1 ra sao, vì nó không dùng exemplar.

### Sửa 4 — Rò thông tin từ cấu trúc dev (bản gốc chưa nêu)

Kiểm `experiments/countgdpp/dev_test_v2/absent_candidates.csv`: **mỗi ảnh dev có đúng 3 query = cặp X/Y có mặt + 1 lớp vắng mặt** (14 cặp dễ nhầm, 6 cặp khác hẳn; lớp vắng mặt cùng siêu lớp với Y ở 15/20 ảnh). Nếu tên âm = "các query còn lại của cùng ảnh":

- Query vắng mặt: **cả hai tên âm luôn là lớp có thật trong ảnh**. FPR vắng mặt sẽ đẹp lên một phần chỉ nhờ cách nhóm dựng dữ liệu.
- Query X có mặt: tên âm luôn chứa Y, đúng lớp dễ nhầm nhất.

Bài toán thật không có cấu trúc này. Sửa: thêm nhánh đối chứng **N0-rand** (§4.2) có cùng số tên âm nhưng lấy ngẫu nhiên, và luôn báo riêng phần có mặt / vắng mặt.

## 3. Giai đoạn O — mẫu đúng có giúp lượt 2 không?

### O0 — Tổng hợp nhãn bước 1 (CPU, đã có script)

Chạy `experiments/p_delta/summarize_human_eval.py` **một lần**, có `--selection results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl`. Đọc thêm:

- **Q_ok** = tập query có mặt có ≥ 1 crop `single_target` trong top-5. Kích thước |Q_ok| / 37 là độ phủ nguồn.
- Phân bố nhãn của mẫu P / PΔ / P-gate chọn.

Nếu |Q_ok| < 8 thì O1 quá ít query để đọc. Khi đó ghi kết luận "(b) nguồn ứng viên thiếu", bỏ O1, chuyển O2 nếu Trí đồng ý.

### O1 — Thay mẫu top-1 bằng mẫu đúng (Kaggle T4)

Chỉ trên Q_ok. Mỗi query chạy 3 cấu hình, cùng ảnh, cùng seed, cùng trạng thái RNG sau lượt 1 (như `run_p_delta.py`):

| Cấu hình | Lượt 2 dùng |
|---|---|
| **O-true** | Đúng **1** crop `single_target` có rank CountGD nhỏ nhất trong top-5 |
| **O-top1** | Đúng **1** crop top-1 gốc (không xét nhãn) |
| B0 | Không chạy lượt 2 |

Nếu crop top-1 đã là `single_target` thì O-true = O-top1 (dùng cache, ghi cờ). Báo cả số query có hai cấu hình trùng nhau.

**Cổng G1 (khai báo trước):** O-true − O-top1 ≤ −0.30 MAE trên Q_ok **và** O-true không kém B0 trên Q_ok (Δ ≤ 0). Báo kèm CI ghép cặp theo ảnh.

- **G1 đạt** → lượt 2 có nhạy với chất lượng mẫu → chạy đủ N0 / N+ / N±.
- **G1 không đạt** → nghiêng về (a) → **không chạy N+ / N±**; chỉ chạy N0 và N0-rand.

O1 dùng nhãn người nên phải ghi rõ là **can thiệp chẩn đoán có thông tin đúng**, không phải zero-shot và không phải cận trên.

### O2 — bbox người vẽ (tùy chọn, chỉ khi O0 cho |Q_ok| < 8)

Theo A4 của bản gốc: một bbox đúng/đơn vật do người vẽ cho mỗi query có mặt, chốt trước khi xem output. So với B0. Cần Trí duyệt riêng.

## 4. Giai đoạn N — negative prompting gốc của CountGD++

### 4.1. Biến thể

| Biến thể | Tên âm | Exemplar | Chạy khi |
|---|---|---|---|
| **N0-img** | 2 query còn lại của cùng ảnh | Không (một lượt) | Luôn |
| **N0-rand** | 2 tên ngẫu nhiên trong 44 tên MUCCA còn lại (`vocabulary()` trong `experiments/p_delta/common.py`, đã áp `prompt_fix`), seed 20261204. Chỉ bỏ tên đồng nghĩa/bao hàm X theo một bảng nhỏ chốt trước khi chạy; **không** bỏ theo siêu lớp, để giữ cả tên âm khó lẫn dễ. Danh sách rút được ghi vào file khóa | Không | Luôn |
| **N+** | Như N0-img | ≤ 3 mẫu dương | Chỉ khi G1 đạt |
| **N±** | Như N0-img | ≤ 3 mẫu dương + ≤ 3 mẫu mỗi lớp âm | Chỉ khi G1 đạt |

Quy tắc chọn mẫu, fallback và cache giữ nguyên §5.3 bản gốc.

### 4.2. Contrast chính (khai báo trước, phụ thuộc G1 đã biết trước khi chạy N)

| G1 | Contrast chính | Contrast phụ |
|---|---|---|
| Đạt | ΔMAE(N± − N0-img) | N± − N+, N+ − N0-img, N0-img − B0, N0-rand − B0 |
| Không đạt | ΔMAE(N0-img − B0) | N0-rand − B0, N0-img − N0-rand |

Luôn báo tách **có mặt / vắng mặt**. N0-img − N0-rand đo phần lợi ích đến từ cấu trúc dev (sửa 4). Nếu N0-img tốt mà N0-rand không tốt thì kết luận: "lợi ích phụ thuộc việc biết đúng lớp gây nhiễu trong ảnh", **không** gọi là cải tiến zero-shot.

Tiêu chí quyết định, metric, bootstrap (10.000 lần theo 20 ảnh, seed 20261204) giữ §7 bản gốc. Thêm bắt buộc: C6, P+F đã khóa là cột đối chiếu thực dụng; nếu N còn kém P+F thì không đề xuất thay pipeline chính.

### 4.3. Lưu ý mã khi viết adapter (đã đọc mã 04/12)

1. **Thứ tự nhóm âm phải khớp.** Exemplar âm thứ `i` được gắn vào tên âm thứ `i` qua nhãn nhóm `ind + 1` (`CountGDPlusPlus/models/GroundingDINO/groundingdino_app.py:498-521`, `add_exemplar_tokens` dòng 270). Lớp âm không có mẫu vẫn phải giữ **một entry rỗng** đúng vị trí, nếu không mẫu của lớp sau bị gắn nhầm tên.
2. **Điểm âm ở bộ lọc cuối là max trên mọi token sau dấu "." đầu tiên:** gồm tên các lớp âm, token exemplar âm (`*`, id 1008) và [SEP]. Đoạn dương gồm cả [CLS], token exemplar dương và chính dấu ".". Một lớp âm mạnh là đủ loại vật đích. Quy tắc chọn mẫu §5.3 (bỏ token phân cách) **khác** bộ lọc gốc; ghi rõ cả hai định nghĩa, không sửa bộ lọc gốc.
3. **Kiểm parity trước khi đọc kết quả:** không truyền negative → khớp B0 (như PΔ kiểm, ngưỡng 1e-3 px); N± khi không có mẫu âm → trùng N+; đổi vai dương/âm → token đổi thật.
4. **Tài nguyên:** PΔ chạy khoảng 0.8 s/lượt, VRAM đỉnh khoảng 2.2 GB/GPU. Toàn bộ O1 + N trên 60 query chỉ cỡ vài phút GPU; phần lâu là cài môi trường Kaggle (10–15 phút). Không cần dành 2 GPU-giờ.

### 4.4. Vị trí code (chưa viết)

- Thư mục mới `experiments/n_negative/` (không sửa `.py` cũ hay `experiments/p_delta/`, vì các file đó đã khóa hash).
- `run_oracle_o1.py` (O1), `run_n_negative.py` (N), `evaluate_n.py` (metric + bootstrap + tự kiểm cổng), notebook `kaggle_n_negative_dev.ipynb` với `MODE = "o1"` hoặc `"n"`, `PROTOCOL_LOCK.json`.
- Tái dùng hàm trong `experiments/p_delta/common.py` bằng import, không chép sửa.

## 5. Thứ tự và điều kiện

| Bước | Việc | Máy | Phụ thuộc | Ai |
|---|---|---|---|---|
| S0 | Trí duyệt bản này → khóa sha256 | — | — | Trí |
| S1 | Gán nhãn bước 1 (198 + 40) | Máy cá nhân | — (đang chờ) | Triệu, Trí |
| S2 | Viết code `experiments/n_negative/`, tự kiểm trên dữ liệu giả | Máy cá nhân | S0 | assistant |
| S3 | O0: tổng hợp nhãn, ra Q_ok | CPU | S1 | assistant |
| S4 | O1 trên Kaggle → cổng G1 | Kaggle T4 | S2, S3, Trí duyệt | Trí |
| S5 | N0-img, N0-rand (+ N+, N± nếu G1 đạt) | Kaggle T4 | S4 | Trí |
| S6 | Phân tích, báo cáo, slide dự phòng / Future Work | Máy cá nhân | S5 | assistant, Triệu rà |

S1 và S2 làm song song. Người gán nhãn không xem output O1/N trước khi nộp nhãn.

## 6. Cách viết kết luận trung thực

| Kết quả | Câu được phép |
|---|---|
| G1 không đạt | "Đưa mẫu đúng do người xác nhận vào lượt 2 cũng không giảm lỗi → nút thắt là cách lượt 2 dùng exemplar trên ảnh nhiều loại, không phải bộ chọn mẫu." |
| G1 đạt, N± đạt | "Negative prompting gốc giúp tự chọn mẫu trên dev (thăm dò, dev đã dùng nhiều lần)." |
| N0-img tốt, N0-rand không | "Có ích khi biết đúng lớp gây nhiễu; phụ thuộc cấu trúc câu hỏi, chưa phải zero-shot." |
| N0 tốt, N± không | "Lợi ích của negative text; chưa có lợi ích của pseudo dương/âm." |
| Mọi biến thể kém P+F | "Không thay pipeline chính." |

## 7. Không làm trong bản này

Quét margin PΔ, tăng M, chỉnh lại F, CLIP lớn hơn, P-S (VA-Count), N+F, chạy test, dùng `p4_unseen_v1` để chỉnh.

## 8. Rủi ro

- Q_ok nhỏ → O1 thiếu sức thuyết phục (có luật O2).
- Negative quá mạnh → đếm thiếu ở query có mặt (đã có tiêu chí MAE có mặt +0.25).
- Tên gần nghĩa/bao hàm trong N0-rand → loại theo bảng đồng nghĩa chốt trước khi rút ngẫu nhiên.
- Thời gian: phần lâu nhất là gán nhãn S1 (2–3 giờ của Triệu).

## 9. Checklist duyệt (Trí)

- [ ] Đồng ý 4 điểm sửa (artifact PΔ, A2 = bước 1, O1 trước N±, rò thông tin + N0-rand).
- [ ] Chốt cổng G1: O-true − O-top1 ≤ −0.30 và O-true không kém B0; |Q_ok| ≥ 8.
- [ ] Chốt contrast chính theo G1 (§4.2).
- [ ] Chốt cách rút N0-rand (2 tên, seed 20261204, chỉ bỏ đồng nghĩa/bao hàm theo bảng chốt trước).
- [ ] Đồng ý O2 tùy chọn (hay bỏ hẳn).
- [ ] Cho phép assistant viết code `experiments/n_negative/` (S2).
- [ ] Khóa sha256 bản này **trước** khi xem bất kỳ output O1/N.
- [ ] Triệu xác nhận đồng ý bản sửa (ghi công hướng N cho Triệu).
