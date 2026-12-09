# Bắt đầu phiên mới — trạng thái CS331

**Cập nhật 09/12 — bàn giao file, chưa tổng hợp/chấm:** Đã thêm 198 nhãn Triệu + phiếu nộp nguyên byte, khớp cam kết 08/12; ZIP artifact N cùng bản ghi nguồn tại `results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_artifacts/` đã kiểm CRC/hash. Xem [bàn giao](HANDOFF/TRIEU_BAN_GIAO_NHAN_VA_N_20261209.md). **Chưa chạy O0, chưa chấm N, chưa dựng oracle manifest, O1 chưa chạy.** 40 nhãn Trí đã có; cần hợp nhất bản ghi tiếp xúc qua chat `24cdbfb` nếu chưa vào main và ghi rõ đánh giá của Trí có tiếp xúc. Các bước tổng hợp/chấm chờ yêu cầu tiếp theo.



**Cập nhật 09/12 — Trí đã nộp 40 nhãn đối chiếu:** `results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels_subset.csv` (40/40 đúng tập cố định, 4 nhãn hợp lệ, sha256 `f295cbd04156…`). **Việc kế tiếp:** (1) Trí tải `phieu_nop_TRI.json` từ app (nút **Tải phiếu nộp**) và commit cạnh CSV; (2) Triệu đưa `labels.csv` + `phieu_nop_TRIEU.json` (hash phải khớp `reports/TRIEU_LABEL_COMMITMENT_20261208.json`) và zip kết quả N vào repo; (3) assistant tổng hợp O0 một lần → khóa manifest O → chấm N; (4) Trí chạy Kaggle `MODE="o1"`.

**Cập nhật 08/12 — Trí gán 40 crop đối chiếu:** Triệu đã tự gán/khóa local 198 nhãn; CSV và phiếu nộp khớp hash, giữ riêng để không ảnh hưởng nhãn độc lập của Trí. Mở [bàn giao 40 crop](HANDOFF/TRI_GAN_40_CROP_APP_20261208.md) và [mini app](tools/annotation_app/README.md). N đã chạy private 07/12, chưa chấm/công bố outcome; O1 chưa chạy. Bước tiếp: Trí khai tiếp xúc, gán 40 crop, nộp `labels_subset.csv` + `phieu_nop_TRI.json`; khóa cả hai bộ rồi tổng hợp O0 và chấm N. Thay đổi thứ tự chạy N trước lúc nộp nhãn được ghi rõ trong handoff.



*Gọn lại ngày 04/12/2026: file này chỉ giữ trạng thái hiện tại. Toàn bộ các mục cập nhật cũ (10/11 → 04/12) nằm nguyên văn ở [quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md](<quá khứ/2026-12-04_don_dep/BAT_DAU_SESSION_MOI_truoc_20261204.md>).*

## Đang ở đâu (06/12/2026)

- **Đồ án chính đã xong:** kết quả P+F đã khóa, test đã chạy một lần ([KET_QUA_TEST_CUOI_20261111.md](reports/KET_QUA_TEST_CUOI_20261111.md)). Báo cáo `final/report/main.pdf` (22 trang), slide `final/slides/main.pdf` (47 trang, bản Trí sửa 01/12), cẩm nang [CAM_NANG_ON_TAP_CHI_TIET.md](reports/CAM_NANG_ON_TAP_CHI_TIET.md). Buổi 02/12 chưa tới lượt nhóm thuyết trình.
- **PΔ (hướng của Triệu, 02–04/12) đã chạy xong, Mức A/B không đạt:** PΔ − P −1.65 nhưng PΔ − P-gate +0.02 [−0.08; +0.12]. Lợi ích chỉ do tắt lượt 2 ([P_DELTA_DEV_KET_QUA_20261204.md](reports/P_DELTA_DEV_KET_QUA_20261204.md)). Bước 4 (phân xử tranh chấp): đánh đổi ([XY_TRANH_CHAP_DEV_KET_QUA_20261203.md](reports/XY_TRANH_CHAP_DEV_KET_QUA_20261203.md)).
- **Hướng mới: O → N, Trí đã chốt bản 3 của Triệu (06/12). Code đã viết và khóa (06/12 tối), chưa chạy GPU.** Họ N (N0-img, N0-rand, N+, N±) luôn chạy đủ, so sánh chính **N± − N0-img**. O1 chỉ là chẩn đoán. N không cần nhãn nên chạy được trước O1.
  - Đề xuất bản 3: [reports/HUONG_THU_N_NEGATIVE_V3_20261205.md](reports/HUONG_THU_N_NEGATIVE_V3_20261205.md)
  - Kế hoạch triển khai: [reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md](reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md)
  - **Runbook từng bước:** [experiments/n_negative/README.md](experiments/n_negative/README.md)
  - Roadmap + bảng tiến độ live: [roadmap/ROADMAP_HUONG_N_20261204.md](roadmap/ROADMAP_HUONG_N_20261204.md)
  - Khóa: `experiments/n_negative/PROTOCOL_LOCK.json`, commit `c0a55b7`. Tự kiểm dữ liệu giả `selftest_fake.py`: PASS.
