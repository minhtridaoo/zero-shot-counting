# Bắt đầu phiên mới — trạng thái CS331

**Cập nhật 04/12 (tiếp) — PΔ bước 3 xong: Mức A/B không đạt.** PΔ − P −1.65 nhưng PΔ − P-gate +0.02 [−0.08; +0.12]: lợi ích chỉ do tắt lượt 2; chọn mẫu nào gần như không đổi số đếm ([reports/P_DELTA_DEV_KET_QUA_20261204.md](reports/P_DELTA_DEV_KET_QUA_20261204.md)). **Việc kế tiếp:** (1) Triệu gán 198 crop, Trí gán 40 (để giải thích cơ chế); (2) tổng hợp nhãn với `--selection results/countgdpp/p_delta_step0_dev_20261204_0020/selection.jsonl`, rồi chấm A3 vào thư mục `_eval_A3` mới; (3) soạn slide dự phòng PΔ + bước 4. Bảng tiến độ live: `reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md`.

**Cập nhật 04/12 — bước 0 PΔ xong: `RUN_STAGE2`** (`results/countgdpp/p_delta_step0_dev_20261204_0020/summary.json`; PΔ = P 4/41, fallback 13/37, PΔ ≠ P-gate 19). **Việc kế tiếp:** (1) Trí duyệt bước 3 → push → Kaggle `MODE="stage2"`, `STEP0_DIR="results/countgdpp/p_delta_step0_dev_20261204_0020"`; (2) Triệu gán 198 crop, Trí gán 40 — không mở kết quả bước 0 trước khi nộp; (3) tổng hợp nhãn với `--selection` của bước 0. Bảng tiến độ live: `reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md`.

**Cập nhật 03/12 (tối) — PΔ đã triển khai, đang chờ người:** giao thức v2 + khai báo bước 4 **đã khóa** (`experiments/p_delta/PROTOCOL_LOCK.json`); code + notebook Kaggle 2×T4 ở `experiments/p_delta/` (runbook `README.md`); checklist và bảng tiến độ live ở [reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md](reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md). Bước 4 đã chạy: **đánh đổi** ([kết quả](reports/XY_TRANH_CHAP_DEV_KET_QUA_20261203.md)). **Việc kế tiếp:** (1) push nhánh rồi chạy notebook `MODE="step0"` trên Kaggle; (2) Triệu gán 198 crop trong `HANDOFF/p_delta_label_package_20261203_1651.zip`, Trí gán 40 (`?subset=1`); (3) tổng hợp nhãn sau bước 0; (4) bước 3 chỉ khi `RUN_STAGE2` và Trí duyệt.

**Cập nhật 03/12 — hướng bổ sung sau buổi 02/12 (chưa tới lượt thuyết trình):** đề xuất PΔ bản 2 [reports/HUONG_THU_P_DELTA_V2_20261203.md](reports/HUONG_THU_P_DELTA_V2_20261203.md) và kế hoạch [reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md](reports/KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md): (1) kiểm người 198 crop top-5 dev, (2) bước 0 mô phỏng bộ chọn PΔ (Kaggle 2×T4 cho phần CLIP), (3) PΔ lượt 2 trên Kaggle 2×T4 chỉ khi bước 0 cho chạy tiếp, (4) phân xử khung tranh chấp X/Y (CPU, chỉ đọc cache). **Việc kế tiếp:** Trí duyệt checklist cuối file kế hoạch; chưa chạy gì, v2 chưa khóa.

**Cập nhật 01/12 (tối) — slide dùng bản Trí sửa (47 trang), cẩm nang khớp theo:** `final/slides/main.pdf` 47 trang (38 trình bày + 9 dự phòng), `notes.pdf` 37 trang; bản web `final/slides/web_upload/main.tex`. Cẩm nang [reports/CAM_NANG_ON_TAP_CHI_TIET.md](reports/CAM_NANG_ON_TAP_CHI_TIET.md) (+ `.html`) đã đổi số trang theo bản này, bảng tra trang ở Mục 6. Đã sửa +4.69 (slide 35) và 0.48 (slide 43–44, báo cáo). **Việc còn:** thống nhất ai đề xuất nhánh P; tải bản web lên lại nếu cần; bảng đối chiếu phiếu chấm còn theo bản 48 trang. Mục 01/12 ngay dưới đây đã cũ (số trang 48).

**Cập nhật 01/12 — cẩm nang ôn tập chi tiết:** [reports/CAM_NANG_ON_TAP_CHI_TIET.md](reports/CAM_NANG_ON_TAP_CHI_TIET.md) (+ `.html`). Giải thích từng bước Vì sao → Là gì → Làm thế nào → số liệu từ đâu, số trang khớp slide 48 trang. Việc còn: sửa slide 37 (+4.69 là trên cả 300 ảnh) và dự phòng 47 (0.48); thống nhất ai đề xuất nhánh P.

**Cập nhật 25/11 (tối, Claude) — slide bản 3 theo phiếu chấm, ở nhánh `claude/slide-rubric-20261125` (worktree Claude), CHƯA về checkout chính:**
- Slide `final/slides/main.pdf` 48 trang (39 trình bày + 9 dự phòng), notes 34 trang, khoảng 23:50. Đối chiếu phiếu: [reports/DOI_CHIEU_PHIEU_CHAM_SLIDE_20261125.md](reports/DOI_CHIEU_PHIEU_CHAM_SLIDE_20261125.md).
- Gốc sửa là commit `880e5fa`; checkout chính có 3 dòng đường dẫn web chưa commit (làm hỏng build) và đã xóa `main.pdf` — sao lưu ở `quá khứ/snapshots/2026-11-25_slide_truoc_sua_theo_prompt_claude/`.
- **Việc kế tiếp:** Trí xem PDF → quyết đưa nhánh về main (gộp ghi chú Codex chưa commit) → chạy thử demo GPU trên Kaggle → tập bấm giờ → nếu cần bản web thì xuất riêng, kiểm lại trên web.

