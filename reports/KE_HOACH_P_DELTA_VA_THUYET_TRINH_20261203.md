# Kế hoạch triển khai PΔ và hướng bổ sung cho buổi thuyết trình — 03/12/2026

*Trợ lý AI (Claude) soạn. Trí đồng ý triển khai trong chat 03/12 ("rồi triển khai giúp tôi"). Bước 3 (GPU) vẫn cần duyệt riêng sau bước 0. Kết quả chính P+F đã khóa giữ nguyên; mọi phần dưới đây là phân tích bổ sung trên dev.*

## Tiến độ (cập nhật live — sửa mục này mỗi khi xong một việc)

*Cập nhật lần cuối: 04/12/2026 — đã có kết quả bước 3.*

| Bước | Trạng thái | Ai làm tiếp | File |
|---|---|---|---|
| Khóa giao thức | ✅ Đã khóa (v2 `e55532f3…`, khai báo bước 4 `e691a8c9…`) | — | [PROTOCOL_LOCK.json](../experiments/p_delta/PROTOCOL_LOCK.json) |
| Code | ✅ Xong và tự kiểm trên dữ liệu giả. Chưa chạy thử được `run_p_delta.py` và `step0_clip_scores.py` (cần GPU) | — | [experiments/p_delta/README.md](../experiments/p_delta/README.md) |
| 1. Kiểm người | 🟡 Gói đã xuất (198 crop) — **chờ Triệu gán 198, Trí gán 40**. Không còn đổi được kết luận Mức A (A1, A2 đã hỏng), nhưng vẫn cần để giải thích cơ chế (top-5 có mẫu tốt không) | Triệu, Trí | `HANDOFF/p_delta_label_package_20261203_1651.zip`; khóa `results/countgdpp/p_delta_human_eval_dev_20261203_1651/` |
| 2. Bước 0 | ✅ Đã chạy Kaggle T4 (04/12, commit `c45e862`). K1/K2 đạt. **Quyết định: `RUN_STAGE2`** (PΔ = P ở 4/41; fallback 13/37; PΔ ≠ P-gate 19) | — | [results/countgdpp/p_delta_step0_dev_20261204_0020/summary.json](../results/countgdpp/p_delta_step0_dev_20261204_0020/summary.json) |
| 3. Lượt 2 PΔ | ✅ Đã chạy Kaggle 2×T4 (04/12, stamp `20261204_0032`), mọi kiểm tái lập đạt. **Mức A và Mức B không đạt**: PΔ − P −1.65 [−3.30; −0.25] nhưng **PΔ − P-gate +0.02 [−0.08; +0.12]** → lợi ích chỉ do tắt lượt 2 ([kết quả](P_DELTA_DEV_KET_QUA_20261204.md)). Lệnh đã chạy: Kaggle `MODE="stage2"`, `STEP0_DIR="results/countgdpp/p_delta_step0_dev_20261204_0020"` | Trí | [kaggle_p_delta_dev.ipynb](../experiments/p_delta/kaggle_p_delta_dev.ipynb) |
| 4. Phân xử tranh chấp | ✅ Đã chạy: **đánh đổi** (khung dùng chung 61.6% → 3.1%, MAE có mặt +1.20 [−0.35; +2.83]) | — | [XY_TRANH_CHAP_DEV_KET_QUA_20261203.md](XY_TRANH_CHAP_DEV_KET_QUA_20261203.md) |
| Slide | ⬜ Chưa làm. Đã đủ số cho slide PΔ và slide bước 4; slide "Vì sao P chưa đóng góp" chờ nhãn bước 1 | Trí / assistant | — |

Đề xuất đã sửa: [HUONG_THU_P_DELTA_V2_20261203.md](HUONG_THU_P_DELTA_V2_20261203.md).

**Hướng tiếp theo (04/12):** PΔ khép lại ở đây. Bước 1 (gán nhãn) chuyển sang làm đầu vào cho hướng O → N: [HUONG_THU_N_NEGATIVE_V2_20261204.md](HUONG_THU_N_NEGATIVE_V2_20261204.md), tiến độ theo dõi ở [roadmap/ROADMAP_HUONG_N_20261204.md](../roadmap/ROADMAP_HUONG_N_20261204.md).

**Quy ước máy chạy (Trí, 03/12):** bước nào nạp mô hình (CLIP, CountGD++) thì chạy **Kaggle 2×T4**. Máy cá nhân chỉ làm việc nhẹ: cắt ảnh, đọc JSON, tính metric.

## Tóm tắt thứ tự