- **Sửa diễn giải PΔ:** câu "PΔ và P-gate bằng nhau 50/60 query" phóng đại, vì 36 query trong đó cả hai cùng bỏ lượt 2. Trên 24 query thật sự chạy lượt 2, chỉ **14/24** bằng nhau. Slide dùng số 14/24.

## Việc ngay tiếp theo

1. **Trí** push nhánh và merge PR bằng **merge commit** (không squash, không xóa nhánh).
2. **Triệu chạy N** (Trí nhờ 06/12), theo [HANDOFF/GIAO_VIEC_TRIEU_CHAY_N_20261206.md](HANDOFF/GIAO_VIEC_TRIEU_CHAY_N_20261206.md). Thứ tự: ghi mức tiếp xúc → gán 198 crop và nộp nhãn → **rồi mới** chạy N, vì người gán không được xem output N trước khi nộp. Chi tiết chạy: import `experiments/n_negative/kaggle_n_negative_dev.ipynb`, chọn GPU T4 x2 + Internet On, giữ `MODE = "n"` (`REPO_REF` đã điền `c0a55b7…`), Save & Run All. Tải `for_repo_<stamp>.zip` → gửi assistant hoặc giải nén vào `results/countgdpp/` rồi commit.
3. **Trí** gửi zip gán nhãn cho Triệu (trên máy Trí ở `.claude/worktrees/kind-chaplygin-249b83/HANDOFF/`). **Triệu** ghi mức tiếp xúc với `blind_key.json`, rồi gán 198 crop; Trí gán 40 crop.
4. **Trí làm O1 tối 06/12:** gán 40 crop; có nhãn → assistant chạy `summarize_human_eval.py` (một lần) + `make_oracle_manifest.py` → commit → Trí chạy Kaggle `MODE = "o1"`.
5. Có kết quả → assistant viết báo cáo + slide dự phòng; Triệu rà. Trí/Triệu vẫn cần tick checklist §11 bản 3.

## Quy tắc cần nhớ

- Assistant hỏi Trí trước khi chạy evaluator/model/thực nghiệm. Đọc file, viết code/tài liệu thì làm luôn.
- Bước nào nạp mô hình (CLIP, CountGD++) thì chạy **Kaggle T4 / 2×T4**. Máy cá nhân chỉ làm việc nhẹ.
- **Không sửa** dữ liệu đã khóa (`p4_unseen_v1`, `dev_test_v2`), freeze, prediction gốc, file `.py` đã ghi hash (kể cả `experiments/p_delta/`). Muốn đổi thiết kế thì viết bản mới và khóa lại.
- Test chỉ chạy **một lần**, đã chạy. Không dùng test hay `p4_unseen_v1` để chỉnh tham số.
- Sau mỗi lượt làm việc: sửa bảng tiến độ (roadmap / kế hoạch đang chạy), thêm mục WORKLOG (trên cùng), cập nhật file này, commit.

## Câu mở phiên mới

> Tiếp tục CS331 tại D:\MINHTRIHOCCODE\HOCKI5\CS331. Đọc AGENTS.md, BAT_DAU_SESSION_MOI.md và mục mới nhất của WORKLOG.md; kiểm Git (remote zero-shot-counting) rồi làm tiếp việc đầu tiên chưa xong.
