# O1 và kết luận hướng O → N bản 3 — 13/12/2026

*Assistant (Claude) kiểm và soạn. Trí chạy O1 trên Kaggle tối 13/12. Số N và O0 lấy từ [O0_N_V3_KET_QUA_20261209.md](O0_N_V3_KET_QUA_20261209.md) (Triệu/Codex); assistant đã tính lại độc lập ngày 13/12, khớp. Mọi số là **thăm dò trên dev tái sử dụng** (20 ảnh). Không thay kết quả chính P+F, không chạy test.*

*Sửa 13/12 (khuya) theo rà soát của Triệu: [TRIEU_RA_SOAT_O1_VA_UU_TIEN_BAO_CAO_20261213.md](TRIEU_RA_SOAT_O1_VA_UU_TIEN_BAO_CAO_20261213.md). Assistant đã tính lại mọi số Triệu nêu, đều khớp. Đã sửa: số VRAM; bỏ nhận xét "evaluator nói quá"; đổi "hai quan sát độc lập" thành "hai phân tích nhất quán trên cùng dev"; gỡ kết luận đã xác định nguyên nhân chính; thêm bảng tách tổng lỗi; nêu cả độ phủ của P/B2; thêm N+ − N0-img và N0-img − N0-rand; giới hạn "P+F tốt nhất" ở dev; đổi "sau buổi bảo vệ" vì nhóm chưa bảo vệ.*

## 1. Lần chạy O1 và kiểm

