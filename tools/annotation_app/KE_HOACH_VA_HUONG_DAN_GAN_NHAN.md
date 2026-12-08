# Kế hoạch và hướng dẫn gán nhãn — O → N v3

**Ngày:** 07/12/2026. **Nhãn AI:** Codex soạn kế hoạch và mini app theo yêu cầu của Triệu. Mọi nhãn nghiên cứu phải do Trí/Triệu tự gán; app không dự đoán hoặc gợi ý nhãn.

**Cập nhật giao diện 1.1 — 08/12/2026:** màn hình bắt đầu có hai bước; các chế độ xem ảnh hoạt động độc lập. Dùng file `MO_APP_GAN_NHAN.html` tại cùng vị trí và cùng trình duyệt để tiếp tục phiên cũ. Không đổi cách lưu, bốn nhãn hoặc tập 40 crop.

**Mục tiêu:** đánh giá chất lượng mẫu giả trong top-5 đã khóa để làm O0 và chuẩn bị O1. Không đếm toàn ảnh, không sửa nhãn GT và không gán nhãn output N.

## 1. Mở app và bắt đầu trong 5 phút

1. Mở **`MO_APP_GAN_NHAN.html`** bằng Chrome hoặc Edge. Giữ file này cạnh thư mục `goi_198_crop`; không cần Internet, API hay cài Python.
2. Nhấn **Hướng dẫn**, đọc bốn định nghĩa. Có thể bấm **Thử thao tác trước**; đây chỉ là hình tập dùng giao diện, không phải ví dụ chuẩn của bộ dữ liệu và không xuất nhãn nghiên cứu.
3. Nhập **tên của chính mình**. Triệu chọn **toàn bộ 198 crop**; Trí chọn **40 crop đối chiếu**, rồi bấm **Tiếp tục**. Đừng chọn lại 40 crop: app đã lấy đúng danh sách cố định trong gói gốc.
4. Ở bước **Trước khi gán**, ghi trung thực năm mục **mức tiếp xúc**: đã xem blind key, candidates, selection, output PΔ chi tiết và output N hay chưa. Không nhớ thì chọn “Không nhớ”; app không loại người đã có tiếp xúc. Biết MAE tổng trong báo cáo khác với biết crop nào được phương pháp nào chọn.
5. Bấm **Bắt đầu gán nhãn**. Gói 198 crop đã được gắn sẵn; không phải chọn ảnh hay nhập tên lớp.
6. Với mỗi crop, đọc **tên lớp đích**, nhìn **ô cắt**, dùng vùng quanh/cả ảnh nếu cần rồi chọn nhãn. Có thể bấm ảnh để phóng lớn, nhấn Esc để đóng.
7. Gán 10–15 crop đầu chậm để quen quy tắc. Rà lại riêng các crop đó nếu cần; không gửi lựa chọn cho người còn lại. Sau đó tiếp tục theo các buổi ở mục 3.
8. Cuối mỗi buổi, bấm **Tải bản sao tiến độ**. Khi đủ nhãn và đã rà các cờ cá nhân, bấm **Khóa & tải CSV**, rồi **Tải phiếu nộp**.

**App lưu riêng theo tên người + chế độ + fingerprint của gói ảnh.** Khi quay lại, mở đúng file HTML, dùng cùng trình duyệt, nhập cùng tên/chế độ và ghi lại mức tiếp xúc. App sẽ khôi phục đúng tiến độ. Nếu chuyển máy hoặc vị trí file làm mất bộ nhớ trình duyệt, mở phiên đúng người/chế độ rồi dùng **Khôi phục bản sao** với JSON của chính mình.

## 2. Chọn đúng bốn nhãn

Câu hỏi duy nhất: **ô cắt này có dùng làm mẫu cho tên lớp đích ghi trên màn hình được không?**

| Phím | Nhãn | Khi nào dùng? |
|---|---|---|
| **1** | `single_target` | Một vật đích rõ ràng, phần lớn ô là vật đó. Vật bị cắt một phần nhưng vẫn nhận rõ thì vẫn tính. |
| **2** | `wrong_class` | Vật thuộc loại khác hoặc không có vật đích rõ ràng: nền, mảnh vụn. |
| **3** | `multi_object` | Có nhiều vật đáng kể trong ô: nhiều vật đích dính nhau hoặc vật đích cùng vật khác lớn. Không gộp trường hợp nhiều vật vào “sai loại”. |
| **4** | `uncertain` | Quá nhỏ/mờ, bị che hoặc thiếu căn cứ để quyết định. Đây là một nhãn hợp lệ, không phải bỏ trống. |

Quy tắc được giữ nguyên từ `HUONG_DAN_GAN_NHAN.md` trong ZIP của Trí; bản sao ở `HUONG_DAN_GOC_CUA_GOI.md`. Không đặt thêm ngưỡng diện tích hay yêu cầu vật phải nguyên vẹn. Nếu gặp ca chưa được quy tắc phân biệt rõ, dùng `uncertain` và ghi lý do ngắn thay vì đoán theo tên lớp.

