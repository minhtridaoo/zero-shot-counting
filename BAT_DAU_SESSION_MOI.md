# Bắt đầu phiên mới — trạng thái CS331

*Gọn lại ngày 04/12/2026: file này chỉ giữ trạng thái hiện tại. Toàn bộ các mục cập nhật cũ (10/11 → 04/12) nằm nguyên văn ở [quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md](<quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md>).*

## Đang ở đâu (04/12/2026)

- **Đồ án chính đã xong:** kết quả P+F đã khóa, test đã chạy một lần ([KET_QUA_TEST_CUOI_20261111.md](reports/KET_QUA_TEST_CUOI_20261111.md)). Báo cáo `final/report/main.pdf` (22 trang), slide `final/slides/main.pdf` (47 trang, bản Trí sửa 01/12), cẩm nang [CAM_NANG_ON_TAP_CHI_TIET.md](reports/CAM_NANG_ON_TAP_CHI_TIET.md). Buổi 02/12 chưa tới lượt nhóm thuyết trình.
- **PΔ (hướng của Triệu, 02–04/12) đã chạy xong, Mức A/B không đạt:** PΔ − P −1.65 nhưng PΔ − P-gate +0.02 [−0.08; +0.12]. Lợi ích chỉ do tắt lượt 2 ([P_DELTA_DEV_KET_QUA_20261204.md](reports/P_DELTA_DEV_KET_QUA_20261204.md)). Bước 4 (phân xử tranh chấp): đánh đổi ([XY_TRANH_CHAP_DEV_KET_QUA_20261203.md](reports/XY_TRANH_CHAP_DEV_KET_QUA_20261203.md)).
- **Hướng mới (04/12): O → N.** Triệu đề xuất dùng negative prompting gốc của CountGD++. Bản sửa 2 đặt phép kiểm "mẫu đúng có giúp lượt 2 không" (O1) làm cổng trước N±, và thêm đối chứng N0-rand vì dev có cấu trúc 2 có mặt + 1 vắng mặt mỗi ảnh. **Chưa khóa, chưa chạy gì.**
  - Đề xuất bản 2: [reports/HUONG_THU_N_NEGATIVE_V2_20261204.md](reports/HUONG_THU_N_NEGATIVE_V2_20261204.md)
  - Roadmap + bảng tiến độ live: [roadmap/ROADMAP_HUONG_N_20261204.md](roadmap/ROADMAP_HUONG_N_20261204.md)
  - Bản gốc Triệu: [reports/TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md](reports/TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md)

## Việc ngay tiếp theo

1. **Trí** đọc checklist §9 của đề xuất bản 2, duyệt hoặc sửa. Sau đó assistant khóa sha256 (S0).
2. **Triệu** gán 198 crop, **Trí** gán 40 (`?subset=1`) trong `HANDOFF/p_delta_label_package_20261203_1651.zip` (S1). Hướng dẫn: [experiments/p_delta/README.md](experiments/p_delta/README.md), mục Bước 1. Không mở `blind_key.json` hay kết quả bước 0 / bước 3 trước khi nộp nhãn.
3. Song song với S1: assistant viết code `experiments/n_negative/` khi Trí cho phép (S2).
4. Có nhãn → assistant tổng hợp **một lần** với `--selection results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl` (S3) → Trí duyệt chạy O1 trên Kaggle (S4).
5. Slide: thêm slide dự phòng PΔ + bước 4 (đã đủ số); slide "Vì sao P chưa đóng góp" chờ S3/S4. Chưa chốt vị trí slide và câu ghi công PΔ.

## Quy tắc cần nhớ

- Assistant hỏi Trí trước khi chạy evaluator/model/thực nghiệm. Đọc file, viết code/tài liệu thì làm luôn.
- Bước nào nạp mô hình (CLIP, CountGD++) thì chạy **Kaggle T4 / 2×T4**. Máy cá nhân chỉ làm việc nhẹ.
- **Không sửa** dữ liệu đã khóa (`p4_unseen_v1`, `dev_test_v2`), freeze, prediction gốc, file `.py` đã ghi hash (kể cả `experiments/p_delta/`). Muốn đổi thiết kế thì viết bản mới và khóa lại.
- Test chỉ chạy **một lần**, đã chạy. Không dùng test hay `p4_unseen_v1` để chỉnh tham số.
- Sau mỗi lượt làm việc: sửa bảng tiến độ (roadmap / kế hoạch đang chạy), thêm mục WORKLOG (trên cùng), cập nhật file này, commit.

## Câu mở phiên mới

> Tiếp tục CS331 tại D:\MINHTRIHOCCODE\HOCKI5\CS331. Đọc AGENTS.md, BAT_DAU_SESSION_MOI.md và mục mới nhất của WORKLOG.md; kiểm Git (remote zero-shot-counting) rồi làm tiếp việc đầu tiên chưa xong.
