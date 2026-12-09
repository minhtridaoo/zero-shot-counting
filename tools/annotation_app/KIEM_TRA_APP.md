# Kiểm tra mini app gán nhãn

**Ngày:** 07/12/2026; cập nhật UI 1.1 ngày 08/12/2026. **Nhãn AI:** Codex soạn app, tài liệu và kiểm thử phần mềm.

## Kết quả

**42 kiểm tra đạt** sau khi sửa UI 1.1, mở HTML trực tiếp qua `file://` trong các phiên trình duyệt riêng: chạy lại 26 kiểm tra chức năng/khôi phục trên Chrome và thêm 8 kiểm tra giao diện trên mỗi trình duyệt Chrome, Edge. Đã xem ảnh chụp màn hình bắt đầu, khai báo thông tin và trang gán nhãn để kiểm bố cục.

### Kiểm tra bổ sung cho UI 1.1

- Mở nhầm đường dẫn `template.html` tự chuyển sang `MO_APP_GAN_NHAN.html`, có CSS và JavaScript hoạt động. Mã mẫu để build được đổi thành `view.template.html.in`.
- Hai bước bắt đầu giữ thông tin khi quay lại; cả năm mục tiếp xúc vẫn yêu cầu người dùng tự chọn.
- Ở 1366 × 768, thấy đủ bốn nút nhãn và nút hoàn tác không cần cuộn; không tràn ngang.
- Tab ảnh thực sự chuyển giữa ba ảnh/từng ảnh riêng; chuyển tab không gán nhãn. Phóng ảnh và Esc hoạt động.
- Phiên giả lập phiên bản 1.0 tiếp tục được trên 1.1, giữ nhãn, ghi chú, cờ xem lại và khóa lưu cũ. Kiểm trên profile riêng, không đọc nhãn thực của người dùng.
- Ở 390 × 844, nút sao lưu/khôi phục vẫn có thể truy cập; không tràn ngang. Không có lỗi JavaScript chưa xử lý trong các luồng đã kiểm.

| Nhóm | Nội dung đã kiểm |
|---|---|
| Đúng gói | 198 crop, 594 ảnh và đúng 40 crop đối chiếu; nạp ba ảnh cho mỗi item. Nhập lại thư mục ảnh tính ra cùng fingerprint với gói tích hợp. |
| Phiên cá nhân | Yêu cầu tên và khai báo mức tiếp xúc; bắt đầu chưa có nhãn. Tách phiên toàn bộ/subset; tải lại trang khôi phục nhãn, ghi chú và cờ xem lại. |
| Thao tác | Phím 1–4, tự chuyển, hoàn tác; gõ ghi chú không gán nhãn. Cờ xem lại độc lập với nhãn `uncertain`. |
| Sao lưu | Xuất JSON, khôi phục bản sao đúng người trong phiên mới; từ chối bản sao khác người/chế độ. Khi lưu trình duyệt thất bại, hiện thông báo và vẫn cho tải bản sao thủ công. |
| Nộp nhãn | CSV UTF-8 không BOM, đúng bốn cột; đủ 198 hoặc đúng 40 ID, không trùng. Hỗ trợ tiếng Việt, dấu phẩy, dấu nháy và xuống dòng trong ghi chú. `uncertain` là nhãn hợp lệ. |
| Khóa và kiểm byte | Phiên đã khóa chỉ đọc; hash trên phiếu nộp khớp byte CSV; tải lại CSV không thay đổi byte. |
| Phạm vi dữ liệu | Từ chối manifest đổi subset hoặc có đường dẫn vượt thư mục; không có yêu cầu mạng bên ngoài trong phiên kiểm thử. Bốn hình tập thao tác không xuất được CSV nghiên cứu. |
| Hiển thị | Không có lỗi JavaScript chưa xử lý trong luồng đã kiểm; cửa sổ hẹp không tràn ngang toàn trang. Giao diện được thiết kế chính cho máy tính. |

Kiểm tra không thay thế việc người dùng tự đánh giá và gán nhãn. Chưa có nhãn nghiên cứu được tạo hoặc xác nhận trong quá trình này.

## Tách dữ liệu kiểm thử khỏi dữ liệu nghiên cứu

- Nhãn giả dùng để kiểm nút bấm và CSV nằm riêng trong `tmp/annotation_qa`, có tên `QA_ONLY_*` / `NEVER_SUBMIT` và tên người giả. Các file đó **không nằm trong gói gửi Trí**, không dùng làm nhãn của Trí/Triệu.
- Các phiên kiểm thử dùng bộ nhớ trình duyệt riêng, không ghi vào tiến độ trong Chrome thường dùng của hai người.
- Không mở blind key, không đối chiếu GT, không chạy mô hình hay tính MAE để kiểm app.
- Ảnh trong app giữ nguyên byte từ ZIP người dùng cung cấp. `SOURCE_PACKAGE.json` lưu hash ZIP, manifest và từng ảnh để truy nguồn.

## Khi sử dụng thực tế

1. Giải nén toàn bộ gói vào một thư mục rồi mở `MO_APP_GAN_NHAN.html`; không mở HTML bên trong cửa sổ ZIP.
2. Giữ HTML cạnh thư mục `goi_198_crop`. Không di chuyển riêng HTML khi đang làm.
3. Cuối mỗi buổi tải bản sao JSON. Bộ nhớ trình duyệt không phải bản sao duy nhất.
4. Chỉ nộp CSV và phiếu nộp do phiên của chính mình xuất sau khi đủ nhãn. Khóa trong app là khóa local; nhóm vẫn cần lưu nguyên bản và ghi hash/thời điểm nhận.

Xem quy trình đầy đủ trong `KE_HOACH_VA_HUONG_DAN_GAN_NHAN.md`.