| Bước | Việc | Máy | Cần GPU? | Phụ thuộc |
|---|---|---|---|---|
| 1 | Kiểm người 198 crop top-5 trên dev | Máy cá nhân (xuất crop) + người gán | Không | Không |
| 2 | Bước 0: mô phỏng bộ chọn PΔ | Kaggle 2×T4 (phần CLIP bổ sung) | CLIP nhỏ | Không |
| 3 | Chạy PΔ, P-gate lượt 2 | Kaggle 2×T4 | Có | Chỉ khi bước 2 cho "chạy tiếp" |
| 4 | Chỉ phân xử khung bị tranh chấp | Máy cá nhân (chỉ đọc cache) | Không | Khai báo trước riêng |

Bước 1, 2 và 4 độc lập, làm song song được. Bước 3 chờ bước 2. Bước 1 nên **gán nhãn xong trước khi xem kết quả bước 2**, để người gán không bị ảnh hưởng.

---

## Bước 1 — Kiểm người top-5 crop trên dev

**Câu hỏi:** P chưa đóng góp vì (a) top-5 hiếm có mẫu đúng, (b) có mẫu đúng nhưng P chọn sai, hay (c) P chọn mẫu đúng mà lượt 2 vẫn dùng không tốt?

**Đầu vào:**

- [candidates.jsonl](../results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5/candidates.jsonl): 198 crop, 41 query (37 có mặt, 4 vắng mặt).
- Ảnh MUCCA trong `data_external/mucca_zenodo_19231375/MUCCA_1.0/images/`.

**Làm:**

