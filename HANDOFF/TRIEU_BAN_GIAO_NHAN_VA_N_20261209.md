# Triệu bàn giao 198 nhãn, phiếu nộp và ZIP N

**09/12/2026 · AI hỗ trợ:** Codex chuẩn bị file và lệnh Git; Triệu tự commit/push. Không ký xác nhận hay phê duyệt thay hai người gán.

## File được thêm

1. `results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv` — 198 nhãn do Triệu tự gán.
2. Cùng thư mục: `phieu_nop_TRIEU.json` — phiếu gốc do app xuất.
3. `results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_artifacts/private_n_artifacts.zip` — ZIP N nguyên byte, kèm hai bản ghi nguồn, README và bản kiểm tính toàn vẹn.

| File gốc | SHA-256 |
|---|---|
| CSV Triệu | `1c832b7e46639fa7a209f6420c9faae1848e289aa5586ededc472d73671d43b8` |
| Phiếu nộp Triệu | `272c5f7d31add2c4a0d7ee42f2125a5d0ed87118fe84eeb8a768193c96a1e6df` |
| ZIP N | `a4e0f1120ee34261e2a45bf9f3b10cad7712ab3c28158a92c6347e0f1df30b81` |

CSV có 198 ID duy nhất, đúng manifest và bốn nhãn; hash CSV/phiếu khớp cam kết đã có `reports/TRIEU_LABEL_COMMITMENT_20261208.json`. Không sửa file cam kết 08/12: đó là bản ghi tại thời điểm nhãn còn giữ riêng. Không đổi mã hóa, xuống dòng, thứ tự hay nội dung nhãn.

ZIP đã kiểm CRC và hash đủ 258 file trong `FILES.json`. Phần kiểm này không chấm hiệu quả hoặc chất lượng ngữ nghĩa của nhãn người dùng.

## Tình trạng 40 nhãn Trí

`labels_subset.csv` đã được commit tại `20504e6`, SHA-256 `f295cbd04156632734ee9e2b31b1f4b0026b8e9bbbfc46cfd752baea234689c4`. Bản ghi tiếp xúc qua chat nằm tại `24cdbfb`; tại lúc kiểm 09/12, main `d2ac5cc` chưa có commit này.

Lần bàn giao này không chép/sửa nhãn của Trí và không giả làm phiếu app. Trí cần đưa bản ghi qua chat vào main. Theo bản ghi, Trí có tiếp xúc với candidates/selection, output PΔ chi tiết, output N; không mô tả 40 nhãn là mù. Thông tin Trí đã xem output N nào/thời điểm cụ thể chưa được xác minh thêm trong phiên bàn giao này.

## Chưa thực hiện

- Chưa tổng hợp O0, chưa tính κ/đồng thuận.
- Chưa dựng hoặc khóa oracle manifest.
- Chưa chấm N hoặc tính MAE/CI; chưa giải nén ZIP vào các thư mục run để chấm.
- Chưa chạy O1, không chạy lại suy luận N.

Các bước đó chỉ thực hiện khi có yêu cầu tiếp theo. Nhãn/cấu hình không được chỉnh theo outcome. Xem [README artifact](../results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_artifacts/README.md) để phân biệt trạng thái bàn giao hiện tại với bản ghi lịch sử của lần chạy.
