# Bàn giao cho Trí — 40 nhãn độc lập và mini app

**08/12/2026 · AI hỗ trợ:** Codex soạn theo yêu cầu của Triệu; không ký duyệt thay ai.

## Việc đã xong

- Triệu đã tự gán và khóa phiên **198/198 crop**. CSV có đủ 198 ID duy nhất, đúng bốn nhãn; SHA-256 khớp phiếu nộp tải từ app. Đây là kiểm cấu trúc/tính toàn vẹn, chưa đánh giá độ đúng của nhãn.
- CSV và phiếu nộp nguyên byte được giữ riêng trên máy Triệu để tránh tác động 40 nhãn đối chiếu. Repo chỉ nhận [bản ghi hash](../reports/TRIEU_LABEL_COMMITMENT_20261208.json), không nhận nhãn từng crop.
- App offline UI 1.1 kèm 594 ảnh gốc, dùng đúng manifest 198 crop và subset 40. Không có blind key hoặc nhãn được điền sẵn. [Mở hướng dẫn app](../tools/annotation_app/README.md).

## Trí làm tiếp

1. Lấy nhánh chứa app; mở `tools/annotation_app/MO_APP_GAN_NHAN.html` bằng Chrome/Edge.
2. Chọn tên Trí và **40 crop đối chiếu**, ghi mức tiếp xúc thực tế. Trí đã tham gia thiết kế/chạy PΔ thì vẫn phải khai thông tin đã xem; không tự gọi là mù hoàn toàn.
3. Gán độc lập, chưa xem 198 nhãn của Triệu hoặc output N. Không thảo luận nhãn từng crop trước khi khóa hai CSV.
4. Tải và nộp **`labels_subset.csv` + `phieu_nop_TRI.json`** sau khi đủ 40 nhãn và đã rà các cờ cá nhân. Giữ nguyên nhãn `uncertain` nếu thiếu căn cứ.
5. Khi hai bộ nhãn đã nộp/khóa, người tổng hợp mới kiểm cả hai, tính đồng thuận O0 từ nhãn độc lập gốc và dựng/khóa oracle manifest theo bản 3. Không sửa nhãn cho giống nhau trước khi tính đồng thuận.

## N và bước sau gán nhãn

N đã hoàn tất suy luận Kaggle 2×T4 lúc khoảng 05:28 ngày 07/12/2026, runner ghim `c0a55b796ea7cae1dccac7fe3adf8910f970dc85`. Artifact được giữ riêng và đã kiểm CRC/hash; **chưa chạy evaluator hiệu quả, chưa công bố MAE/output theo query**. O1 chưa chạy.

**Ghi nhận thứ tự thực tế:** suy luận N diễn ra trước khi nhãn được nộp theo yêu cầu thực thi của Triệu, với output giữ kín. Điều này khác thứ tự gán trước/rồi chạy trong bàn giao 06/12; cần ghi rõ khi tổng hợp, không diễn đạt thành đã tuân thủ đúng thứ tự cũ. Phiếu nộp của Triệu tự khai chưa xem outcome N; sự tiếp xúc của AI với artifact PΔ được phân biệt với tiếp xúc của người gán.

Sau khi hai bộ nhãn được khóa: O0 → oracle manifest → chấm artifact N đã có theo v3; Trí thực hiện O1 trong phạm vi đã chốt. Không cần chạy lại suy luận N chỉ để công bố kết quả; không thay ngưỡng hay chọn lại mẫu từ outcome.

Không có output N, API token, nhãn từng crop hoặc file khóa review nào trong lần bàn giao app này.
