# Đối chiếu phiếu chấm với slide — bản 3 (25/11/2026, tối)

- **Phiếu chấm:** ảnh Trí gửi 25/11 (mục 1 → 7, tổng 100 điểm).
- **Slide:** `final/slides/main.pdf`, **48 trang** = 39 trang trình bày (gồm bìa, mục lục, 5 trang chia mục, trang Hỏi đáp) + 9 trang dự phòng. Số trang dưới đây là số in ở góc phải (x/48).
- **Kịch bản nói:** `final/slides/notes.pdf` (34 trang, mỗi trang ghi người nói và thời gian).
- Bảng này chỉ ghi slide nào đáp ứng tiêu chí nào. **Không tự chấm điểm.**
- Bản trước (46 trang) đã thay; bản gốc lưu tại `quá khứ/snapshots/2026-11-25_slide_truoc_sua_theo_prompt_claude/` ở checkout chính.

| Tiêu chí (điểm) | Slide đáp ứng | Ghi chú |
|---|---|---|
| **1. Lý do, cơ sở (5)** | 4 Bối cảnh, vì sao chọn CountGD++; 5 Khoảng trống của FSC-147, MUCCA, bài X/Y | Related work chuyển thành slide 22 "Điểm khác biệt" |
| **2.1 Phát biểu bài toán (15)** | 7 Input/output, đơn vị "query = (ảnh, tên class)", present/absent, Y1–Y3; 9 RQ1–RQ3 và đóng góp | |
| **2.2 Hình minh họa (5)** | 8 mcac_12: plates 36 / bowls 36 / spoons 34 (GT 16 / 3 / 0), 36/36 box trùng | |
| **3. Phương pháp, điểm khác biệt (30)** | Baseline trước: 11 **B0** (sơ đồ + ảnh 33 box), 12 **B2** (ảnh 3 pseudo-exemplar là mép đĩa → 36 box). Chẩn đoán 13–16 (VĐ1–VĐ3). Cải tiến 17 **P** (câu dễ hiểu → các bước → nhánh fallback theo code), 18 **F** (câu dễ hiểu → công thức → ví dụ; θ riêng từng cấu hình). 19 **P+F** (sơ đồ có nhánh "còn mẫu / không còn"), 20 **C6** (sơ đồ riêng, θ 0.427). 21 bảng 5 cấu hình: số lượt, P, F(θ), vai trò, câu hỏi trả lời. 22 khác biệt so với PseCo / VA-Count / DAVE | Slide 22 ghi rõ chưa so trực tiếp, không khẳng định tốt hơn. CLIP ghi rõ là công cụ phụ (17) |
| **4.1 Dataset (10)** | 24 MUCCA: ảnh gì, nhãn điểm theo class (ảnh GT mcac_12), vì sao phù hợp, ví dụ 1 ảnh → 3 query; 25 bốn tập, số ảnh và số query riêng, 120 → 119 (t37_1 uncertain, loại trước khi chạy); 26 tách benchmark 1.190 ảnh / MUCCA / khảo sát 300 ảnh, ghi FSCD-147 và FSC-147 cùng nguồn ảnh | Thống kê 200 ảnh, 45 class, 2–7 class/ảnh, 12.265 điểm đã tính lại từ `annotations.json` |
| **4.2 Độ đo (10)** | 27 MAE (ý nghĩa → tính tay trên 3 query thật → công thức), RMSE (ví dụ minh họa có gắn nhãn "số tự dựng"); 28 FPR_absent (mẫu số 40, B0 10/40), MAE toàn tập và MAE present, shared box (không phải độ chính xác định vị), CI chứa 0 = chưa đủ bằng chứng | Giao thức tách sang 29 |
| **4.3 Kết quả (5)** | 29 giao thức D9; 30 **bảng chính** 5 cấu hình có mô tả ngắn, MAE / MAE present / FPR (x/40); 31 so sánh cặp + 3 kết luận; 32 giải thích (P 108/120, F đổi thừa thành thiếu) | Số đối chiếu `result.json`: MAE 7.71 / 9.61 / 5.82 / 5.70 / 4.63; FPR 25 / 25 / 22.5 / 25 / 10% |
| **4.4 Demo, thực nghiệm khác TLTK (5)** | 33 demo chạy model thật trên ảnh mới; 34 thực nghiệm khác bài báo: đo shared box X/Y và absent query trên ảnh nhiều class, khảo sát 300 ảnh FSC-147 (kết quả bất lợi) | **Demo GPU chưa chạy thử**; slide ghi rõ. Ảnh chụp là lần kiểm CPU |
| **5. Nhận xét, kết luận (5)** | 36 nhận xét (điều rút ra, bài học chọn cấu hình C6, điều chưa trả lời); 37 bảng vấn đề → cải tiến → kết quả; 38 hướng phát triển | |
| **6. Slide đầy đủ, dễ hiểu, có số trang (5)** | Mọi trang có số x/48 (kể cả trang chia mục, Hỏi đáp, dự phòng). Đã render và xem cả 48 trang | Không dựng chương riêng cho mục này |
| **7. Hỏi đáp (5)** | 39 "Cảm ơn · Hỏi đáp"; dự phòng 40–48 | Slide "Phân công công việc" đã bỏ theo yêu cầu Trí; đóng góp ở `reports/PHAN_CONG_TRI_TRIEU_BAO_CAO_SLIDE.md` |

## Thời lượng

Theo `[m:ss]` trong ghi chú (`PYTHONIOENCODING=utf-8 python final/slides/_tools/timing.py final/slides/main.tex`): **23 phút 50 giây**. Trí khoảng 12 phút, Triệu khoảng 12 phút. Chưa tập bấm giờ thật.

## Chuyển xuống dự phòng

Kết quả đầy đủ có RMSE (40), một ảnh năm cấu hình (41), box đúng/sai class (42), theo loại cặp (43), ví dụ thành công / thất bại (44–45), gán box theo CLIP trên dev (46), dev và thứ hạng (47), v1 + chi phí + tái lập (48).
