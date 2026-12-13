# Slide dự phòng bổ sung (sau buổi 02/12) — bản nháp chờ duyệt

**File riêng, không đụng `final/slides/main.tex`.** Giao diện (theme, màu, font, chân trang) chép y hệt slide chính. Khi nhóm duyệt xong, muốn ghép thì chỉ cần chép các `\begin{frame}…\end{frame}` vào sau `\appendix` của `main.tex`, kèm các macro `\Pd`, `\Pg`, `\Nimg`, `\Nrand`, `\Nplus`, `\Npm`, `\Otop`, `\Otrue`, `\yes`, `\no` và gói `adjustbox`.

| File | Nội dung |
|---|---|
| `bosung_odn.tex` → `bosung_odn.pdf` | 7 trang: bìa; lộ trình 4 phép kiểm; PΔ; O0 (gán nhãn 198 mẫu); O1 (mẫu đúng); N (negative prompt); tổng kết + giới hạn |
| `bosung_odn_notes.tex` → `bosung_odn_notes.pdf` | Kịch bản nói (phần `\note` của từng trang) |

Biên dịch (trong thư mục này): `latexmk -xelatex bosung_odn.tex` và `latexmk -xelatex bosung_odn_notes.tex`.

**Nguồn số** (đã kiểm lại từ file kết quả ngày 13/12):

- [reports/P_DELTA_DEV_KET_QUA_20261204.md](../../reports/P_DELTA_DEV_KET_QUA_20261204.md)
- [reports/O0_N_V3_KET_QUA_20261209.md](../../reports/O0_N_V3_KET_QUA_20261209.md)
- [reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md](../../reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md)

Mọi số là thăm dò trên dev, không thay kết quả test.

**Cần Triệu/Trí duyệt:** câu chữ; câu ghi công (PΔ, bản 3 O → N do Triệu đề xuất); chia người nói trong `\note` (chưa gán); có ghép vào `main.tex` hay giữ riêng.