- **Ô cắt** là đối tượng được gán nhãn. Vùng quanh và ảnh toàn cảnh chỉ cung cấp ngữ cảnh; vật ngoài khung đỏ không làm ô cắt trở thành `single_target`.
- Ô có vật đích và nhiều vật đáng kể khác vẫn thuộc tình huống `multi_object`; việc có vật đích không tự đủ để chọn 1.
- Không cố làm số lượng bốn nhãn cân bằng. Không suy nhãn từ số crop của cùng một lớp hoặc từ điều mình nhớ về lỗi của mô hình.
- Bốn nhãn này không tách hoàn toàn hai trục “đúng lớp” và “một vật”; giữ giới hạn đó khi diễn giải O0, không tự mở rộng bảng nhãn lúc đang gán.

## 3. Phân công và lịch làm

| Người | Phần việc | Chia buổi đề nghị | File cuối |
|---|---|---|---|
| **Triệu** | Toàn bộ 198 crop, theo thứ tự đã xáo trong gói | 1–50, 51–100, 101–150, 151–198; nghỉ 5–10 phút giữa buổi | `labels.csv` + `phieu_nop_TRIEU.json` |
| **Trí** | 40 crop thuộc tập đối chiếu cố định, gán độc lập | Hai buổi 20 crop | `labels_subset.csv` + `phieu_nop_TRI.json` |

Ước lượng từ hướng dẫn nhóm: Triệu khoảng **2–3 giờ**, Trí khoảng **25–40 phút**, tùy số ca khó. Đây chưa phải tốc độ đã đo của app. Không đặt chỉ tiêu số crop/phút; chậm lại khi đổi loại vật hoặc gặp crop mờ.

Hai người có thể làm song song. Trước khi nộp và khóa cả hai CSV, không trao đổi nhãn từng crop, không xem CSV của người còn lại và không mở prediction/ảnh minh họa/MAE của N. N đã chạy suy luận nhưng chưa chấm hiệu quả; không cần chạy lại N sau gán nhãn.

Nếu phải hỏi về cách hiểu quy tắc, hỏi bằng mô tả chung, không đưa crop cụ thể kèm nhãn mình đã chọn để người kia làm theo. Ghi lại mọi làm rõ quy tắc; nếu cần đổi định nghĩa thật sự, dừng để nhóm chốt trước khi tiếp tục, không âm thầm đổi cách gán giữa chừng.

## 4. Dùng app nhanh mà vẫn kiểm soát được nhãn

| Thao tác | Cách dùng |
|---|---|
| Chọn nhãn | Phím **1–4**, hoặc bấm nút. Mặc định tự sang crop tiếp theo; có thể tắt tự chuyển. |
| Sửa nhấn nhầm | **Z / Hoàn tác** quay về crop vừa gán và phục hồi nhãn trước đó. Hoặc dùng ← để quay lại, chọn nhãn mới. |
| Xem ngữ cảnh | Chọn **Cả 3 ảnh / Ô cắt / Vùng quanh / Cả ảnh** để đổi chế độ xem; bấm ảnh để phóng lớn, Esc để đóng. App không hiện query/proposal/điểm/xếp hạng. |
| Ghi chú | Ghi trước khi chọn nhãn nếu đang bật tự chuyển. Ví dụ “hai vật đáng kể”, “quá mờ”, “bị che”. Không bắt buộc ghi ở mọi crop. |
| Chưa muốn quyết ngay | **R / Đánh dấu xem lại**, rồi chuyển crop. Đây chỉ là cờ cá nhân, không phải nhãn thứ năm. |
| Tìm việc còn lại | **U / Chưa gán tiếp**, hoặc bộ lọc Chưa gán / Đánh dấu xem lại / uncertain. |
| Đi đến vị trí | Ô số cạnh mũi tên hoặc mở **Danh sách crop** ở thanh bên. Giữ nguyên thứ tự gói. |
| Sao lưu | **Tải bản sao tiến độ** cuối mỗi buổi. JSON chứa tiến độ của riêng bạn; không gửi người kia xem trước khi họ nộp. |
| Kết thúc | Đủ 198 hoặc 40 nhãn, rà và bỏ các cờ xem lại, rồi **Khóa & tải CSV**. Nhãn `uncertain` được giữ, không phải thay bằng nhãn chắc chắn để xuất. |

Phím tắt tạm ngừng khi bạn đang nhập tên/ghi chú hoặc mở hộp thoại. App chặn gán nếu ảnh chưa tải/không đọc được, không cho xuất CSV chính thức khi còn thiếu nhãn hay còn cờ xem lại.

**Tự lưu không thay bản sao:** dữ liệu trình duyệt có thể mất khi xóa cache, dùng chế độ ẩn danh hoặc đổi máy. App báo nếu không thể tự lưu; khi đó tải JSON thường xuyên. Các bản sao được kiểm đúng người, chế độ và gói ảnh khi nhập.