1. Script mới `experiments/p_delta/export_blind_crops.py`. Script cắt bằng `crop_box`, xáo thứ tự (seed 331), đặt tên `crop_001.png…`, và vẽ ảnh gốc có khung. Script ghi file khóa `blind_key.json` (crop → query, proposal_id) và **chỉ người không gán giữ file này**.
2. Phiếu gán `labels.csv` (crop_id, nhãn, ghi chú) với 4 nhãn: `single_target`, `wrong_class`, `multi_object`, `uncertain`.
3. Đề xuất: Triệu gán toàn bộ. Trí gán lại ngẫu nhiên 40 crop để đo độ đồng thuận (báo Cohen's κ, không sửa nhãn theo κ).
4. Sau khi khóa nhãn, ghép với `blind_key.json` và cột `chosen` (B2, P).

**Đầu ra:** `results/countgdpp/p_delta_human_eval_dev_<stamp>/`, gồm `labels.csv`, `summary.json` và bảng:

| Chỉ số | Cách tính |
|---|---|
| Độ phủ nguồn | Số query có mặt có ≥ 1 `single_target` trong top-5 / 37 |
| Chất lượng mẫu P chọn | `single_target` / số mẫu P chọn ở query có mặt |
| Chất lượng mẫu B2 chọn | tương tự |
| Mẫu đúng bị bỏ | Query mà top-5 có `single_target` nhưng P chọn không có |
| Query vắng mặt | Số mẫu P chọn ở 3 query vắng mặt (đều không thể đúng) |

Thêm một phép đọc thăm dò, không dùng để chọn gì: so sai số B0 → P theo nhóm query "mẫu P chọn đều `single_target`" và "có mẫu xấu". Dữ liệu lấy từ predictions đã lưu, không cần GPU.

**Cách đọc → luận điểm slide:**

| Quan sát | Kết luận cho slide "Vì sao P chưa đóng góp" |
|---|---|
| Độ phủ nguồn thấp (top-5 hiếm có mẫu đúng) | Nút thắt ở **nguồn ứng viên lượt 1**. Kiểm CLIP chỉ lọc được, không tạo thêm mẫu đúng |
| Nguồn đủ, P chọn nhiều mẫu xấu, có mẫu đúng bị bỏ | Nút thắt ở **bộ chọn**. Đây là lý do đề xuất PΔ |
| P chọn phần lớn `single_target` mà lượt 2 vẫn kém B0 ở các query đó | Nút thắt ở **cách lượt 2 dùng mẫu**. PΔ khó giúp, nên ưu tiên hướng khác |

**Thời gian:** xuất crop ~1 giờ, gán ~2–3 giờ, tổng hợp ~1 giờ.

---

## Bước 2 — Bước 0: mô phỏng bộ chọn PΔ

**Đầu vào:**

- `candidates.jsonl` dev.
- [clip_cosines.json](../results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json) (cosine 45 tên cho khung B0).
- Bảng ánh xạ tên ở §3.2 bản v2.

**Đã biết từ đọc file:** 188/198 ứng viên khớp khung B0 trong cache (< 1e-3 px), 10 không khớp.

**Làm (Kaggle 2×T4):**

1. Notebook mới `experiments/p_delta/kaggle_p_delta_step0.ipynb`, dùng cùng CLIP/revision và `crop_box`. Notebook tính:
   - 10 crop không khớp × 45 tên;
   - 198 crop × 2 tên đã sửa (`cigarettes`, `sheep`).

   Kiểm 188 crop đã khớp: cosine đích phải bằng `clip_cosine` trong `candidates.jsonl` (< 1e-3). Lệch thì dừng.
2. Script mới `experiments/p_delta/simulate_selector.py` (chạy được ngay trong notebook hoặc máy cá nhân vì chỉ đọc JSON). Script tính margin, mẫu PΔ, k, mẫu P-gate, lý do fallback.

**Đầu ra:** `results/countgdpp/p_delta_step0_dev_<stamp>/`, gồm `selection.jsonl` (từng query) và `summary.json`. Summary có: số query PΔ = P (trên 41), tỉ lệ fallback (tổng và theo nhóm gần nghĩa), phân bố k, số query PΔ ≠ P-gate.

**Luật dừng/chạy tiếp (khóa trong v2 §5.0):**

- PΔ = P ở ≥ 37/41 query → **dừng**.
- PΔ fallback ở ≥ 34/37 query có mặt → **dừng**.
- PΔ ≠ P-gate ở < 5 query → **dừng**.
- Còn lại → **bước 3**.

**Luận điểm slide khi dừng:** "Đối chiếu với 44 lớp khác chỉ đổi bộ mẫu ở X/41 query (fallback Y), nên không đủ tạo khác biệt ở lượt 2. Cùng với bước 1, điều này cho thấy nút thắt nằm ở …"

**Thời gian:** viết code 2–3 giờ, Kaggle dưới 15 phút (ước tính, chưa đo).

**✅ Kết quả bước 0 (04/12, Kaggle T4, `results/countgdpp/p_delta_step0_dev_20261204_0020/`).** K1 lệch 4.5e-08, K2 lệch 1.1e-06 (188 crop khớp cache). Quyết định **`RUN_STAGE2`**, không chạm luật dừng nào:

- PΔ trùng bộ mẫu với P ở **4/41** query có ứng viên. Trong 37 query khác P: 16 là PΔ bỏ hết mẫu (fallback B0), 20 là đổi một phần bộ mẫu, 1 là đổi hẳn.
- PΔ fallback ở **13/37** query có mặt. Lượt 2 chạy 24 lần thay vì 40. PΔ không chọn mẫu nào ở query vắng mặt (P chọn ở 3).
- PΔ ≠ P-gate ở **19/24** query có mẫu, nên tách được tác dụng "chọn mẫu nào" khỏi "có chạy lượt 2 không".
- 89/198 ứng viên bị loại vì thua một lớp khác; lớp thắng hay gặp nhất là `motorbikes`, `cars`, `rulers`, `windows`.
- **`people` fallback 4/5 query có mặt.** Crop người (người ngồi trên xe máy, người cạnh ô tô) bị CLIP thấy giống `motorbikes`/`cars` hơn. Đúng ví dụ người–xe của thầy: PΔ không chọn được mẫu người.

---

## Bước 3 — Chạy PΔ trên Kaggle 2×T4 (có điều kiện)

**Chỉ làm khi bước 2 cho "chạy tiếp".**

**Đầu vào:** `selection.jsonl` của bước 2 (đã khóa), manifest dev, checkpoint CountGD++ như run `p1_dev_kaggle_t4_20261111_1203`.

**Làm:**

1. Runner mới `experiments/p_delta/run_p_delta.py`. Runner import hàm cũ, không sửa `run_b2_verified_pseudo.py` hay `pseudo_clip_verifier.py`. Biến thể: B0, P, PΔ, P-gate.
2. Notebook `kaggle_p_delta_dev.ipynb` chia 20 ảnh thành 2 nửa × 10 ảnh, chạy 2 tiến trình song song với `CUDA_VISIBLE_DEVICES=0` và `=1`, rồi gộp.
3. **Kiểm tái lập trước khi báo số:**
   - số đếm B0 và P chạy lại phải khớp `predictions` dev cũ;
   - bộ mẫu PΔ chạy thật phải khớp `selection.jsonl` của bước 2.

   Lệch thì dừng.
4. Áp F của cấu hình chính đã khóa lên cả 4 biến thể. Áp lên B2 lấy từ output cũ. Tính metric, đếm thừa/thiếu và bootstrap theo ảnh (5000 lần, seed 331).

**Đầu ra:** `results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>/`, gồm `predictions_*.jsonl`, `run_config.json` (GPU, hash input, revision), `result.json` và bảng 9 biến thể: B0, P, PΔ, P-gate, P+F, B2+F, PΔ+F, P-gate+F, C6.

**Kết luận theo tiêu chí v2 §5.4:**

- Mức A đạt, Mức B không: có tín hiệu sửa nhánh P, chưa có lợi thực dụng.
- Cả hai đạt: đủ lý do đề xuất nghiên cứu tiếp trên tập mới. Chưa gọi là cải thiện đã xác nhận.
- Không đạt: báo kết quả âm cùng phép đọc nguyên nhân từ bước 1.

**Thời gian:** viết runner 3–4 giờ. GPU ước 1–2 giờ, vì lượt 1 + 3 biến thể lượt 2 trên 60 query, chia 2 GPU. Chưa đo.

---

## Bước 4 — Chỉ phân xử khung bị hai câu hỏi tranh nhau

Hướng gợi ý ở mục 5 báo cáo [XY_CLIP_ASSIGN](XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md). Bước này nhắm vào khung dùng chung X/Y (59% ở P+F trên test, 61.6% trên dev) và ví dụ người–xe.

**Cần khai báo trước riêng:** `experiments/xy_clip_assign/KHAI_BAO_TRUOC_TRANH_CHAP_<ngày>.md`. Đây là **thêm một lần dùng dev**.

**Luật (không tham số):** trong một ảnh, với cấu hình C:

- Khung b giữ cho câu q được gọi là **bị tranh chấp** khi có câu q' khác trên cùng ảnh giữ một khung b' với IoU(b, b') ≥ 0.5 (cùng `IOU_T` của thí nghiệm A).
- Khung bị tranh chấp: giữ cho q khi c(b, q) ≥ c(b, q') với mọi q' đang tranh b.
- Khung **không** bị tranh chấp: giữ nguyên.

Luật này dùng tên các câu hỏi khác trên cùng ảnh (đầu vào, không phải GT), giống A_Q. Phải ghi rõ điều này.

**Đầu vào:** bundle dev `p1_dev_kaggle_t4_20261111_1203_m5_offline_T/bundle.json`, `clip_cosines.json` (đã có cosine cho khung B0 và tau0.200 với mọi tên câu hỏi dev), freeze v2, annotations MUCCA (chỉ để chấm).

**Máy:** máy cá nhân. Chỉ đọc JSON và tính IoU, không nạp mô hình. Script mới `experiments/xy_clip_assign/contested_only_dev.py`, kế thừa phần kiểm hash và tái lập MAE dev của `xy_clip_assign_dev.py`.

**So sánh khai báo trước:**

- Chính: P+F+tranh chấp − P+F.
- Phụ: C6+tranh chấp − C6, B0+tranh chấp − B0.

Báo Δ khung dùng chung, Δ MAE có mặt, FPR, đếm thừa/thiếu và riêng nhóm cặp khác hẳn (người–xe).

**Tiêu chí đề xuất:**

- **Có ích:** khung dùng chung giảm (CI không chứa 0) **và** MAE có mặt không tăng (ước lượng điểm ≤ 0).
- **Đánh đổi:** khung dùng chung giảm nhưng MAE có mặt tăng. Đây là kết quả của A_Q.

**Luận điểm slide:** "Lỗi cũ là bỏ cả vật đúng. Khi chỉ phân xử chỗ hai câu hỏi tranh nhau, khung dùng chung giảm từ … xuống …, MAE có mặt …" Báo kèm: dev, đã dùng nhiều lần, chưa có tập độc lập.

**Thời gian:** khai báo 1 giờ, code 2 giờ, chạy vài phút.

**✅ Đã chạy 03/12** ([kết quả](XY_TRANH_CHAP_DEV_KET_QUA_20261203.md)), theo khai báo là **đánh đổi**:

- Khung dùng chung của P+F giảm từ 61.6% xuống 3.1%.
- Số vật đúng bị bỏ giảm một phần ba so với A_Q (64 so với 97).
- MAE có mặt vẫn +1.20 [−0.35; +2.83].
- Cặp người–xe (khác hẳn, 6 ảnh) tệ hơn.
- Tín hiệu phụ: B0+T có MAE 3.98, ngang C6.

Luận điểm slide: nút thắt của X/Y là **bộ phân biệt** (CLIP trên ô cắt chỉ đúng khoảng một nửa số khung tranh chấp), không phải luật áp dụng.

---

## Chuyển thành slide và trả lời phản biện

Đề xuất thêm 2–3 slide **dự phòng/hướng phát triển**. Không đổi slide kết quả chính.

| Slide | Nội dung | Nguồn |
|---|---|---|
| "Vì sao P chưa đóng góp" | Bảng bước 1: độ phủ nguồn, chất lượng mẫu P/B2, chỗ nút thắt | Bước 1 |
| "Thử sửa P bằng đối chiếu lớp (PΔ)" | Bước 0 (đổi mẫu, fallback). Nếu chạy bước 3 thì thêm bảng 9 biến thể | Bước 2–3 |
| "Phân xử khung tranh chấp X/Y" | Δ khung dùng chung, Δ MAE có mặt, ví dụ ảnh người–xe | Bước 4 |

**Câu hỏi thầy dễ hỏi và cách trả lời:**

| Câu hỏi | Trả lời |
|---|---|
| "P không giúp, vậy đóng góp của nhóm là gì?" | Kết quả chính đã khóa vẫn giảm 24% so với B0 trên test. Nhóm còn tìm được vì sao P không giúp (bước 1), và đó là kết quả có kiểm chứng chứ không đoán |
| "F giống DAVE?" | Ba điểm khác: quyết định theo từng khung, không huấn luyện, kết hợp điểm CountGD++. Bước 4 thêm phân xử giữa các câu hỏi, DAVE không có |
| "Sao không chạy lại test cho PΔ?" | Test chỉ chạy một lần theo D9. Chạy lại để chọn phương pháp là rò rỉ. PΔ chỉ là thăm dò trên dev, cần tập mới để xác nhận |
| "Dev nhỏ, dùng nhiều lần?" | Đúng. Nhóm tự nêu: CI rộng, mọi kết luận dev là thăm dò |
| "PΔ dùng thêm thông tin?" | Có: biết 45 tên lớp MUCCA. Đã công bố. Bước 4 chỉ dùng tên các câu hỏi trên cùng ảnh |

---

## Checklist duyệt (cập nhật live)

**Giao thức PΔ v2**

- [x] Đồng ý 4 điểm sửa (dẫn A_V, Mức B mới, bước 0 + luật dừng, ánh xạ tên/đường dẫn).
- [x] Chốt bảng ánh xạ `cigaretts → cigarettes`, `sheeps → sheep`. Giữ `glasses` nguyên, không gộp lớp gần nghĩa.
- [x] Chốt ngưỡng: 0.3 vật/query, 10 điểm phần trăm, luật dừng 37/41, 34/37, < 5.
- [x] Chốt dùng F đã khóa (không chỉnh lại) cho Mức B. *Làm rõ 03/12 khi tự kiểm, trước mọi kết quả PΔ: B2+F dùng cấu hình B2+F đã khóa riêng trong freeze (dev 3.73, chặt hơn); PΔ+F và P-gate+F dùng F chính.*
- [x] Khóa bản v2 **trước** khi xem output mới: sha256 `e55532f3b22923e3c3ec96a542afb8c9b4c173c6da51a316f51ca60193ccae80` (ghi trong `PROTOCOL_LOCK.json` và WORKLOG).

**Kiểm người**

- [x] Theo đề xuất: Triệu gán 198, Trí gán lại 40 (`?subset=1`). `blind_key.json` để trong `results/`, không ai mở trước khi nộp nhãn. *Triệu cần xác nhận nhận việc.*
- [x] Định nghĩa 4 nhãn: `HUONG_DAN_GAN_NHAN.md` trong gói.

**Code và máy**

- [x] Đã tạo `experiments/p_delta/` và script mới; không sửa `.py` cũ.
- [x] Đã xuất crop (03/12, máy Trí).
- [x] Đồng ý chạy bước 0 trên Kaggle. **Còn: push nhánh lên GitHub** (notebook clone từ đó) rồi bấm chạy.
- [x] Bước 3: Trí duyệt sau khi thấy kết quả bước 0 và tự chạy Kaggle `MODE="stage2"` (04/12). Bước 1 làm song song; người gán không xem output bước 0/3 trước khi nộp nhãn.
- [x] Mọi script tự dừng nếu thư mục output đã có. Stamp theo giờ chạy.

**Bước 4**

- [x] Làm bước 4. Khai báo khóa trước khi chạy, đã chạy 03/12 → **đánh đổi** (xem báo cáo).

**Trình bày**

- [ ] Vị trí slide mới (dự phòng hay "hướng phát triển"). Giữ nguyên slide kết quả chính.
- [ ] Thống nhất câu ghi công cho PΔ (Triệu đề xuất) và bước 4.
