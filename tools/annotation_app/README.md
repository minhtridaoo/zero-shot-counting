# Mini app gán nhãn exemplar — UI 1.1

**AI hỗ trợ:** Codex viết ứng dụng và tài liệu theo yêu cầu của Triệu. Nhãn nghiên cứu do người dùng tự gán. Cập nhật 08/12/2026.

## Trí bắt đầu tại đây

1. Checkout nhánh chứa app, hoặc tải ZIP của **đúng nhánh đó** rồi giải nén toàn bộ. GitHub chỉ hiển thị mã HTML, không chạy app trong trang xem file.
2. Mở `tools/annotation_app/MO_APP_GAN_NHAN.html` trên máy bằng Chrome/Edge. Có thể bấm đúp `MO_APP.bat` trên Windows.
3. Nhập tên **Trí**, chọn **40 crop đối chiếu**, bấm **Tiếp tục**, khai trung thực năm mục tiếp xúc rồi bắt đầu. Không chọn lại tập 40 crop.
4. Gán độc lập với Triệu. Phím 1–4 chọn nhãn, Z hoàn tác, U tới crop còn thiếu, R đánh dấu xem lại. `uncertain` là nhãn hợp lệ.
5. Đủ 40/40, rà và bỏ các cờ xem lại, bấm **Khóa & tải CSV**, rồi **Tải phiếu nộp**. Nộp `labels_subset.csv` và `phieu_nop_TRI.json`.

Không cần Internet, Python, tài khoản, GPU hoặc API để gán nhãn. Hướng dẫn chi tiết: [kế hoạch gán nhãn](KE_HOACH_VA_HUONG_DAN_GAN_NHAN.md); quy tắc của gói gốc: [hướng dẫn gốc](HUONG_DAN_GOC_CUA_GOI.md).

## Bảo toàn dữ liệu

- Gói nguồn của Trí: `p_delta_label_package_20261203_1651.zip`; 198 crop, 594 ảnh nguyên byte, 40 crop đối chiếu cố định.
- `SOURCE_PACKAGE.json` ghi hash gói, manifest và từng ảnh. Thư mục này không có blind key, nhãn đã gán, prediction hoặc kết quả N.
- Tiến độ lưu trong trình duyệt theo tên, chế độ, fingerprint. Tải bản sao JSON cuối mỗi buổi. Khi đổi thư mục/máy/trình duyệt, khôi phục JSON của chính mình nếu không thấy phiên cũ.
- Chưa xem nhãn chi tiết của người còn lại hoặc outcome N trước khi cả hai CSV độc lập đã được nộp/khóa.
- Khóa trong app chỉ khóa phiên local. Người tổng hợp còn cần giữ nguyên byte CSV, đối chiếu phiếu nộp và ghi hash/thời điểm nhận.

## Mã nguồn và kiểm tra

`app.js` xử lý tương tác; `style.css` là lớp nền; `ui.css` chứa bố cục 1.1; `view.template.html.in` là mẫu build. `template.html` chỉ chuyển sang app đầy đủ để tránh mở nhầm trang mẫu.

App đã build sẵn. Nếu sửa UI, có thể dựng lại bằng Python 3.10+ với `python tools/annotation_app/build_app.py`. Script kiểm hash ảnh/manifest và chỉ viết lại HTML, không chấm kết quả hay tạo nhãn.

UI 1.1 có 42 kiểm tra phần mềm đạt, xem [phạm vi kiểm tra](KIEM_TRA_APP.md). Các dữ liệu kiểm thử giả không nằm trong thư mục phát hành. Chưa có kiểm tra đúng/sai ngữ nghĩa cho nhãn người dùng.
