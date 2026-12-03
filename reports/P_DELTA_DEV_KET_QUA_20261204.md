# Kết quả PΔ trên dev (bước 0 + bước 3) — 04/12/2026

*Assistant (Claude) kiểm và soạn. Đề xuất đã khóa trước khi chạy: [HUONG_THU_P_DELTA_V2_20261203.md](HUONG_THU_P_DELTA_V2_20261203.md) (sha256 `e55532f3…`, [PROTOCOL_LOCK.json](../experiments/p_delta/PROTOCOL_LOCK.json)). Đây là **thăm dò trên dev**: không thay kết quả chính P+F đã khóa, không chạy test. Tiêu chí A3 (nhãn người) chưa có; **xem mục 4: kết luận Mức A không phụ thuộc vào A3.***

## 1. Lần chạy và kiểm

| | Bước 0 | Bước 3 |
|---|---|---|
| Run | `results/countgdpp/p_delta_step0_dev_20261204_0020/` | `results/countgdpp/p_delta_dev_kaggle_2xt4_20261204_0032_{g0,g1,eval}/` (+ `_kaggle_meta/`: log, FILES, packages) |
| Máy | Kaggle Tesla T4, commit `c45e862` | Kaggle **2× Tesla T4** (GPU 0 / GPU 1, mỗi GPU 10 ảnh = 30 query), commit `989a71d` |
| Kiểm | Kiểm A 3.28e-07; K1 4.47e-08; K2 1.10e-06 (188 crop khớp cache) | sha256 cả 18 file khớp `FILES_20261204_0032.json`; `tool_sha256` của runner/common/evaluate khớp repo; protocol sha khớp |
| Tái lập | P tái lập 60/60 | Lượt 1 khớp stage1 cũ; ứng viên khớp `candidates.jsonl`; **B2 và P khớp predictions dev cũ**; mẫu PΔ/P-gate khớp `selection.jsonl`; cosine khung cuối của B0/B2/P lệch bundle gốc **0.0**. Script dừng ngay nếu có lệch, và cả hai shard đều `complete` |
| Tài nguyên | 5.1 s cho CLIP | Bộ nhớ GPU đỉnh khoảng 2.2 GB mỗi GPU. Lượt 2 khoảng 0.8 s/lần |

Kết quả bước 0 (quyết định `RUN_STAGE2`): xem [bảng tiến độ](KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md).

- PΔ trùng bộ mẫu với P ở 4/41 query có ứng viên.
- PΔ fallback về B0 ở 13/37 query có mặt.
- PΔ chọn khác P-gate ở 19/24 query có mẫu.
- `people` fallback 4/5 query có mặt.

## 2. Bảng kết quả dev (20 ảnh, 60 query: 40 có mặt, 20 vắng mặt)

| Cách | MAE | MAE có mặt | FPR vắng mặt | Đếm thừa / thiếu (có mặt) | Lượt 2 chạy |
|---|---:|---:|---:|---|---:|
| B0 | 6.28 | 8.25 | 0.20 | 286 / 44 | 0 |
| B2 | 9.15 | 12.00 | 0.20 | 455 / 25 | 41 |
| P | 8.85 | 11.70 | 0.20 | 441 / 27 | 40 |
| **PΔ** | **7.20** | **9.62** | 0.20 | 344 / 41 | 24 |
| P-gate | 7.18 | 9.60 | 0.20 | 345 / 39 | 24 |
| P+F (đã khóa) | **3.53** | **5.05** | 0.05 | 76 / 126 | 40 |
| PΔ+F | 4.27 | 6.40 | 0.00 | 24 / 232 | 24 |
| P-gate+F | 4.33 | 6.50 | 0.00 | 23 / 237 | 24 |
| B2+F (đã khóa) | 3.73 | 5.15 | 0.20 | 58 / 148 | 41 |
| C6 = B0+F | 4.02 | 5.80 | 0.05 | 59 / 173 | 0 |

**So sánh** (Δ MAE, CI 95% bootstrap ghép cặp theo 20 ảnh, 5000 lần; tốt/kém/bằng = số query):

| So sánh | Δ MAE | CI 95% | Tốt / kém / bằng |
|---|---:|---|---|
| PΔ − P | **−1.65** | [−3.30; −0.25] | 14 / 11 / 35 |
| **PΔ − P-gate** | **+0.02** | **[−0.08; +0.12]** | 4 / 6 / 50 |
| P-gate − P | −1.67 | [−3.30; −0.27] | 11 / 7 / 42 |
| PΔ − B0 | +0.92 | [+0.07; +1.92] | 3 / 10 / 47 |
| PΔ+F − P+F | +0.73 | [−0.13; +1.67] | 10 / 12 / 38 |
| PΔ+F − B2+F | +0.53 | [−0.23; +1.38] | 15 / 15 / 30 |
| PΔ+F − C6 | +0.25 | [−0.98; +1.55] | 10 / 16 / 34 |

## 3. Lợi ích của PΔ đến từ đâu

Tổng |lỗi| trên 60 query: P = 531, PΔ = 432 (giảm 99).