**Recheck 25/11:** Chưa thấy sửa nội dung theo prompt. Repo chỉ đổi 3 dòng sang đường dẫn web, nhưng thư mục phụ thuộc tương ứng không có trong final/slides; main.pdf đang thiếu. Mirror vẫn bản cũ. Xem mục recheck đầu WORKLOG. Không tự sửa slide trong phiên kiểm.


**Rà slide theo phiếu chấm 25/11 (Codex):** Trí yêu cầu bỏ slide phân công; làm rõ B0/B2, P+F/C6, dataset, độ đo và bảng kết quả. Đã đối chiếu nguồn và soạn prompt cho Claude, chưa sửa slide. Bản mirror đang cũ hơn bản repo; chưa xác minh lưu bền trên web. Mục 6 là tiêu chí chất lượng toàn bộ slide; mục 7 là hỏi đáp. Xem mục rà nội dung trong WORKLOG.

**Đồng bộ Git 25/11:** Đưa bộ slide và demo mới từ worktree Claude về main. Demo GPU Kaggle chờ Trí thử; CPU PASS dưới đây là ghi nhận của phiên trước, không chạy lại trong phiên xuất bản. Báo cáo chi tiết chưa xác nhận đồng bộ theo slide mới. Tiếp: thử notebook Kaggle, hoàn thiện báo cáo.

**Cập nhật 25/11 (khuya) — demo chính là SUY LUẬN THẬT trên ảnh mới; đã kiểm trên CPU, bản GPU chờ Trí:**
- Code và hướng dẫn: [demo/live/README.md](demo/live/README.md). Notebook Kaggle: `demo/live/kaggle_live_demo.ipynb`.
- **Việc của Trí:**
  1. Import notebook vào Kaggle; bật GPU T4 + Internet; Run All.
  2. Gửi assistant dòng `CHECK:` của ô 6 và link + mật khẩu ở ô 7.
