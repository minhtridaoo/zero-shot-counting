# Slide rút gọn (10 trang + 2 dự phòng) — bản nháp chờ duyệt

**File riêng, không đụng `final/slides/main.tex`** (bản đầy đủ 47 trang giữ nguyên để tra cứu). Preamble chép y nguyên từ `main.tex` (dòng 3–52, 57–69), chỉ thêm gói `adjustbox` và các macro cho trang dự phòng.

| File | Nội dung |
|---|---|
| `rutgon.tex` → `rutgon.pdf` | 10 trang chính + 2 trang dự phòng (chép từ `../slides_bosung/bosung_odn.tex`) |
| `rutgon_notes.tex` → `rutgon_notes.pdf` | Kịch bản nói, có mốc giờ và người nói |

Biên dịch (trong thư mục này): `latexmk -xelatex rutgon.tex` và `latexmk -xelatex rutgon_notes.tex`. Kiểm thời lượng: `python ../slides/_tools/timing.py rutgon.tex` → khoảng **9 phút 20 giây**. Trí khoảng 5:20 (trang 1, 2, 4, 6, 9, 10), Triệu khoảng 4:00 (trang 3, 5, 7, 8).

## 10 trang

| # | Trang | Lấy từ `main.tex` |
|---|---|---|
| 1 | Bìa | L64–77 |
| 2 | Bài toán X/Y + ví dụ đĩa–bát | Định nghĩa L166–193 (nén), minh họa L224–237 |
| 3 | Một lượt / hai lượt và ba vấn đề (+ hình `m_pseudo_bowls.png`) | Baseline L242–270, chẩn đoán L272–378 (nén) |
| 4 | P và F, vai trò các cấu hình, điểm khác | L380–429, L440–486 (nén) |
| 5 | MUCCA dev/test + giao thức D9 | L490–531, L588–613 (nén) |
| 6 | Kết quả test + cách đọc MAE/CI; C6 − P+F CI chứa 0 | L615–642, L555–586 (nén) |
| 7 | Phân rã: F, 108/120, thừa/thiếu, shared box | L644–705 (gộp) |
| 8 | Phạm vi: loại cặp + FSC-147 | L1022–1047, L707–736 (nén) |
| 9 | Ví dụ blueberries (thay trang Demo; demo chỉ mở khi được hỏi) | L431–438 |
| 10 | Kết luận + đã thử thêm trên dev + cảm ơn/hỏi đáp | L829–845, L880–885 |

## Đã sửa so với bản đầy đủ (theo rà soát của Triệu)

- Câu "τ = 0.20 khá thấp, nên ba box đầu thường đều lọt qua" (L652, L673) đổi thành: *"P và B2 chọn cùng bộ pseudo-exemplar ở 108/120 query; quan sát này chưa chứng minh threshold τ là nguyên nhân chính."*
- Bỏ trang "Hướng phát triển" (L847–858), vì negative prompt và phân xử box tranh chấp đã có kết quả dev. Hai kết quả này được tóm một dòng ở trang 10, ghi rõ là thăm dò.
- Trang 6 nói rõ C6 4.63 có số thấp hơn P+F 5.82, nhưng CI của C6 − P+F là [−3.32; +0.24], chứa 0; P+F vẫn là cấu hình chính đã khóa trước.
- Không dùng "sau buổi bảo vệ"; kết quả dev luôn có nhãn "thăm dò".

## Cần nhóm quyết định

1. **Bản Overleaf ngày 02/12** (49 trang, bản Triệu dẫn số trang) khác `main.tex` trong repo ở vài chỗ: có trang "Từ pilot đến cải tiến v1, rồi đến v2", VĐ3 tách hai trang với ví dụ taxi 0.04/0.97. Bản rút gọn này dựng từ `main.tex`. Nếu Overleaf mới hơn thì cần đối chiếu lại.
2. Có cần trang "Phân công" không: bản rút gọn đã bỏ, có thể thêm vào dự phòng nếu thầy chấm mục này.
3. Câu chữ, chia người nói, và có giữ 2 trang dự phòng hay không.
