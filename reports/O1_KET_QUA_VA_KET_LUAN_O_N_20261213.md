# O1 và kết luận hướng O → N bản 3 — 13/12/2026

*Assistant (Claude) kiểm và soạn. Trí chạy O1 trên Kaggle tối 13/12. Số N và O0 lấy từ [O0_N_V3_KET_QUA_20261209.md](O0_N_V3_KET_QUA_20261209.md) (Triệu/Codex), assistant đã tính lại độc lập ngày 13/12, khớp. Mọi số là **thăm dò trên dev tái sử dụng** (20 ảnh). Không thay kết quả chính P+F, không chạy test.*

## 1. Lần chạy O1 và kiểm

| Mục | Giá trị |
|---|---|
| Run | `results/countgdpp/n_negative_o1_dev_kaggle_t4_20261213_2300/` + `_eval/` + `_kaggle_meta/` |
| Máy / commit | Kaggle Tesla T4, commit `60bffd4` (main sau PR #14), 0.96 phút suy luận, VRAM đỉnh 1515.6 MiB |
| Kiểm | sha256 của 6 file khớp `FILES_20261213_2300.json`; `PROTOCOL_LOCK`, `ORACLE_LOCK`, manifest O và 10 file code khớp repo; script chấm khớp `evaluate_o1.py` đã khóa |
| Tái lập | B0 ở 33 query trùng run PΔ 04/12; mẫu đưa vào lượt 2 đúng `oracle_manifest_v3.json`; ở 30 query Q_same, O-true cho đúng số đếm của O-top1 (đúng thiết kế) |
| Thiếu | Không: đủ 33/33 query ở cả 3 nhánh |

## 2. Kết quả O1

Q_ok = 33 query / 19 ảnh (có ≥ 1 crop `single_target` hợp lệ trong top-5, theo 198 nhãn của Triệu). Q_change = 3 query / 3 ảnh. Mỗi cấu hình dùng đúng **1** exemplar, không negative, cùng seed và RNG sau lượt 1. Bootstrap theo ảnh, 10.000 lần, seed 20261204.

| So sánh | Tập | Δ MAE | CI 95% | Tốt / kém / bằng |
|---|---|---:|---|---|
| **Δ_select** = O-true − O-top1 (chính) | Q_change, 3 query / 3 ảnh | **−1.33** | [−9.00; +5.00] | 1 / 1 / 1 |
| O-true − O-top1 | Q_ok, 33 / 19 | −0.12 | [−0.82; +0.44] | 1 / 1 / 31 |
| **Δ_use** = O-true − B0 | Q_ok, 33 / 19 | **+2.88** | **[+0.66; +5.58]** | 7 / 12 / 14 |

MAE trên Q_ok: B0 5.76, O-top1 8.76, O-true 8.64.

Ba query thật sự thay mẫu (GT → số đếm):

| Query | Lớp | GT | B0 | O-top1 | O-true |
|---|---|---:|---:|---:|---:|
| d09_1 | people | 6 | 10 | 17 | **8** |
| d18_1 | rulers | 9 | 17 | 17 | 17 |
| d19_1 | forks | 6 | 27 | 24 | 29 |

### Cách đọc (theo bảng §10 bản 3)

1. **Δ_select = −1.33 đạt ngưỡng điểm −0.30, nhưng không đủ tin.** Toàn bộ mức giảm đến từ **một** query (`people`: 17 → 8). Một query khác tệ hơn (`forks`: 24 → 29), query còn lại không đổi. CI [−9; +5] rất rộng. Câu chữ tự động của evaluator ("thay mẫu có tín hiệu hữu ích") **nói quá** với dữ liệu 1/1/1. Cách viết đúng: *"Chưa có bằng chứng ổn định rằng thay sang mẫu đúng giúp lượt 2; một ca `people` cải thiện rõ, một ca `forks` xấu đi, mẫu chỉ 3 ảnh."*
2. **Δ_use = +2.88, CI không chứa 0: kể cả khi đưa mẫu đã được người xác nhận là đúng, lượt 2 (k = 1) vẫn đếm tệ hơn B0** trên 33 query có mẫu tốt. Kém ở 12 query, tốt ở 7 query. 30/33 query trong tập này có mẫu top-1 vốn đã đúng, nên đây chủ yếu là bằng chứng *"mẫu đúng vẫn không cứu được lượt 2"*, không phải so sánh hai cách chọn.
3. Kết quả khớp với hai quan sát độc lập trước đó:
   - O0: ở 28 query mà mọi mẫu P chọn đều `single_target`, lượt 2 vẫn tệ hơn B0 trung bình +2.64;
   - PΔ: ở 24 query chạy lượt 2, B0 141 < P 201 / PΔ 196 / P-gate 195 (tổng |lỗi|).

**Kết luận cho câu hỏi còn mở từ PΔ:** trên dev này, nghiêng mạnh về **(a) nút thắt nằm ở cách lượt 2 của CountGD++ dùng exemplar trên ảnh nhiều loại**, hơn là ở bộ chọn mẫu. Đây vẫn là kết luận thăm dò: can thiệp chỉ thử k = 1, không negative, trong top-5; chưa thử k = 3 mẫu đúng hay bbox người vẽ (O2 đã để ngoài bản 3).

## 3. Tổng kết cả hướng O → N bản 3

| Câu hỏi (bản 3 §2.2) | Kết quả | Mức chắc chắn |
|---|---|---|
| RQ-O0: top-5 có mẫu đúng không, P chọn được không? | Top-5 có mẫu tốt ở 33/40 query có mặt. P: 90/111 mẫu `single_target` (81%), B2: 88/111 (79%). PΔ, P-gate: 60/63 nhưng chỉ phủ 24/40 | Mô tả; đồng thuận 38/40, κ = 0.86 (Trí có tiếp xúc) |
| RQ-O1: thay bằng mẫu đúng có giảm lỗi? | Δ_select −1.33 trên 3 ảnh (1 tốt / 1 kém / 1 bằng) | **Không kết luận được** |
| RQ-O-use: có mẫu đúng thì lượt 2 hơn B0? | **Không:** +2.88 [+0.66; +5.58] | Khá rõ trên dev |
| RQ-Ntext: tên âm có giúp? | N0-img − B0 −1.73 [−3.70; +0.20]; N0-rand − B0 −0.58 [−1.05; −0.18]. Đếm thừa 286 → 109 nhưng đếm thiếu 44 → 147; nhóm cặp khác hẳn tệ hơn B0 | Tín hiệu phụ, có đánh đổi |
| **RQ-Nvisual (chính): N± − N0-img** | **+1.02 [−0.12; +2.27] → FAIL** | Theo tiêu chí đã khóa |
| Ablation exemplar âm: N± − N+ | −0.93 [−1.97; −0.08] → PASS | Exemplar âm có ích *bên trong* nhánh hai lượt |
| RQ-use: N so C6, P+F | N± 5.57 vs C6 4.02, P+F 3.53 → FAIL | Không thay pipeline chính |

**Một câu tóm tắt:** *Mô hình đã có sẵn cơ chế dương/âm, nhưng thêm exemplar (dương, âm, hay mẫu đúng do người chọn) vào lượt 2 vẫn chưa giúp CountGD++ đếm tốt hơn một lượt trên ảnh nhiều loại. Thứ có tín hiệu là bỏ hoặc hạn chế lượt 2 (PΔ, P-gate) và thêm tên lớp âm (N0), cả hai đều có đánh đổi. Pipeline chính P+F (3.53) vẫn tốt nhất.*

## 4. Câu dùng cho slide (nháp, Trí/Triệu sửa)

> "Sau buổi bảo vệ, nhóm kiểm tiếp vì sao P chưa đóng góp. Gán nhãn 198 mẫu: top-5 có mẫu đúng ở 33/40 câu hỏi, và P chọn đúng 81% mẫu, nên lỗi không chủ yếu do chọn sai mẫu. Thử thay bằng mẫu do người xác nhận đúng (O1): lượt 2 vẫn đếm kém hơn không dùng lượt 2 (+2.88 MAE, CI [+0.66; +5.58]). Dùng cơ chế dương/âm có sẵn của CountGD++ (N±) cũng không vượt mốc chỉ thêm tên âm. Kết luận thăm dò: nút thắt nằm ở cách lượt 2 dùng exemplar trên ảnh nhiều loại."

## 5. Giới hạn

- Dev 20 ảnh, đã dùng nhiều lần. CI chỉ để thăm dò, không điều chỉnh nhiều so sánh.
- O1: Q_change chỉ 3 ảnh; chỉ k = 1; không negative; nguồn mẫu giới hạn top-5. Không phải cận trên.
- Thứ tự thực tế: N chạy 07/12, **trước** khi nhãn được nộp (08–09/12). Đã ghi trong handoff của Triệu; không viết lại thành "gán nhãn trước rồi chạy".
- Nhãn của Trí có tiếp xúc trước khi gán (khai qua chat 09/12). Oracle chỉ dùng 198 nhãn của Triệu.
- Bốn nhãn không tách hẳn hai trục "đúng lớp" và "đúng một vật".
- Chưa kiểm lớp thật của từng box output N. Chưa có dữ liệu mới để xác nhận.
