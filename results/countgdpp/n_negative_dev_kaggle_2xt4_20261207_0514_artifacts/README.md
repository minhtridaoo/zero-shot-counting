# Artifact N — suy luận 07/12, bàn giao 09/12/2026

**AI hỗ trợ:** Codex chuẩn bị bàn giao theo yêu cầu Triệu. Phiên này chỉ kiểm tính toàn vẹn file; **không chạy O0, không chấm N, không chạy lại mô hình**.

## Nội dung

| File | Vai trò |
|---|---|
| `private_n_artifacts.zip` | ZIP nguyên byte tải từ job Kaggle, 10.771.564 byte; chưa giải nén trong phiên bàn giao |
| `TECHNICAL_COMPLETION_20261207.json` | Bản ghi kiểm kỹ thuật ngày 07/12, chép nguyên byte |
| `PRE_RUN_RECORD_20261206.json` | Bản ghi trước chạy ngày 06/12, chép nguyên byte |
| `HANDOFF_INTEGRITY_20261209.json` | Hash năm file gốc và kết quả kiểm bàn giao ngày 09/12 |

Tên `private_n_artifacts.zip` là tên gốc khi kết quả được giữ riêng trước gán nhãn. Khi được commit/push, ZIP trở thành file trong repo với quyền truy cập của repo. Các trường `NOT_STARTED` / `WITHHELD_PENDING_LABEL_LOCK` trong bản ghi cũ mô tả thời điểm chạy/kiểm cũ; không sửa lại các bản ghi gốc để thay lịch sử.

## Nguồn và phạm vi đã chạy

- Job: `dionotdumb/cs331-n-v3-private-20261206/1`, Kaggle 2×Tesla T4.
- Runner ghim `c0a55b796ea7cae1dccac7fe3adf8910f970dc85`; giữ file nguồn/giao thức đã khóa. Thay đổi lớp điều phối bên ngoài được ghi trong `PRE_RUN_RECORD_20261206.json`.
- Hoàn tất lúc 05:28:29 ngày 07/12/2026, giờ Việt Nam, theo bản ghi kỹ thuật.
- Hai shard, 20 ảnh / 60 query; các nhánh B0, B2, P, N0-img, N0-rand, N+, N±. Đây là phạm vi artifact theo kiểm kỹ thuật cũ, không phải kết quả hiệu quả.
- C6/P+F được áp F đã khóa ở bước chấm sau; không gọi ZIP này là bảng kết quả hoàn chỉnh của mọi đối chứng.

ZIP có `FILES.json` và 258 file được liệt kê, gồm hai thư mục run:

```text
n_negative_dev_kaggle_2xt4_20261207_0514_g0/
n_negative_dev_kaggle_2xt4_20261207_0514_g1/
```

Các thư mục này sẽ cần đặt đúng vị trí dưới `results/countgdpp/` khi người được giao thực hiện bước tổng hợp sau. Bàn giao hiện tại giữ ZIP, không tạo run mới và không gọi evaluator.

## Tính toàn vẹn

SHA-256 ZIP: `a4e0f1120ee34261e2a45bf9f3b10cad7712ab3c28158a92c6347e0f1df30b81`.

Kiểm 09/12: hash ZIP khớp bản ghi 07/12; CRC toàn ZIP đạt; byte size và SHA-256 của đủ 258 file khớp `FILES.json`. Không diễn giải prediction từng query, không tính MAE, CI hoặc đồng thuận khi kiểm bàn giao.

## Trạng thái nhãn và việc tiếp theo

198 nhãn của Triệu và phiếu nộp nằm tại `../p_delta_human_eval_dev_20261203_1651/labels.csv` và `phieu_nop_TRIEU.json`; giữ nguyên byte đã cam kết ngày 08/12. CSV 40 nhãn của Trí đã có trên main từ `20504e6`.

Bản ghi tiếp xúc của Trí là phiếu qua chat tại commit `24cdbfb`, không phải phiếu do app xuất. Theo bản ghi đó, Trí đã xem candidates/selection, output PΔ chi tiết và output N. Không gọi 40 nhãn này là đánh giá mù; cần đưa bản ghi vào main và giữ giới hạn này trong diễn giải. Chưa xác minh cụ thể output N nào Trí đã xem.

Suy luận N diễn ra trước khi nộp nhãn, với kết quả giữ riêng trong quá trình Triệu gán; thứ tự này khác bàn giao 06/12 và phải được nêu rõ. Không đổi nhãn theo outcome. Bước O0, khóa oracle manifest và chấm N chờ yêu cầu riêng; O1 chưa chạy.