| Mục | Giá trị |
|---|---|
| Run | `results/countgdpp/n_negative_o1_dev_kaggle_t4_20261213_2300/` + `_eval/` + `_kaggle_meta/` |
| Máy / commit | Kaggle Tesla T4, commit `60bffd4` (main sau PR #14), 0.96 phút suy luận. VRAM đỉnh lớn nhất ghi trong prediction: 1623.8 MiB (d04_2); con số 1515.6 MiB trong `run_config` là giá trị cuối, vì mỗi lần `predict` đặt lại bộ đo |
| Kiểm | sha256 của 6 file khớp `FILES_20261213_2300.json`; `PROTOCOL_LOCK`, `ORACLE_LOCK`, manifest O và 10 file code khớp repo; script chấm khớp `evaluate_o1.py` đã khóa |
| Tái lập | B0 ở 33 query trùng run PΔ 04/12; mẫu đưa vào lượt 2 đúng `oracle_manifest_v3.json`. Ở 30 query Q_same, runner dùng lại đầu ra của O-top1 cho O-true, nên hai nhánh bằng nhau là hệ quả thiết kế |
| Thiếu | Không: đủ 33/33 query ở cả 3 nhánh |

## 2. Kết quả O1

Q_ok = 33 query / 19 ảnh (có ≥ 1 crop `single_target` hợp lệ trong top-5, theo 198 nhãn của Triệu). Q_change = 3 query / 3 ảnh. O-top1 và O-true dùng đúng **1** exemplar; B0 không dùng exemplar. Không negative, cùng seed và RNG sau lượt 1. Bootstrap theo ảnh, 10.000 lần, seed 20261204.

| So sánh | Tập | Δ MAE | CI 95% | Tốt / kém / bằng |
|---|---|---:|---|---|
| **Δ_select** = O-true − O-top1 (chính) | Q_change, 3 query / 3 ảnh | **−1.33** | [−9.00; +5.00] | 1 / 1 / 1 |
| O-true − O-top1 | Q_ok, 33 / 19 | −0.12 | [−0.82; +0.44] | 1 / 1 / 31 |
| **Δ_use** = O-true − B0 | Q_ok, 33 / 19 | **+2.88** | **[+0.66; +5.58]** | 7 / 12 / 14 |

### Tách tổng sai số tuyệt đối (theo rà soát của Triệu, assistant đã tính lại)

| Tập | B0 | O-top1 | O-true |
|---|---:|---:|---:|
| 3 query đổi mẫu (Q_change) | 33 | 37 | 33 |
| 30 query giữ mẫu (Q_same) | 157 | 252 | 252 |
| 33 query đủ điều kiện (Q_ok) | 190 | 289 | 285 |

Ba query thật sự thay mẫu (GT → số đếm):

| Query | Lớp | GT | B0 | O-top1 | O-true |
|---|---|---:|---:|---:|---:|
| d09_1 | people | 6 | 10 | 17 | **8** |
| d18_1 | rulers | 9 | 17 | 17 | 17 |
| d19_1 | forks | 6 | 27 | 24 | 29 |

### Cách đọc (theo bảng §10 bản 3)

1. **Thay mẫu:** Δ_select = −1.33 đạt ngưỡng điểm −0.30, nhưng CI [−9; +5] chứa 0; trường `reading` của evaluator cũng ghi "tín hiệu chưa chắc". Mức giảm đến từ một query (`people`: lỗi giảm 9), một query xấu đi (`forks`: lỗi tăng 5), một query không đổi. Trên cả 33 query, chênh lệch chỉ còn −0.12. → *Chưa có bằng chứng ổn định rằng thay sang mẫu đúng giúp lượt 2.*
2. **Dùng lượt 2 với mẫu người xác nhận:** Δ_use = +2.88, CI không chứa 0. Tổng lỗi tăng 95 trên 33 query, và **toàn bộ 95 đơn vị tăng ròng nằm ở 30 query có top-1 vốn đã đạt nhãn**. Ba query đổi mẫu có chênh lệch ròng bằng 0 so với B0 (33 = 33), dù từng query khác nhau. → *Mẫu đạt tiêu chí "một vật, đúng class" **chưa đủ** để lượt 2 vượt B0 trong thiết lập này (top-5, k = 1, không tên âm).*
3. **So sánh O-true với B0 thay đổi cùng lúc hai thứ:** có exemplar trong đầu vào, và có chạy lượt 2. Vì vậy nó không tách riêng cơ chế gây lỗi (điểm chữ, điểm mẫu hay định vị). O1 không đo trực tiếp các cơ chế này.
4. **Nhất quán với hai phân tích khác trên cùng dev** (không phải bằng chứng độc lập):
   - O0: ở 28 query mà mọi mẫu P chọn đều `single_target`, lượt 2 tăng |lỗi| trung bình +2.64 so với B0; ở 9 query có mẫu không đạt, mức này là +7.11. Hai nhóm khác nhau về độ khó.
   - PΔ: ở 24 query chạy lượt 2, tổng |lỗi| B0 141 < P 201 / PΔ 196 / P-gate 195.

**Kết luận cho câu hỏi còn mở từ PΔ:** vấn đề chọn mẫu và vấn đề dùng mẫu ở lượt 2 **có thể cùng tồn tại**. Điều vững nhất rút ra được: có mẫu đúng rồi, lượt 2 (k = 1) vẫn chưa vượt một lượt trên dev này. Chưa xác lập nguyên nhân chính. O1 chỉ thử top-5, k = 1, không tên âm, trong khi P dùng đến 3 mẫu.

## 3. Tổng kết cả hướng O → N bản 3

| Câu hỏi (bản 3 §2.2) | Kết quả | Mức chắc chắn |
|---|---|---|
| RQ-O0: top-5 có mẫu đúng không, P chọn được không? | Nguồn top-5 có mẫu tốt ở 33/40 query có mặt (33/37 nếu đã có ứng viên). P: 90/111 mẫu `single_target` (81%), phủ 32/40 query; B2: 88/111 (79%), phủ 33/40. PΔ, P-gate: 60/63 nhưng chỉ phủ 24/40. Tỷ lệ 81% chỉ tính mẫu P chọn ở query có mặt, không đo độ chính xác của CLIP hay tỷ lệ query P đếm đúng | Mô tả; đồng thuận 38/40, κ = 0.86 (Trí có tiếp xúc) |
| RQ-O1: thay bằng mẫu đúng có giảm lỗi? | Δ_select −1.33 trên 3 ảnh (1 tốt / 1 kém / 1 bằng) | **Không kết luận được** |
| RQ-O-use: có mẫu đúng thì lượt 2 hơn B0? | **Chưa:** +2.88 [+0.66; +5.58] | Khá rõ trên dev, cho thiết lập k = 1 |
| RQ-Ntext: tên âm có giúp? | N0-img − B0 −1.73 [−3.70; +0.20]; N0-rand − B0 −0.58 [−1.05; −0.18]; N0-img − N0-rand −1.15 [−2.93; +0.60], tức chưa xác nhận lợi thế của tên cùng ảnh. Đếm thừa 286 → 109 nhưng đếm thiếu 44 → 147; nhóm cặp khác hẳn tệ hơn B0. N0-img còn được biết tên các query khác cùng ảnh | Tín hiệu phụ, có đánh đổi |
| Ablation mẫu dương: N+ − N0-img | **+1.95 [+0.40; +3.75]**: thêm mẫu dương ở lượt 2 làm tệ hơn chỉ dùng tên âm | Rõ trên dev |
| Ablation exemplar âm: N± − N+ | −0.93 [−1.97; −0.08] → PASS: bù được một phần mức tăng của N+ | Rõ trên dev |
| **RQ-Nvisual (chính): N± − N0-img** | **+1.02 [−0.12; +2.27] → FAIL** | Theo tiêu chí đã khóa |
| RQ-use: N so C6, P+F | Trên dev: N± 5.57 vs C6 4.02, P+F 3.53 → FAIL | Không thay pipeline chính |

**Một câu tóm tắt:** *CountGD++ có sẵn cơ chế dương/âm, nhưng thêm exemplar vào lượt 2 (dương, âm, hay mẫu người xác nhận đúng) vẫn chưa giúp đếm tốt hơn một lượt trên dev ảnh nhiều class. Bỏ hoặc hạn chế lượt 2 (PΔ, P-gate) và thêm tên class âm (N0) có tín hiệu, nhưng đều có đánh đổi.*

**Về pipeline chính:** trên bảng dev 60 query, P+F (3.53) thấp nhất. Trên test đã khóa, C6 4.63 thấp hơn P+F 5.82, nhưng CI của C6 − P+F là [−3.32; +0.24], chứa 0. P+F vẫn là cấu hình chính đã chốt trước. Không so trực tiếp MAE của O1 (33 query có mặt) với MAE của N (60 query).

## 4. Câu dùng cho slide (nháp, Trí/Triệu sửa)

> "Trong phân tích bổ sung trên dev, nhóm kiểm vì sao P chưa đóng góp thêm. Gán nhãn 198 mẫu: nguồn top-5 có mẫu đúng ở 33/40 query; P chọn đúng 90/111 mẫu và phủ 32/40 query, gần như B2 (88/111, 33/40). Khi đưa mẫu người xác nhận đúng vào lượt 2 (1 mẫu), số đếm vẫn kém không dùng lượt 2 (+2.88 MAE, CI [+0.66; +5.58]). Như vậy mẫu đúng chưa đủ để lượt 2 vượt một lượt trong thiết lập này. Dùng cơ chế dương/âm có sẵn của CountGD++ (N±) cũng không vượt mốc chỉ thêm tên âm."

## 5. Giới hạn

- Dev 20 ảnh, đã dùng nhiều lần. CI chỉ để thăm dò, không điều chỉnh nhiều so sánh.
- O1: Q_change chỉ 3 ảnh; chỉ k = 1; không negative; nguồn mẫu giới hạn top-5. Không phải cận trên. Không đo trực tiếp điểm chữ, điểm mẫu hay chất lượng định vị.
- Thứ tự thực tế: N chạy 07/12, **trước** khi nhãn được nộp (08–09/12). Đã ghi trong handoff của Triệu; không viết lại thành "gán nhãn trước rồi chạy".
- Nhãn của Trí có tiếp xúc trước khi gán (khai qua chat 09/12). Oracle chỉ dùng 198 nhãn của Triệu.
- Bốn nhãn không tách hẳn hai trục "đúng class" và "đúng một vật".
- Chưa kiểm class thật của từng box output N. Chưa có dữ liệu mới để xác nhận.
- Theo rà soát của Triệu, **chốt phần thực nghiệm bản 3 cho đợt báo cáo này**. Câu hỏi về cơ chế lượt 2 vẫn hợp lệ, nhưng cần giả thuyết phân biệt được nguyên nhân, đối chứng, dữ liệu phù hợp và tiêu chí chốt trước khi dùng GPU.
