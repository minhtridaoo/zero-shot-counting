# Khai báo trước — chỉ phân xử khung bị hai câu hỏi tranh nhau (bước 4), CHỈ DEV — 03/12/2026

*Trợ lý AI (Claude) soạn theo kế hoạch [KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md](../../reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md) bước 4; Trí đồng ý triển khai trong chat 03/12/2026 ("rồi triển khai giúp tôi"). File này khóa bằng sha256 ghi trong `experiments/p_delta/PROTOCOL_LOCK.json` **trước khi** chạy. Không sửa sau khi xem kết quả.*

## 1. Lý do

Thí nghiệm A (22/11, [kết quả](../../reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md)) áp luật "giữ khung khi giống câu được hỏi nhất" cho **mọi** khung. Khung dùng chung X/Y giảm mạnh, nhưng bỏ cả vật đúng: P+F mất 97 khung đúng loại, MAE có mặt +1.88. Gợi ý ở mục 5 của báo cáo đó: **chỉ phân xử khung thật sự bị hai câu hỏi tranh nhau**, giữ nguyên khung không tranh chấp.

## 2. Luật (không tham số)

Với cấu hình C và một ảnh có các câu hỏi Q (X, Y, Z: đầu vào của ảnh, không phải GT):

1. K_C(q) là các khung C giữ cho câu q (P+F, C6 lấy F đúng như freeze v2; B0 giữ mọi khung).
2. Khung b ∈ K_C(q) **bị tranh chấp** khi có q' ≠ q trên cùng ảnh và b' ∈ K_C(q') với IoU(b, b') ≥ 0.5 (cùng `IOU_T` của thí nghiệm A). Gọi tập các q' như vậy là R(b).
3. Khung bị tranh chấp được giữ cho q khi và chỉ khi c(b, q) ≥ c(b, q') với mọi q' ∈ R(b). c là cosine CLIP của **chính khung b** với câu `a photo of {tên}`. Hòa thì giữ.
4. Khung không bị tranh chấp: giữ nguyên.

Mỗi câu quyết định độc lập trên tập khung gốc của C (không lặp).

## 3. Đầu vào (chỉ đọc, kiểm hash)

- Bundle dev `results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5_offline_T/bundle.json`, freeze v2, manifest dev, annotations/class_mapping MUCCA (chỉ để chấm), cùng hash như `xy_clip_assign_dev.py`.
- Cosine đã tính 22/11: `results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json` (nguồn B0 và tau0.200, mọi tên câu hỏi dev). **Không tính CLIP mới.**
- Kiểm trước khi báo số: tái lập MAE dev của P+F 3.5333, B0 6.2833, C6 4.0167; cosine trong cache với tên câu hỏi phải khớp cột `clip` của bundle (< 1e-3). Lệch thì dừng.

## 4. So sánh khai báo trước

Δ = (có phân xử) − (gốc); CI 95% bootstrap ghép cặp theo 20 ảnh, 5000 lần, seed 331 (giống thí nghiệm A).

| Vai trò | So sánh |
|---|---|
| **Chính** | P+F+T − P+F |
| Phụ | C6+T − C6 |
| Phụ | B0+T − B0 |

Chỉ số: khung dùng chung X/Y (ảnh có đúng 2 câu có mặt, định nghĩa như thí nghiệm A), MAE có mặt, MAE cả 60, FPR vắng mặt, đếm thừa/thiếu, tỉ lệ khung đúng loại (kiểm bằng điểm GT), số khung bị tranh chấp và số khung bị bỏ (đúng loại / loại khác / không có điểm), tách cặp `distinct` / `confusable` theo `selection_meta.json`.

## 5. Cách đọc (khóa trước)

| Kết quả so sánh chính | Đọc là |
|---|---|
| Δ khung dùng chung < 0 (CI không chứa 0) **và** Δ MAE có mặt ≤ 0 (ước lượng điểm) | **Có ích trên dev** (thăm dò) |
| Δ khung dùng chung < 0 nhưng Δ MAE có mặt > 0 | **Đánh đổi** (như thí nghiệm A) |
| Δ khung dùng chung ≥ 0 | **Không giúp** |

## 6. Giới hạn

- Dev 20 ảnh, đã dùng để chọn F và cho thí nghiệm A. Đây là **lần dùng dev thêm**, chỉ là thăm dò. Không chạy test, không thay kết quả chính.
- Luật dùng tên các câu hỏi khác trên cùng ảnh (giống A_Q): đó là thông tin đầu vào, phải nêu khi trình bày.
- Một lần chạy, không có lưới tham số. Không đổi IoU, không thêm biên độ sau khi xem.
