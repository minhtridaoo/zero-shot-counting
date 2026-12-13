# Slide dự phòng bổ sung (phân tích thêm trên dev) — bản nháp chờ duyệt

**File riêng, không đụng `final/slides/main.tex`.** Giao diện (theme, màu, font, chân trang) chép y hệt slide chính. Khi nhóm duyệt xong, muốn ghép thì chỉ cần chép các `\begin{frame}…\end{frame}` vào sau `\appendix` của `main.tex`, kèm các macro `\Pd`, `\Pg`, `\Nimg`, `\Nrand`, `\Nplus`, `\Npm`, `\Otop`, `\Otrue`, `\yes`, `\no` và gói `adjustbox`.

| File | Nội dung |
|---|---|
| `bosung_odn.tex` → `bosung_odn.pdf` | Bìa (chỉ để duyệt) + **2 trang**: (A) O0 + O1, PΔ nói kèm, tách hai phép so sánh của O1; (B) N: N± so với N0-img và N+. Rút từ 7 trang theo rà soát của Triệu 13/12 ([reports/TRIEU_RA_SOAT_O1_VA_UU_TIEN_BAO_CAO_20261213.md](../../reports/TRIEU_RA_SOAT_O1_VA_UU_TIEN_BAO_CAO_20261213.md)) |
| `bosung_odn_notes.tex` → `bosung_odn_notes.pdf` | Kịch bản nói (phần `\note` của từng trang) |

Biên dịch (trong thư mục này): `latexmk -xelatex bosung_odn.tex` và `latexmk -xelatex bosung_odn_notes.tex`.

**Nguồn số** (đã kiểm lại từ file kết quả ngày 13/12):

- [reports/O0_N_V3_KET_QUA_20261209.md](../../reports/O0_N_V3_KET_QUA_20261209.md)
- [reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md](../../reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md)

Mọi số là thăm dò trên dev, không thay kết quả test.

**Cần Triệu/Trí duyệt:** câu chữ; câu ghi công (PΔ, bản 3 O → N do Triệu đề xuất); chia người nói trong `\note` (chưa gán); có ghép vào `main.tex` hay giữ riêng.
