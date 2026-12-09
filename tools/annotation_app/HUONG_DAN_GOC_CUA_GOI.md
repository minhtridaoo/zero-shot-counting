# Hướng dẫn gán nhãn crop (bước 1 PΔ)

1. Giải nén gói, mở `label_tool.html` bằng Chrome/Edge. Gõ tên người gán ở ô trên cùng.
2. Mỗi crop có 3 hình: **ô cắt đúng như mô hình thấy** (phóng to), **vùng quanh khung** (khung đỏ), **cả ảnh** (khung đỏ).
   Câu hỏi: *ô cắt này có dùng làm MẪU cho tên lớp ghi bên trên được không?*
3. Chọn 1 trong 4 nhãn (phím tắt 1–4, ←/→ để chuyển crop):
   - `single_target` (1): một vật đích rõ ràng, phần lớn ô là vật đó. Vật bị cắt một phần nhưng vẫn nhận rõ thì vẫn tính.
   - `wrong_class` (2): vật thuộc loại khác, hoặc không có vật đích rõ ràng (nền, mảnh vụn).
   - `multi_object` (3): có nhiều vật đáng kể trong ô (nhiều vật đích dính nhau, hoặc vật đích + vật khác lớn). Không coi là sai loại.
   - `uncertain` (4): ảnh quá nhỏ/mờ, không đủ căn cứ.
4. Tiến độ tự lưu trong trình duyệt. Xong thì bấm **Tải labels.csv** và gửi file đó (không sửa tay sau khi nộp).
5. **Không mở** `blind_key.json`, `candidates.jsonl` hay kết quả bước 0 trước khi nộp nhãn.
6. Người gán thứ hai (đo đồng thuận): mở `label_tool.html?subset=1` để chỉ gán 40 crop đã định sẵn.