- Assistant sẽ chạy bài kiểm giao diện trên link đó.
- Kiểm chức năng trên CPU (http://127.0.0.1:7870): wrapper khớp `result.json`; giao diện 11/11 PASS.
- Demo xem lại (`demo/app_replay.py`, cổng 7860) chỉ là dự phòng.
- Chưa commit/push.

**Cập nhật 25/11 (tối) — slide đã sắp theo phiếu chấm và có demo; CHỜ TRÍ THỬ, chưa commit:**
- **Slide:** `final/slides/main.pdf` (46 trang, đúng thứ tự phiếu 1 → 7, mọi trang có số), `notes.pdf` (kịch bản nói có ghi người nói). Bảng đối chiếu: [reports/DOI_CHIEU_PHIEU_CHAM_SLIDE_20261125.md](reports/DOI_CHIEU_PHIEU_CHAM_SLIDE_20261125.md).
- **Demo:** http://127.0.0.1:7860 (đang chạy nền). Mở/dừng và kịch bản 90 giây: [demo/README.md](demo/README.md). Tự kiểm khớp `result.json`: PASS.
- Sửa ở **worktree** `kind-chaplygin-249b83`. Checkout gốc chưa có thay đổi này. Bản local trước khi sửa đã sao lưu trong `quá khứ/snapshots/2026-11-25_slide_local_truoc_sua_phieu_cham/`.
- **Chờ:**
  - Trí thử demo và xem slide;
  - Trí và Triệu chốt phân công mới (mục 3 của `PHAN_CONG_...md`);
  - Triệu đọc trang 20 (bảng khác biệt);
  - quay video demo dự phòng;
  - sau đó mới commit/push.

**Cập nhật 25/11 — rà slide theo phiếu chấm + plan demo Gradio:** xem [reports/KE_HOACH_DEMO_GRADIO_VA_RA_SLIDE_20261125.md](reports/KE_HOACH_DEMO_GRADIO_VA_RA_SLIDE_20261125.md).
- Thứ tự trình bày phải đúng phiếu 1 → 7.
- Cần sửa slide: chuyển Phân công xuống cuối; RQ trước Minh họa; thêm slide "điểm khác biệt" (mục 3), tách dataset thành 2 slide, slide độ đo riêng, slide Demo; đổi tên mục 2 và mục 5 cho khớp phiếu.
- Demo tầng A (xem lại output test, chạy CPU) là bắt buộc; tầng B (Kaggle chạy thật) là tùy chọn.
- **Chờ Trí:** duyệt plan + cho cài `gradio`. Chưa sửa slide, chưa viết code demo.

**Cập nhật 24/11 (sau) — slide đã viết lại câu chữ và đổi thuật ngữ sang tiếng Anh (box, pseudo-exemplar, query, class, GT…):**
- Bỏ nhãn "Trình bày" ở chân trang; thêm **slide 3 "Phân công công việc"** (ai làm gì trong đồ án; Trí cần xác nhận phần của mình). Số các slide sau tăng 1.
- **Trí xem lại phần mình và biên dịch PDF.**
- Báo cáo vẫn dùng chữ tiếng Việt.
- Chi tiết trong WORKLOG.

**Cập nhật 24/11 — Triệu rà xong phần slide của mình:**
- Sửa 5 chỗ: "đàn dê" thành **đàn cừu** (mcac_171 có 80 cừu); chú thích N4 9/21 mẫu thuộc câu vắng mặt; bước "tính lại" ghi đúng cách làm; tiêu đề phân rã F; lời nói về thứ hạng C6.
- **Hỏi Trí:** nguồn của số 0,077 ở slide VĐ3.
- Trí biên dịch lại PDF. Chi tiết trong WORKLOG.

**Cập nhật 23/11 (tối) — Triệu sửa 3 lỗi diễn giải FSC-147 theo rà soát của Trí:** số đếm thiếu nhóm > 40 là 4.416 / 1.910; ≤ 40 vật chỉ "gần nhau"; nguyên nhân chỉ là "có thể"; 404 s là tổng bước chấm CLIP cho 3 nguồn. Đã sửa trong `final/report/main.tex`, `final/slides/main.tex` và các file `.md` (xem WORKLOG). **Cần Trí biên dịch lại PDF** (máy Triệu không có LaTeX). Trích dẫn PseCo/DAVE/VA-Count trong `refs.bib` đã đối chiếu, khớp.

**Cập nhật 23/11/2026 — bàn giao slide v2 lên GitHub:** Trí báo đã làm xong slide v2. Bộ hiện tại: `final/slides/main.tex`, `main.pdf`, `notes.pdf`; phân công ở `reports/PHAN_CONG_TRI_TRIEU_BAO_CAO_SLIDE.md`. Đã đồng bộ checkout chính với remote trước khi đưa tài liệu từ worktree Claude sang. **Báo cáo chi tiết (gồm `final/report/`) CHƯA đồng bộ theo slide v2.** Việc tiếp theo: sửa báo cáo theo slide v2, rà số liệu/trích dẫn/hình, điền thông tin bìa và chốt phần trình bày với Triệu. Phiên này chỉ đồng bộ Git và tài liệu, không chạy thực nghiệm hoặc duyệt chất lượng slide thay người dùng. Các ghi chú kiểm tra 20–22/11 bên dưới là lịch sử tại thời điểm đó.

**Rà khảo sát 22/11:** remote c2928ca đã có run Triệu 20261122_1618 (300 ảnh); số MAE/CI trong ảnh khớp result.json. Xem WORKLOG mới: cần sửa phạm vi số đếm thiếu, cách diễn giải nguyên nhân/thời gian, bổ sung version Kaggle và xác nhận Triệu. Chưa tái chạy evaluator; chưa merge checkout local.


**Đối chiếu remote 21/11:** main trên GitHub đã merge khảo sát tại ecb1905 (PR #1); nhánh khảo sát 5988c22, notebook ghim 4cd8909. Self-test PASS theo báo cáo Claude; phiên kiểm này không tái chạy. Tiếp: Trí duyệt + Triệu kiểm A trước khi Trí chạy Kaggle. Chưa pull/merge checkout local.


**Rà worktree Claude 20/11:** đã xác nhận bộ khảo sát tại .claude/worktrees/kind-chaplygin-249b83 (09201fa), hash mẫu/freeze khớp. Chưa chạy self-test hay model. Xem WORKLOG mới nhất: chuẩn bị kiểm scorer, push commit ghim, Triệu kiểm trước khi Trí chạy; báo cáo viết song song.


**Kiểm notebook 20/11:** chưa thấy FSC-147 survey trong checkout này; notebook FSCD-147 hiện có là benchmark cũ. Viết báo cáo ngay; trước khảo sát bổ sung cần xác nhận file ở checkout nào và đối chiếu ảnh/split FSC/FSCD để tránh chạy trùng. Xem WORKLOG 20/11. Chưa chạy thực nghiệm.

**Cập nhật 23/11 — đã có nháp báo cáo cuối + slide bằng LaTeX, và bảng phân công:**
- **Slide bản 2 (23/11, sau):** 30 slide nội dung, 5 phần, khoảng 24 phút; Trí khoảng 12 phút (S1–S9, S14–S16, S19–S20, S29–S31), Triệu khoảng 12 phút (S10–S13, S17–S18, S21–S28). Chi tiết và cách rút còn 20 / 15 phút: [reports/PHAN_CONG_TRI_TRIEU_BAO_CAO_SLIDE.md](reports/PHAN_CONG_TRI_TRIEU_BAO_CAO_SLIDE.md) (đề xuất, chờ Trí + Triệu chốt).
- **Báo cáo:** `final/report/main.pdf` (21 trang). **Slide:** `final/slides/main.pdf` (bản 2: 30 + 4 dự phòng); kịch bản nói `final/slides/notes.pdf`. Biên dịch: `latexmk -xelatex main.tex` trong từng thư mục.
- **Việc kế tiếp:**
  1. Hai bạn chốt phân công. **Thời lượng đã chốt: 20–25 phút** (Trí, 23/11), giữ bản 2.
  2. Điền các `[TODO]` đỏ (tên, MSSV, giảng viên, trường, ngày).
  3. Mỗi người rà phần mình theo bảng phân công; Triệu kiểm trích dẫn PseCo/DAVE/VA-Count.
  4. Chốt khai báo AI + bảng đóng góp; biên dịch lại; tập 2 lần (29–30/11); nộp 02/12.
- Không còn thí nghiệm nào phải chạy.

**Cập nhật 22/11 (khuya) — thử nghiệm sơ bộ hướng 1 ĐÃ CHẠY (dev, Triệu báo Trí đồng ý):**
- Kết quả: [reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md](reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md); run `results/countgdpp/xy_clip_assign_dev_20261122_1755/`.
- Gán khung theo CLIP **tách X/Y gần như hoàn toàn**: khung dùng chung 61,6% → 2,9%, FPR 0.
- Nhưng bước A **bỏ nhầm khoảng 30% khung đúng loại**, nên MAE câu có mặt không tốt hơn P+F (+1,88 [−0,03; +3,73]). Đọc theo khai báo: **đánh đổi**.
- **Đã đưa số vào:** bản chi tiết (mục mới 7.8 FSC-147, 7.9 thử nghiệm dev, kết luận "phạm vi áp dụng"), cẩm nang, kế hoạch slide (S15, S16, câu hỏi 19–20). Hướng tiếp: chỉ phân xử khung bị tranh chấp (chưa thử).
- **Còn:** xuất lại `.docx`/`.pdf`/`.html` (cần pandoc, máy Trí có); sửa câu "người thứ hai" và dòng khai báo AI (chờ Trí).

**Cập nhật 22/11 (tối) — khảo sát FSC-147 ĐÃ CHẠY và kiểm độc lập PASS:**
- Run `fsc147_survey_kaggle_t4_20261122_1618` (Triệu, một lần, 300/300); đầu ra ở `results/countgdpp/fsc147_survey_kaggle_t4_20261122_1618*`.
- **Chính B0 − B2: +0,55 [−3,00; +4,30], chưa thấy khác biệt rõ.**
- P+F kém hơn B2 (+4,69 [+2,25; +7,50]) và kém hơn B0, chủ yếu ở ảnh > 40 vật (bộ lọc gây đếm thiếu). C6 kém nhất.
- Báo cáo: [reports/TRIEU_FSC147_KHAO_SAT_20261122.md](reports/TRIEU_FSC147_KHAO_SAT_20261122.md). Đã điền vào cẩm nang mục 9 và slide S14 / câu hỏi 10 (chưa cập nhật bản `.html`).
- Log Kaggle xác nhận Kiểm A đạt (lệch lớn nhất 3.28e-07), commit ghim đúng, 0 lỗi.
- **Còn thiếu:** tên version Kaggle, cột "Triệu". Trí xem lại khi rảnh.
- **Việc kế tiếp:** Triệu commit + push; họp tối thống nhất cách đưa kết quả này vào báo cáo cuối (phạm vi áp dụng; sửa câu "C6 cần kiểm tiếp").

**Cập nhật 22/11 (chiều) — chuẩn bị khảo sát FSC-147 (đã chạy sau đó, xem khối trên):**
- **Đã xong:** pull `b7b9015`; bằng chứng kiểm A (`reports/TRIEU_FSC147_KHAO_SAT_20261122.md`, Triệu tự điền cột "Triệu"); nháp Related Work (`reports/RELATED_WORK_TRIEU_20261122.md`, 3 chỗ ⚠ đã kiểm xong); bộ kiểm độc lập `evaluation/check_fsc147_survey_independent.py` (self-test trên run MUCCA PASS).
- **Chưa chạy:** notebook khảo sát trên Kaggle. Triệu tự import và chạy một lần.
- **Việc kế tiếp:**
  1. Tải ZIP + log, chép vào `results/countgdpp/fsc147_survey_kaggle_t4_<stamp>*`, Triệu điền B/C.
  2. Assistant chạy: `python evaluation/check_fsc147_survey_independent.py --root . --run results/countgdpp/fsc147_survey_kaggle_t4_<stamp> --kaggle-meta results/countgdpp/fsc147_survey_kaggle_t4_<stamp>_kaggle_meta`.
  3. Điền cẩm nang mục 9 + slide S14.
  4. Commit + push.
- **Tối nay:** họp Trí + Triệu. Mang Q1–Q6 (mục 10 kế hoạch slide) cho Trí quyết.

**Cập nhật 22/11 — Triệu chạy thay Trí, chốt đồ án; chuẩn bị thuyết trình:**
- **Lời dặn của Trí (22/11):** hôm nay Trí không có thời gian. Trí đã báo trước Triệu: **Triệu chạy task của Trí thay Trí** và cố gắng làm hết trong ngày để chốt đồ án. **Tối nay** Trí và Triệu họp lên kế hoạch hành trang và nội dung trình bày với thầy.
- **Triệu bắt đầu ở:** [HANDOFF/TRIEU_NGAY_22_11_CHOT_DO_AN.md](HANDOFF/TRIEU_NGAY_22_11_CHOT_DO_AN.md). Thứ tự: pull → kiểm A → chạy Kaggle khảo sát FSC-147 → đọc cẩm nang → Related Work → kiểm B/C → cập nhật WORKLOG/BAT_DAU, push.
- **Tài liệu mới:**
  - [Cẩm nang đồ án](reports/CAM_NANG_DO_AN_CS331.md) (bản HTML có hình: `reports/CAM_NANG_DO_AN_CS331.html`);
  - [Kế hoạch slide và thuyết trình](reports/KE_HOACH_SLIDE_THUYET_TRINH.md): dàn 16 slide, kịch bản, 18 câu hỏi phản biện, hành trang, chương trình họp tối.
- **Thay đổi vai trò:** Triệu vừa kiểm A vừa chạy. Kiểm B/C cần assistant kiểm độc lập sau đó.
- **Chờ Trí quyết** (mục 10 kế hoạch slide): Q1 assistant dựng nháp `.pptx`; Q2 nháp báo cáo cuối; Q3 demo trực tiếp; Q4 kiểm H2; Q5 slide về dùng AI; Q6 gộp ghi chú chưa commit trên máy Trí.
- **Trạng thái thực:** khảo sát thật **chưa chạy** (tính đến lúc soạn); chưa có kết quả FSC-147; Related Work chưa có; chưa có file slide.

**Cập nhật 21/11 — chốt bàn giao khảo sát FSC-147 (không mở rộng thử nghiệm):**
- **Trạng thái Git (21/11):** `main` trên GitHub đã merge khảo sát tại `ecb1905` (PR #1, gộp nhánh `5988c22` và commit `3ac3a60` của Triệu). Notebook vẫn ghim `4cd89092c5160dc0dc79455adba42ff096a44664` (đã nằm trong `main`); việc merge không đổi commit chạy và không cần chạy lại self-test.
- **Trạng thái:** self-test dữ liệu giả PASS (20/11). Khảo sát thật **chưa chạy**, chưa có kết quả FSC-147 mới. Chưa tự chạy model.
- **Chờ:**
  - Trí duyệt chính thức [bản khai báo](https://github.com/minhtridaoo/zero-shot-counting/blob/main/experiments/fsc147_survey/KHAI_BAO_TRUOC_FSC147_20261120.md).
  - Triệu kiểm **phần A trong ngày 21/11, trước khi Trí chạy**, theo [hướng dẫn kiểm](https://github.com/minhtridaoo/zero-shot-counting/blob/main/experiments/fsc147_survey/HUONG_DAN_KIEM_TRIEU.md). Triệu báo từng mục Đạt / Không đạt / Chưa kiểm được; không ai đánh dấu thay Triệu.
- **Sau đó:** Trí chạy Kaggle theo [HUONG_DAN_CHAY_KAGGLE_TRI.md](https://github.com/minhtridaoo/zero-shot-counting/blob/main/experiments/fsc147_survey/HUONG_DAN_CHAY_KAGGLE_TRI.md) (22–23/11) → assistant tổng hợp + Triệu kiểm B/C → đóng 24/11.
- **Báo cáo cuối tiếp tục viết song song.**
- **Checkout local `D:\MINHTRIHOCCODE\HOCKI5\CS331`:** đang có ghi chú chưa commit trong `BAT_DAU_SESSION_MOI.md` và `WORKLOG.md` (phiên kiểm 20–21/11). Snapshot các ghi chú đó trước khi pull `main`, vì hai file này sẽ xung đột.

**Tiến độ 18/11/2026 (còn 14 ngày đến hạn nộp 02/12):**
- Thực nghiệm **đã xong hết** từ 11/11: dev, khóa cấu hình, test một lần (P+F MAE 5.82 so với B0 7.71). Không còn thí nghiệm bắt buộc nào.
- Đã có: bản chi tiết 22 trang (khung báo cáo cuối), bản tóm tắt gửi thầy 5 trang, 6 hình, các script hậu kiểm. Tất cả đã push lên GitHub (commit 406ba54, 15/11). Từ 15/11 đến 18/11 chưa có commit mới.
- **Còn thiếu:** (1) báo cáo cuối đúng mẫu nộp; (2) Related Work của Triệu (W7, hạn 20/11, chưa thấy trong repo); (3) slide; (4) demo trước/sau cải tiến.
- Chưa xác nhận được trong repo: Trí đã gửi bản tóm tắt cho thầy chưa, thầy góp ý gì.

**Cập nhật 20/11 — một khảo sát bổ sung FSC-147 test, 300 ảnh. Self-test dữ liệu giả PASS; nhánh đã push (21/11: đã merge vào `main`); khảo sát thật CHƯA chạy, chưa có kết quả FSC-147 mới:**
- **Phân công:** Trí chạy notebook Kaggle. Triệu kiểm thiết kế, mẫu và kết quả theo [HUONG_DAN_KIEM_TRIEU.md](experiments/fsc147_survey/HUONG_DAN_KIEM_TRIEU.md), và tiếp tục phần báo cáo được giao.
- Không tách FSC-147 / FSCD-147 (cùng ảnh, cùng split), không chạy lại benchmark 8,34.
- **Câu hỏi chính:** giữ hay bỏ lượt 2 tốt hơn trên mẫu này. So sánh chính B0 − B2; phụ P+F − B2, P+F − B0; C6 − B2+F chỉ mô tả.
- Tài liệu: [bản khai báo trước](experiments/fsc147_survey/KHAI_BAO_TRUOC_FSC147_20261120.md), có mục "thay đổi so với đề xuất của Triệu".
- Vị trí: `experiments/fsc147_survey/` trên `main` (sau PR #1) và nhánh `claude/kind-chaplygin-249b83`. Notebook ghim `4cd89092c5160dc0dc79455adba42ff096a44664`. Checkout local cần pull `main` mới thấy (xem cập nhật 21/11 ở trên).

**Luồng khảo sát (Trí chốt 20/11):**
1. Trí duyệt thiết kế.
2. ✅ Self-test dữ liệu giả **PASS** (20/11): số đếm, chỉ số của 5 cách, Δ 4 cặp, nhóm, CI, 5 ca từ chối đúng lý do. Không có lỗi phải sửa trong script chấm.
3. ✅ Ghim notebook vào commit chứa script đã kiểm.
4. ✅ Push nhánh lên GitHub, đã kiểm commit có trên remote.
5. Triệu kiểm phần A: thiết kế + danh sách 300 ảnh.
6. Trí gắn dữ liệu/checkpoint và chạy notebook Kaggle. Notebook chạy model → áp bộ lọc đã khóa → chấm 5 cách → xuất ZIP.
7. Trí tải ZIP, gửi assistant và Triệu.
8. Assistant tổng hợp. Triệu kiểm đủ ảnh, đúng cấu hình, tính lại điểm (phần B–C).
9. Đưa bảng kết quả, nhận xét và hạn chế vào báo cáo.
10. Đóng khảo sát ngày 24/11.

**Luồng hoàn thành đồ án (song song với khảo sát):**
1. Viết báo cáo từ kết quả MUCCA đã có, ngay bây giờ.
2. Bổ sung khảo sát FSC-147 nếu hoàn tất.
3. Chốt báo cáo.
4. Hoàn thiện slide và demo tĩnh.
5. Tập trình bày, chuẩn bị câu hỏi phản biện.
6. Rà bản nộp, nộp 02/12.

**Đang ở:** bước 5 của luồng khảo sát.
- Việc kế tiếp: **Trí** duyệt thiết kế chính thức; **Triệu** kiểm phần A (chưa kiểm mục nào).
- Sau đó Trí chạy Kaggle (22–23/11).
- Song song: **Trí + assistant** viết báo cáo cuối.

**Đợt đồng bộ Git 15/11:** báo cáo và kết quả hậu kiểm được đưa vào commit của phiên này. Việc tiếp theo: Trí đọc mục 4.1/7.6 bản chi tiết rồi gửi thầy; chưa chạy kiểm giả thuyết H2 hoặc thí nghiệm mới.

**Cập nhật 10/11/2026; 11/11: Triệu ghi duyệt pilot (W3), pilot đã đóng; Triệu kiểm xong 40 ảnh test (W4), khóa dữ liệu (W5), chạy dev trên Kaggle (W6).**

> **Trí đọc trước 16/11:** [reports/TRIEU_W6_DEV_D9_20261111.md](reports/TRIEU_W6_DEV_D9_20261111.md). D9 trên dev, **đã có cả T và P+T** (11/11): M = 5 ứng viên tau0.200+F (MAE 3.533 so với B0 6.283); M = 10 hòa tau0.180+F và tau0.200+F. T/P+T không đổi lựa chọn (P+T+F 3.78). Trí chọn và khóa cấu hình.

> **t37_1 đã chốt 11/11:** Trí chọn đánh `uncertain`, loại khỏi chấm (3 bút chì bị MUCCA gán `pens`); đã áp trước khi Triệu khóa. Trí cũng đã khóa ở máy mình nhưng chưa push: **khi pull sẽ xung đột `selection_meta.json`/`test/manifest.csv`; bản trên GitHub đã có quyết định này**. Xem [TRIEU_W4_KIEM_TEST_20261111.md](reports/TRIEU_W4_KIEM_TEST_20261111.md) mục 3.
- Kế hoạch đầy đủ: [roadmap/KE_HOACH_HOAN_THANH_20261110.md](roadmap/KE_HOACH_HOAN_THANH_20261110.md).
- Nhật ký: [WORKLOG.md](WORKLOG.md). Bản đồ thư mục: [README.md](README.md).
- Bản cũ của file này (nhiều lớp cập nhật chồng nhau): `quá khứ/2026-11-10_don_dep/BAT_DAU_SESSION_MOI_cu.md`.

**Đồng bộ Git 11/11:** đã gộp cc5510b với c572c04, giữ cả hai đóng góp. Pilot đã đóng; dev đã kiểm xong. Triệu tiếp W4/W5 và W6; hướng dẫn kiểm test: [HUONG_DAN_KIEM_V2](experiments/countgdpp/dev_test_v2/HUONG_DAN_KIEM_V2.md).

## Đang ở đâu

```
✅ [1] Chạy CountGD++    ✅ [2] Pilot tìm lỗi    ✅ [3] Cải tiến v1 (lọc + freeze)
✅ [4] Kiểm 10 ảnh mới    ✅ [5] N4 review khung   ✅ [6] Chốt nhánh P + T, D1–D10 (05/11)
✅ [7] Dữ liệu v2: dev + test đã kiểm, LOCKED 11/11 (Triệu W5; D11 GT MUCCA, D12 t37_1 uncertain)
✅ [8] Chạy dev trên Kaggle T4 (Triệu W6, Kiểm A/C 60/60) + chấm D9 (assistant)
✅ [9] KHÓA CẤU HÌNH 11/11: P(tau 0.20, M = 5)+F → `results/countgdpp/freeze_v2_20261111.json` (dev 3.53 so với B0 6.28)
✅ [10] TEST một lần (Triệu W8, 11/11): **P+F MAE 5.82 so với B0 7.71 (−1.88, CI [−3.66, −0.44])**; C6 4.63; B2 9.61. Kiểm độc lập khớp ([kết quả](reports/KET_QUA_TEST_CUOI_20261111.md))
✅ [10b] Gói hậu kiểm + bản tiến độ gửi thầy (11/11, assistant, CPU): khung trùng X/Y, khung đúng loại, thời gian, 6 hình
✅ [10c] Bản trình bày CHI TIẾT 19 trang (12/11): nền tảng, định nghĩa, phương pháp, giao thức, kết quả, phân tích, hạn chế
✅ [10d] Sửa theo góp ý của bạn đọc (15/11): T chỉ gỡ khoảng 1/5 tác hại lượt 2; −39% so với B2 chỉ là mô tả; mục 7.6 giải thích thứ hạng C6
⏳ [11a] Khảo sát bổ sung FSC-147 test, 300 ảnh: Trí chạy, Triệu kiểm. Self-test PASS + push 20/11; merge vào main 21/11 (ecb1905); chờ Trí duyệt + Triệu kiểm A → chạy 22–23/11; đóng 24/11. Chưa có kết quả mới
⏳ [11] Báo cáo cuối + slide + demo → nộp 02/12   ◀── ĐANG Ở ĐÂY (18/11: có khung 22 trang; chưa có báo cáo cuối, Related Work, slide, demo)
```

**Nhánh P** (CLIP kiểm mẫu trước lượt 2) đã có code và đã kiểm trên pilot; chưa thử thật vì dữ liệu chưa khóa. **Nhánh R** chỉ để dự phòng. Chi tiết ở mục 1b của file kế hoạch.

**Chẩn đoán sớm 11/11 (assistant, CPU, trên p4_unseen_v1 đã xem — không phải kết quả độc lập):** [reports/ASSISTANT_CHAN_DOAN_T_C6_20261111.md](reports/ASSISTANT_CHAN_DOAN_T_C6_20261111.md).
- **T** cải thiện rõ so với B2: −4.20 MAE, CI [−7.30, −1.63], 12 tốt hơn / 0 kém hơn. Nhưng T **chưa bằng B0**.
- **C6 = B0 + lọc, chọn lại ngưỡng** (kiểm chéo giữ 1 ảnh) **thắng B0 theo D9**: B0+S MAE 3.70 / có mặt 4.85 (B0: 6.77 / 5.70), CI [−7.37, −0.20]; B0+F chặn vắng mặt tốt nhất (1/10).
- Ngưỡng B0+S ≈ **0.34** thay cho mặc định 0.23, tức là nâng ngưỡng 1 lượt.
- Mọi cách đi qua lượt 2 đều thua B0 ở query có mặt. Kế hoạch W6 **không đổi** (C6 đã có trong D8); dev_test_v2 sẽ xác nhận.

**✅ Dev đã chốt nội dung (11/11):** Trí kiểm xong 20 ảnh / 60 query (20/20 absent_ok, 40 GT present: 30 khớp, 10 `needs_review`). Assistant chuyển 2 CSV từ ANSI sang UTF-8, bỏ cột trống Excel thêm, sửa ngày; kiểm nhất quán **ĐẠT** (prompt/class/GT = MUCCA, hash ảnh khớp, chỉ cột người kiểm thay đổi). Hash: `dev/inputs.jsonl` e0b420fc7585…, `dev/manifest.csv` 52d3f667bcd1…. Bản Excel gốc lưu ở `quá khứ/snapshots/2026-11-11_bang_dev_ansi_truoc_chuyen_ma/`.
- **D11 (Trí chốt 11/11): GT = số điểm MUCCA gốc.** Chỗ người kiểm đếm khác thì vẫn giữ `gt_count` MUCCA, ghi `needs_review` + số người đếm vào `uncertainty_note`; báo cáo thêm một bảng độ nhạy "nếu dùng số người đếm". Lớp absent nhìn thấy trong ảnh thì đổi sang ứng viên kế tiếp đầu tiên. **Lưu CSV bằng "CSV UTF-8"**, ngày dạng `2026-11-11`.
- **Triệu chạy W6 (dev trên T4) được ngay**, vì W6 chỉ dùng `dev/inputs.jsonl` (không có GT, không đụng test). Khóa chính thức `LOCKED` (W5) sau khi test 40 ảnh kiểm xong.

**Cập nhật 11/11 — kiểm bảng absent dev:** đã có 19 `absent_ok`, riêng `mcac_99/key holders` là `visible`, chưa có lớp thay được xác nhận; người/ngày kiểm còn trống. Tiếp: Trí điền GT present trong dev/manifest.csv và hoàn thiện absent trước khóa. Chưa xác nhận hoàn thành cả 20 ảnh.

Ảnh hỗ trợ kiểm GT dev: [mở danh sách 40 ảnh có điểm và số thứ tự](experiments/countgdpp/dev_test_v2/dev/gt_review_images/index.html). Đây là nhãn nguồn, không phải dự đoán hay xác nhận người.

**✅ 11/11 (tối) — dev v2 đã chấm theo D9** ([kết quả](reports/DEV_V2_D9_KET_QUA_20261111.md)):
- B0: MAE 6.28 / có mặt 8.25 / FPR 0.20.
- **P(tau 0.20, M = 5)+F: 3.53 / 5.05 / 0.05**, ứng viên D9.
- P(tau 0.18–0.22, M = 10)+F ≈ 3.62; B2+F 3.73; C6 (B0+F) 4.02.
- Ngưỡng chọn trên chính dev nên số lạc quan; các cách đứng đầu sát nhau, test sẽ quyết.
- **T / P+T đã có** (Triệu tính từ raw Kaggle; assistant kiểm lại khớp): T 8.55, P+T 8.25, P+T+F 3.78. **D9 không đổi**: P(tau 0.20, M = 5)+F.

**✅ Thực nghiệm đã xong (11/11).** Kết luận chính ([reports/KET_QUA_TEST_CUOI_20261111.md](reports/KET_QUA_TEST_CUOI_20261111.md)):
- Cải tiến được kiểm chứng trên test: P+F 5.82 so với B0 7.71.
- Lượt 2 tự chọn mẫu gây hại: B2 kém B0 có ý nghĩa.
- Thành phần hiệu quả là bộ lọc Fusion CountGD++ + CLIP: B2+F ≈ P+F; C6 4.63 tốt nhất, nhưng so với P+F chưa có ý nghĩa thống kê.
- Kết quả chính vẫn là P+F như đã khóa.

**✅ 11/11 (khuya) — gói gửi thầy đã xong** (hậu kiểm, không chạy model, không chọn lại cấu hình):
- **Bản tiến độ gửi thầy:** [reports/BAO_CAO_TIEN_DO_GUI_THAY_20261111.md](reports/BAO_CAO_TIEN_DO_GUI_THAY_20261111.md) + `.docx` + `.pdf` (5 trang). **Trí đọc, sửa tên Triệu đầy đủ rồi gửi (14/11).**
- **Phân tích:** [reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md](reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md).
  - Đổi X → Y: B0 64%, B2 71%, P+F 59%, C6 24% khung dùng chung.
  - Khoảng 1/3 khung đếm là loại khác: B0 34.6%, P+F 32.7%, C6 21.3%.
  - Thời gian: B0 khoảng 0.89 s, B2/P khoảng 1.5 s + CLIP (CLIP không được ghi).
- **Hình** ở `reports/figures/`: pipeline, cột kết quả test, 4 ví dụ (blueberries thành công, bowls lỗi X/Y, dogs thất bại, people lọc quá tay).
- Script: `evaluation/test_xy_overlap_analysis.py`, `evaluation/make_report_figures.py`. Chưa commit/push.

**✅ 12/11 — bản trình bày chi tiết** ([reports/BAO_CAO_CHI_TIET_DO_AN_20261112.md](reports/BAO_CAO_CHI_TIET_DO_AN_20261112.md) + `.docx` + `.pdf`, 19 trang), theo yêu cầu "cặn kẽ, học thuật, dễ hiểu". Dùng làm **khung cho báo cáo cuối**.

Hậu kiểm mới:
- **Theo loại cặp:** cải thiện ở cặp dễ nhầm (P+F −3.05 [−5.43, −0.96]); cặp khác hẳn chưa khác B0 (+0.51 [−0.72, +1.82]).
- **F đổi lỗi đếm thừa thành đếm thiếu:** B0 +580/−77, P+F +243/−297.
- **P chọn lại đúng bộ mẫu B2 ở 108/120 câu.**
- Đã sửa lỗi ghi sai trong bản hậu kiểm 11/11: mcac_25 có nhãn dâu tây.

Bản tóm tắt gửi thầy đã thêm các ý trên. **Bản `.docx` đang mở trong Word nên chưa ghi đè được.** Bản cập nhật nằm ở `BAO_CAO_TIEN_DO_GUI_THAY_20261111_capnhat_1211.docx`; PDF đã cập nhật.

**✅ 15/11 — sửa bản chi tiết + bản tóm tắt theo góp ý** (bản chi tiết 22 trang, bản tóm tắt 5 trang, đã xuất lại docx/pdf).
Hậu kiểm dev: `evaluation/dev_posthoc_T_C6.py` → `results/countgdpp/p1_dev_kaggle_t4_20261111_1203_posthoc_20261115/`.
- T gỡ được 21% [5, 60] tác hại lượt 2 trên dev (67% trên p4_unseen_v1); T vẫn kém B0 (+2.27 [+0.52, +4.12]).
- C6 trên dev: thứ 7/15 họ phương pháp, thứ 25/90 cấu hình; C6 − P+F = +0.48 [−0.62, +1.63].
- Dev → test: P+F +2.29, C6 +0.61, B0 +1.42.

## Việc ngay tiếp theo

*Cập nhật 20/11. Các dòng đã xong trước đó (W6, W8, freeze v2) xem WORKLOG 11/11.*

| Ai | Việc | Hạn |
|---|---|---|
| **Trí** | (1) Duyệt thiết kế chính thức; ✅ đã cho phép self-test (PASS 20/11). (2) Sau khi Triệu kiểm A: chạy notebook trên Kaggle T4 một lần, theo `experiments/fsc147_survey/HUONG_DAN_CHAY_KAGGLE_TRI.md`. (3) Báo đã gửi bản tóm tắt cho thầy chưa | duyệt 21/11; chạy 22–23/11 |
| **Trí** | Viết báo cáo cuối từ bản chi tiết 22 trang (song song, không chờ khảo sát) | 19–25/11 |
| **Triệu** | (1) Kiểm khảo sát theo [HUONG_DAN_KIEM_TRIEU.md](experiments/fsc147_survey/HUONG_DAN_KIEM_TRIEU.md): phần A **trong ngày 21/11, trước khi Trí chạy**; phần B–C sau khi có kết quả. (2) Related Work (W7) và phần báo cáo được giao | A: trong 21/11, trước khi Trí chạy; B–C: 24/11 |
| **Assistant** | Đã xong: script tạo mẫu, script chấm, self-test (**PASS** 20/11), notebook ghim commit, hướng dẫn kiểm, push nhánh. Tiếp: kiểm output; soạn đoạn "Kiểm khả năng tổng quát"; hỗ trợ báo cáo cuối | 24/11 |
| **Cả nhóm** | Slide + demo tĩnh; tập thuyết trình | 25/11–01/12 |


**Giải thích thao tác (10/11):** kiểm absent/GT là xem ảnh gốc để xác nhận nhãn đầu vào dùng chấm, không review output model. Đã đọc bảng: dev vẫn 20 PENDING; có thể bắt đầu mcac_9 (plates=12, cups=4, forks dự kiến vắng mặt). Chưa có xác nhận nhãn mới.

## Quy tắc cần nhớ

- Assistant hỏi Trí trước khi chạy evaluator/model/thực nghiệm. Đọc file, viết code/tài liệu thì làm luôn.
- **Không sửa** dữ liệu đã khóa (`p4_unseen_v1`), freeze (`results/countgdpp/p4_candidate_freeze_20261021.json`), prediction gốc, hay file `.py` đã ghi hash trong audit.
- Test chỉ chạy **một lần**, sau khi khóa cấu hình. Không chỉnh tham số theo kết quả test.
- Sau mỗi lượt làm việc: cập nhật WORKLOG + file này.

## Câu mở phiên mới

> Tiếp tục CS331 tại D:\MINHTRIHOCCODE\HOCKI5\CS331. Đọc AGENTS.md, BAT_DAU_SESSION_MOI.md và mục mới nhất của WORKLOG.md; kiểm Git (remote zero-shot-counting) rồi làm tiếp việc đầu tiên chưa xong.


<!-- Ghi chú local trước đồng bộ 25/11 -->

**25/11 — rà plan demo:** nội dung slide local còn các điểm thứ tự/chú thích đã nêu; có thay đổi chưa commit cần giữ. Ưu tiên Claude dựng demo replay CPU, venv riêng, freeze đúng từng cách, tách slider minh họa khỏi kết quả test chính thức. Chưa triển khai demo trong phiên này.


**25/11 — sửa build slide:** sửa ba đường dẫn tài nguyên trong `final/slides/main.tex`; XeLaTeX đã sinh `main.pdf` 42 trang. Chưa rà toàn bộ bố cục.