## 5. Rà soát, khóa và nộp

1. Mỗi người tự rà tất cả crop đã **đánh dấu xem lại**. Gỡ cờ khi đã cân nhắc xong; nếu vẫn thiếu căn cứ thì giữ `uncertain`.
2. Xem lại bộ lọc **uncertain** để kiểm việc chọn nhãn đó có chủ ý, không phải vì nhấn nhầm. Không đổi chỉ để giảm tỷ lệ uncertain.
3. Kiểm số nhãn: **198/198 cho Triệu**, **40/40 cho Trí**. App chỉ mở nút xuất khi đủ và không còn cờ xem lại.
4. Bấm **Khóa & tải CSV** và xác nhận. Phiên chuyển sang chỉ đọc. Sau đó bấm **Tải phiếu nộp**; phiếu ghi tên người, mức tiếp xúc, fingerprint gói và SHA-256 của CSV.
5. Gửi riêng hai file của mình cho người tổng hợp. Triệu có thể đưa file vào chat này để kiểm cấu trúc; không cần đưa CSV của mình cho Trí xem trước khi Trí khóa 40 nhãn.
6. Người tổng hợp kiểm cả hai CSV: đúng ID, không trùng/thiếu, đúng bốn nhãn, tên người gán và hash; lưu bản nhận nguyên byte, ghi thời điểm và commit/hash. **Nút khóa trong app là khóa phiên local, chưa thay việc nhóm lưu và khóa bản đã nhận.**
7. Nếu phát hiện lỗi nhập liệu sau nộp, ghi vấn đề vào một bản đính chính riêng để nhóm quyết định; không ghi đè CSV đã khóa hoặc sửa nhãn theo outcome N.

CSV dùng đúng các cột `crop_id,label,note,labeler`, UTF-8 **không BOM**, tương thích các script hiện có. Không cần mở Excel để đổi mã hóa hoặc sửa định dạng trước nộp.

## 6. Sau khi hai bộ nhãn được khóa

Phần này do người tổng hợp thực hiện, không yêu cầu bạn bấm trong app:

1. Kiểm file và ghi nhận mức tiếp xúc của từng người; không tự gọi là mù hoàn toàn nếu không có căn cứ. Việc AI từng đọc artifact PΔ phải ghi riêng với việc người gán nhãn thực sự đã xem gì.
2. Chạy tổng hợp O0 đúng một lần với hai CSV và selection PΔ đã khóa: coverage, chất lượng selector và đồng thuận 40 crop. Giữ các nhãn độc lập gốc để đo đồng thuận; không bàn cho giống nhau rồi tính κ.
3. Dựng/khóa oracle manifest từ nhãn chính của Triệu theo v3: Q_ok/Q_change/Q_same, O-top1/O-true, coverage /40 và /37.
4. Mới mở bước chấm N trên artifact đã có, áp F đã khóa cho C6/P+F. Không chạy lại mô hình để chọn số đẹp.
5. Trí chạy O1 theo manifest đã khóa trong phạm vi được duyệt; báo O1 là can thiệp chẩn đoán có thông tin đúng, không phải phương pháp tự động zero-shot.

## 7. Những gì đã chuẩn bị và phạm vi kiểm

- Gói nguồn do Triệu cung cấp: `p_delta_label_package_20261203_1651.zip`, SHA-256 `d849503ab982ff901441fe7e17ec08dceb20ad72c802241a7110a9533246d8fa`.
- Đủ 198 item, 594 ảnh, 40 item đối chiếu; ID/thứ tự/subset khớp quy tắc của exporter gốc. Không có blind key trong gói. Ảnh được chép nguyên byte; không cắt lại, tăng nét hay đổi khung.
- App chỉ dùng manifest công khai và ảnh. Không đọc GT, candidates, selection, blind key hoặc artifact N. Không có API bên ngoài; không gửi ảnh hay nhãn ra mạng.
- Mã app và kế hoạch có nhãn AI. Không có nhãn nghiên cứu nào do AI tạo.
- Kết quả kiểm phần mềm được ghi riêng ở `KIEM_TRA_APP.md`; dữ liệu kiểm thử giao diện không được dùng làm nhãn nghiên cứu và không nằm trong gói gửi Trí.

**Nguồn quy tắc:** hướng dẫn trong ZIP; [exporter gốc](https://github.com/minhtridaoo/zero-shot-counting/blob/e3c2831/experiments/p_delta/export_blind_crops.py); [bộ tổng hợp nhãn](https://github.com/minhtridaoo/zero-shot-counting/blob/e3c2831/experiments/p_delta/summarize_human_eval.py); [kế hoạch O → N v3](https://github.com/minhtridaoo/zero-shot-counting/blob/e3c2831/reports/HUONG_THU_N_NEGATIVE_V3_20261205.md).