| Nhóm query | Số query | Tổng \|lỗi\| P | Tổng \|lỗi\| PΔ | Ghi chú |
|---|---:|---:|---:|---|
| PΔ bỏ hết mẫu, P vẫn chạy lượt 2 | 16 | 292 | **198** (= B0) | **Gần hết phần giảm (−94)** |
| PΔ và P-gate chọn mẫu khác nhau (cùng k) | 19 | P-gate 75 | 77 | Số đếm chỉ lệch 0–3 vật mỗi query |
| Cả P và PΔ đều chạy lượt 2 | 24 | 201 | 196 | B0 ở cùng 24 query: **141** |

## 4. Kết luận theo tiêu chí đã khóa

- **A1 không đạt.** PΔ không thấp hơn P-gate 0.3 (Δ = +0.02).
- **A2 không đạt.** MAE có mặt của PΔ 9.62 > P-gate 9.60.
- **Mức A không đạt, dù A3 ra sao.** Mức A cần đủ A1, A2 và A3, mà A1 và A2 đã hỏng. Nhãn người (bước 1) vẫn có ích để giải thích cơ chế, nhưng không đổi được kết luận này.
- **Mức B không đạt.** PΔ+F (4.27) kém P+F (3.53) và B2+F (3.73).

Theo bảng "cách kết luận trung thực" đã khóa (v2 §5.4), kết quả rơi vào dòng:

> **"MAE tốt hơn P, không hơn P-gate → chưa tách được lợi ích chọn mẫu khỏi lợi ích giảm/bỏ lượt 2."**

Cách đọc cụ thể từ mục 3, chặt hơn câu trên:

1. **Chọn mẫu nào gần như không quan trọng.** Khi giữ nguyên lịch chạy lượt 2 và số mẫu (P-gate), việc đổi sang mẫu "thắng lớp khác" cho số đếm gần như y hệt (Δ +0.02, CI [−0.08; +0.12], 50/60 query bằng nhau). Trong 19 query PΔ chọn mẫu khác P-gate, số đếm chỉ lệch 0–3 vật.
2. **PΔ hơn P chỉ vì nó tắt lượt 2 ở 16 query.** Phần giảm lỗi nằm ở các query PΔ quay về B0.
3. **Lượt 2 vẫn có hại dù mẫu nào.** Ở 24 query cả hai đều chạy lượt 2, B0 (141) tốt hơn cả P (201) lẫn PΔ (196). PΔ vẫn kém B0 tổng thể (+0.92, CI không chứa 0).
4. **Thêm F thì PΔ kém hơn.** PΔ+F bớt đếm thừa (24) nhưng đếm thiếu tăng mạnh (232 so với 126 của P+F), FPR về 0. F được chọn cho đầu ra của P. Áp lên đầu ra PΔ (ít khung hơn vì nhiều query là B0) thì lọc quá tay, giống hiện tượng "lọc hai lần" ở thí nghiệm A.

**Trả lời câu hỏi nghiên cứu (v2 §1) — CHƯA chốt, cần nhãn bước 1.** Việc PΔ ≈ P-gate có hai cách giải thích, và số đếm không phân biệt được hai cách này:

- **(a) Lượt 2 không nhạy với chất lượng mẫu:** dù đưa mẫu tốt hay mẫu xấu, CountGD++ lượt 2 vẫn cho số gần như nhau và vẫn gây hại trên ảnh nhiều loại. Khi đó nút thắt là cách lượt 2 dùng exemplar (khả năng 2). Cách này khớp với B2 − B0 = +2.87 trên dev, +1.90 trên test.
- **(b) Top-5 hiếm có mẫu tốt:** PΔ và P-gate chỉ đổi qua lại giữa các mẫu cùng xấu, nên số đếm không đổi. Khi đó nút thắt là nguồn ứng viên của lượt 1.

**Nhãn người (bước 1) dùng để tách (a) với (b).** Nếu top-5 thường có `single_target` và PΔ chọn được nhiều mẫu tốt hơn P-gate mà số đếm vẫn y hệt, thì nghiêng về (a). Nếu top-5 hiếm có `single_target`, thì nghiêng về (b).

## 5. Câu dùng cho slide (nháp)

> "Nhóm thử sửa bước chọn mẫu P: chỉ nhận ô cắt mà CLIP thấy giống lớp đích hơn cả 44 lớp khác (PΔ). PΔ đổi bộ mẫu ở 37/41 query và giảm MAE so với P (8.85 → 7.20). Nhưng khi giữ nguyên việc có chạy lượt 2 và số mẫu (đối chứng P-gate), chọn mẫu khác gần như không đổi số đếm (+0.02). Lợi ích chỉ đến từ việc **tắt lượt 2**. Nút thắt nằm ở *lượt 2 dùng mẫu thế nào* hay ở *top-5 không có mẫu tốt*: [điền theo kết quả nhãn người]."

Chi tiết đáng nói: với `people`, PΔ quay về B0 ở 4/5 query, vì CLIP thấy crop người ngồi trên xe giống "motorbikes"/"cars" hơn. Đây đúng ví dụ người–xe của thầy.

## 6. Giới hạn

- Dev 20 ảnh, đã dùng nhiều lần (chọn F, thí nghiệm A, bước 4). CI rộng; mọi kết luận là thăm dò.
- PΔ dùng thêm thông tin là biết 45 tên lớp MUCCA.
- Không chạy test, không thay kết quả chính. Không chỉnh tham số sau khi xem.
- Nếu muốn thử tiếp (ví dụ chỉ chạy lượt 2 khi chắc chắn, hoặc native negative prompt của CountGD++), phải viết bản khai báo mới và thừa nhận dev đã dùng thêm.
