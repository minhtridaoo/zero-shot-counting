# Bắt đầu phiên mới — trạng thái CS331

*Gọn lại ngày 04/12/2026: file này chỉ giữ trạng thái hiện tại. Toàn bộ các mục cập nhật cũ (10/11 → 04/12) nằm nguyên văn ở [quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md](<quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md>).*

## Đang ở đâu (06/12/2026)

- **Đồ án chính đã xong:** kết quả P+F đã khóa, test đã chạy một lần ([KET_QUA_TEST_CUOI_20261111.md](reports/KET_QUA_TEST_CUOI_20261111.md)). Báo cáo `final/report/main.pdf` (22 trang), slide `final/slides/main.pdf` (47 trang, bản Trí sửa 01/12), cẩm nang [CAM_NANG_ON_TAP_CHI_TIET.md](reports/CAM_NANG_ON_TAP_CHI_TIET.md). Buổi 02/12 chưa tới lượt nhóm thuyết trình.
- **PΔ (hướng của Triệu, 02–04/12) đã chạy xong, Mức A/B không đạt:** PΔ − P −1.65 nhưng PΔ − P-gate +0.02 [−0.08; +0.12]. Lợi ích chỉ do tắt lượt 2 ([P_DELTA_DEV_KET_QUA_20261204.md](reports/P_DELTA_DEV_KET_QUA_20261204.md)). Bước 4 (phân xử tranh chấp): đánh đổi ([XY_TRANH_CHAP_DEV_KET_QUA_20261203.md](reports/XY_TRANH_CHAP_DEV_KET_QUA_20261203.md)).
- **Hướng mới: O → N, Trí đã chốt bản 3 của Triệu (06/12).** Họ N (N0-img, N0-rand, N+, N±) luôn chạy đủ, so sánh chính **N± − N0-img**. O1 (mẫu đúng do người xác nhận) chỉ là chẩn đoán. N không cần nhãn nên chạy được trước O1. **Chưa khóa, chưa viết code, chưa chạy gì.**
  - Đề xuất bản 3: [reports/HUONG_THU_N_NEGATIVE_V3_20261205.md](reports/HUONG_THU_N_NEGATIVE_V3_20261205.md)
  - Kế hoạch triển khai: [reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md](reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md)
  - Roadmap + bảng tiến độ live: [roadmap/ROADMAP_HUONG_N_20261204.md](roadmap/ROADMAP_HUONG_N_20261204.md)
  - Bản gốc 04/12 và bản 2 (có cổng G1, đã bỏ) chỉ còn để tra lịch sử.
- **Sửa diễn giải PΔ:** câu "PΔ và P-gate bằng nhau 50/60 query" phóng đại, vì 36 query trong đó cả hai cùng bỏ lượt 2. Trên 24 query thật sự chạy lượt 2, chỉ **14/24** bằng nhau. Slide dùng số 14/24.

## Việc ngay tiếp theo

1. **Trí + Triệu** tick checklist §11 bản 3. Đề xuất mặc định ở mục 3 của kế hoạch triển khai.
2. **Triệu** ghi mức tiếp xúc trước khi gán nhãn. `blind_key.json` đã nằm trên Git từ 03/12 (commit `c45e862`).
3. **Trí** gửi `p_delta_label_package_20261203_1651.zip` cho Triệu (zip không có trên Git; trên máy Trí ở `.claude/worktrees/kind-chaplygin-249b83/HANDOFF/`). Triệu gán 198 crop, Trí gán 40 (`?subset=1`).
4. **Trí cho phép → assistant** viết `experiments/n_negative/`, dựng `negative_names_v3.json`, khóa sha256 (S2, S0). Tự kiểm dữ liệu giả cần Trí đồng ý.
5. Khóa xong → Trí chạy họ N trên Kaggle 2×T4 (S5). Có nhãn → O0 → O1 (S3, S4).
6. Slide: thêm slide dự phòng PΔ + bước 4 (đã đủ số). Chưa chốt vị trí slide và câu ghi công.

## Quy tắc cần nhớ

- Assistant hỏi Trí trước khi chạy evaluator/model/thực nghiệm. Đọc file, viết code/tài liệu thì làm luôn.
- Bước nào nạp mô hình (CLIP, CountGD++) thì chạy **Kaggle T4 / 2×T4**. Máy cá nhân chỉ làm việc nhẹ.
- **Không sửa** dữ liệu đã khóa (`p4_unseen_v1`, `dev_test_v2`), freeze, prediction gốc, file `.py` đã ghi hash (kể cả `experiments/p_delta/`). Muốn đổi thiết kế thì viết bản mới và khóa lại.
- Test chỉ chạy **một lần**, đã chạy. Không dùng test hay `p4_unseen_v1` để chỉnh tham số.
- Sau mỗi lượt làm việc: sửa bảng tiến độ (roadmap / kế hoạch đang chạy), thêm mục WORKLOG (trên cùng), cập nhật file này, commit.

## Câu mở phiên mới

> Tiếp tục CS331 tại D:\MINHTRIHOCCODE\HOCKI5\CS331. Đọc AGENTS.md, BAT_DAU_SESSION_MOI.md và mục mới nhất của WORKLOG.md; kiểm Git (remote zero-shot-counting) rồi làm tiếp việc đầu tiên chưa xong.
