# Giao việc Triệu: gán nhãn rồi chạy họ N trên Kaggle — 06/12/2026

*Trí nhờ Triệu chạy N (chat 06/12). Trí làm O1 tối nay. Assistant (Claude) soạn note này.*

**Tóm tắt:** Triệu làm 3 việc theo **đúng thứ tự**: (1) ghi mức tiếp xúc → (2) gán 198 crop và nộp nhãn → (3) chạy notebook Kaggle `MODE = "n"`, gửi kết quả cho Trí.

## Vì sao phải gán nhãn TRƯỚC khi chạy N

Bản 3 (§4, §9) quy định: người gán nhãn **không xem output N trước khi nộp nhãn**. Notebook N in số đếm từng query ra màn hình. Nếu Triệu chạy N trước rồi mới gán thì nhãn không còn mù. Vì vậy: **nộp nhãn xong mới bấm chạy N.**

## Việc 1 — Ghi mức tiếp xúc (5 phút, trước khi mở gói nhãn)

File `results/countgdpp/p_delta_human_eval_dev_20261203_1651/blind_key.json` đã nằm công khai trên Git từ 03/12. File này nối crop với query và proposal. Triệu (và Codex khi rà repo cho bản 3) có thể đã mở.

Triệu gửi Trí **một câu trả lời trung thực**, ví dụ:

> "Trước khi gán nhãn, tôi/Codex đã mở: blind_key.json [có/không], candidates.jsonl [có/không], selection.jsonl [có/không], predictions/result của PΔ [có/không]."

Đã mở cũng không sao: kết quả chỉ được gọi là "gán nhãn có tiếp xúc một phần", không gọi là kiểm mù. Câu này bắt buộc khi Trí dựng manifest O1 tối nay.

## Việc 2 — Gán 198 crop (khoảng 2–3 giờ)

1. Nhận từ Trí file `p_delta_label_package_20261203_1651.zip`. File này không có trên Git; trên máy Trí, nó nằm ở `.claude/worktrees/kind-chaplygin-249b83/HANDOFF/`.
2. Giải nén, đọc `HUONG_DAN_GAN_NHAN.md`, mở `label_tool.html` bằng Chrome/Edge.
3. Gán đủ 198 crop, mỗi crop một trong 4 nhãn: `single_target`, `wrong_class`, `multi_object`, `uncertain`. Không chắc thì chọn `uncertain`, đừng đoán.
4. Bấm **Tải labels.csv** → gửi Trí, hoặc tự đặt vào `results/countgdpp/p_delta_human_eval_dev_20261203_1651/labels.csv`, commit, push.
5. **Không mở** `blind_key.json`, `candidates.jsonl` hay kết quả PΔ trong lúc gán.

*(Trí tự gán 40 crop đo đồng thuận bằng `label_tool.html?subset=1`.)*

## Việc 3 — Chạy họ N trên Kaggle (khoảng 20–40 phút, chưa đo; chủ yếu chờ cài môi trường)

Code đã khóa ở commit `c0a55b7`, đã push lên nhánh `claude/delta-p-research-direction-1a9100`.

1. Tải notebook:
   https://github.com/minhtridaoo/zero-shot-counting/blob/claude/delta-p-research-direction-1a9100/experiments/n_negative/kaggle_n_negative_dev.ipynb
   (bấm **Download raw file**). Nếu Trí đã merge vào `main` thì lấy cùng đường dẫn trên `main`.
2. Kaggle → **Create → New Notebook** → **File → Import Notebook** → chọn file vừa tải.
3. Cột phải → **Session options**:
   - Accelerator = **GPU T4 x2**;
   - Internet = **On** (lần đầu Kaggle có thể bắt xác minh số điện thoại).
4. Ô 1: **không sửa gì**. Kiểm lại là `MODE = "n"` và `REPO_REF = "c0a55b796ea7cae1dccac7fe3adf8910f970dc85"`.
5. Bấm **Save Version → Save & Run All (Commit)** → Save. Notebook chạy nền, có thể tắt trình duyệt.
6. Xong (trạng thái version là Complete hoặc Error) → mở version → tab **Output** → tải **`for_repo_<stamp>.zip`**.
7. Gửi Trí:
   - file `for_repo_<stamp>.zip`;
   - ảnh chụp hoặc chữ copy phần in ra của **Ô 2** (khóa + tự kiểm), **Ô 5** (Kiểm A), **Ô 6** (chạy + bảng kết quả).

### Notebook tự dừng khi nào

| Dấu hiệu | Nghĩa là | Làm gì |
|---|---|---|
| `REPO_REF phải là mã commit` / `Checkout không đúng commit` | Ô 1 bị sửa, hoặc commit chưa lên GitHub | Import lại notebook gốc, không sửa Ô 1 |
| `Sai hash đã khóa` | Code/dữ liệu khác bản đã khóa | Dừng, gửi Trí |
| `SELFTEST: FAIL` | Tự kiểm dữ liệu giả không đạt | Dừng, gửi Trí |
| `Kiem A KHONG DAT` | CLIP trên Kaggle lệch bản cũ | Dừng, gửi Trí |
| `GPU ... lỗi. KHÔNG chấm.` ở Ô 6 | Một kiểm trong job sai (B0 lệch bản lưu, sai nhóm token...) hoặc vượt 60 phút | Vẫn chạy Ô 8, tải zip (có `log_g0.txt`, `log_g1.txt`), gửi Trí |
| `gdown` báo quá lượt tải checkpoint | Google Drive giới hạn | Làm theo chú thích ở đầu Ô 4 (tạo Kaggle Dataset chứa `countgd_plusplus.pth`) hoặc hỏi Trí |
| Lỗi mạng khi cài gói | Kaggle mạng chập chờn | Chạy lại **một lần** (lỗi cài đặt, không phải lỗi kết quả) |

**Không được:**
- sửa tham số hay code để "cho chạy qua";
- chạy lại nhiều lần để chọn kết quả đẹp;
- mở hoặc chạy gì trong `test/`.

## Sau đó

- Trí (tối nay): gán 40 crop → assistant tổng hợp nhãn + khóa manifest O1 → Trí chạy notebook `MODE = "o1"`.
- Assistant: đọc kết quả N + O1, viết báo cáo. Triệu rà báo cáo.
- Runbook đầy đủ: [experiments/n_negative/README.md](../experiments/n_negative/README.md).
