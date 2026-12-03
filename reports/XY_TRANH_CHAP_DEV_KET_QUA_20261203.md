# Kết quả bước 4 — chỉ phân xử khung bị hai câu hỏi tranh nhau (chỉ dev), 03/12/2026

*Assistant (Claude) chạy theo khai báo trước [KHAI_BAO_TRUOC_TRANH_CHAP_20261203.md](../experiments/xy_clip_assign/KHAI_BAO_TRUOC_TRANH_CHAP_20261203.md), khóa sha256 `e691a8c9…` trong [PROTOCOL_LOCK.json](../experiments/p_delta/PROTOCOL_LOCK.json) trước khi chạy. Trí đồng ý triển khai trong chat 03/12. Đây là **thăm dò trên dev**: không thay kết quả chính, không chạy test.*

## 1. Lần chạy

- **Run:** [results/countgdpp/xy_contested_dev_20261203_2353/](../results/countgdpp/xy_contested_dev_20261203_2353/) (`result.json`, `per_query.csv`). Máy cá nhân, CPU, chỉ đọc JSON. Không nạp mô hình, không tính CLIP mới.
- **Kiểm trước:**
  - bản khai báo khớp hash;
  - đầu vào khớp hash;
  - tái lập đúng MAE dev của P+F 3.5333, B0 6.2833, C6 4.0167;
  - cosine trong cache 22/11 khớp bundle (lệch tối đa 1.37e-06).
- Chạy một lần (`--check-only` trước, rồi chạy thật). Không chỉnh gì sau khi xem.

## 2. Kết quả (dev: 20 ảnh, 40 câu có mặt, 20 câu vắng mặt)

| Cách | MAE cả 60 | MAE có mặt | FPR vắng mặt | Khung dùng chung X/Y | Khung đúng loại | Thừa / thiếu (có mặt) |
|---|---:|---:|---:|---:|---:|---|
| P+F (đã khóa) | **3.53** | **5.05** | 0.05 | 61.6% | 70.2% | 76 / 126 |
| **P+F+T** | 4.18 | 6.25 | 0.05 | **3.1%** | 81.7% | 28 / 222 |
| B0 | 6.28 | 8.25 | 0.20 | 55.3% | 64.0% | 286 / 44 |
| B0+T | 3.98 | 5.97 | 0.00 | 2.9% | 74.2% | 135 / 104 |
| C6 | 4.02 | 5.80 | 0.05 | 24.4% | 80.1% | 59 / 173 |
| C6+T | 4.10 | 6.03 | 0.05 | 2.3% | 86.0% | 38 / 203 |

*T* là luật phân xử (khai báo §2).

**So sánh khai báo trước** (Δ = có T − gốc; CI 95% bootstrap ghép cặp theo 20 ảnh):

| Vai trò | So sánh | Δ khung dùng chung | Δ MAE có mặt | Đọc theo khai báo §5 |
|---|---|---|---|---|
| **Chính** | **P+F+T − P+F** | **−0.585** [−0.732; −0.403] | **+1.20** [−0.35; +2.83] | **Đánh đổi** |
| Phụ | C6+T − C6 | −0.221 [−0.411; −0.025] | +0.23 [−0.82; +1.23] | Đánh đổi |
| Phụ | B0+T − B0 | −0.524 [−0.660; −0.365] | −2.27 [−4.67; +0.10] | Có ích trên dev (thăm dò) |

**Khung bị phân xử:**

| Cấu hình | Khung bị tranh chấp | Bị bỏ | Bị bỏ ở câu có mặt, theo điểm GT: đúng loại / loại khác / không điểm |
|---|---:|---:|---|
| P+F+T | 302 | 153 | **64** / 76 / 4 |
| B0+T | 476 | 258 | 79 / 125 / 7 |
| C6+T | 112 | 55 | 20 / 30 / 1 |

**Tách theo loại cặp** (MAE có mặt; khung dùng chung):

| Cách | Cặp khác hẳn (6 ảnh) | Cặp dễ nhầm (14 ảnh) |
|---|---|---|
| P+F | 5.25; 68.1% | 4.96; 58.7% |
| P+F+T | 7.75; 4.2% | 5.61; 2.7% |
| B0 | 8.67; 46.9% | 8.07; 58.5% |
| B0+T | 11.42; 1.2% | 3.64; 3.7% |

## 3. Đọc kết quả

1. **Luật phân xử giải được phần "khung dùng chung".** Với P+F, khung dùng chung X/Y giảm từ 61.6% xuống 3.1% (CI không chứa 0), và tỉ lệ khung đúng loại tăng từ 70.2% lên 81.7%.
2. **Bỏ nhầm ít hơn thí nghiệm A, nhưng vẫn bỏ nhầm.** Chỉ phân xử 302 khung tranh chấp thay vì mọi khung: P+F bỏ 64 khung đúng loại, so với 97 ở A_Q. MAE có mặt vẫn tăng (+1.20; A_Q là +1.88), nên vẫn là **đánh đổi**. Trong các khung bị bỏ ở câu có mặt, khoảng 44% (64/144) là vật đúng. Nghĩa là **CLIP ViT-B/32 trên ô cắt chỉ phân xử đúng khoảng một nửa số khung tranh chấp**.
3. **Ví dụ người–xe (cặp khác hẳn) chưa được giải.** Ở 6 ảnh cặp khác hẳn, P+F+T làm MAE có mặt tệ hơn (5.25 → 7.75). Phần lợi nằm ở cặp dễ nhầm, và chủ yếu khi áp lên B0 chưa lọc (8.07 → 3.64). Chỉ có 6 ảnh nên không kết luận chắc.
4. **B0+T là tín hiệu phụ đáng chú ý nhưng chưa phải kết quả.**
   - MAE cả 60 của B0+T (3.98) ngang C6 (4.02) và FPR bằng 0.
   - MAE có mặt của B0+T (5.97) vẫn kém P+F (5.05).
   - Đây là so sánh phụ, CI của Δ MAE có mặt chạm 0, trên dev đã dùng nhiều lần. Không đổi phương pháp chính theo kết quả này.
5. **Kết luận chung với thí nghiệm A:** nút thắt của bài X/Y nằm ở **bộ phân biệt** (CLIP trên ô cắt nhỏ, lớp gần nghĩa, vật chồng nhau), không nằm ở luật áp dụng. Đổi luật từ "mọi khung" sang "chỉ khung tranh chấp" giảm tác hại khoảng một phần ba nhưng chưa đổi được chiều kết quả.

## 4. Câu dùng cho slide (nháp)

> "Khi chỉ phân xử những khung bị hai câu hỏi tranh nhau, tỉ lệ khung dùng chung X/Y trên dev giảm từ 62% xuống 3%, và số vật đúng bị bỏ nhầm giảm một phần ba so với cách gán mọi khung. Nhưng CLIP chỉ phân xử đúng khoảng một nửa số khung tranh chấp, nên MAE câu có mặt vẫn tăng. Bài X/Y cần một bộ phân biệt mạnh hơn CLIP trên ô cắt."

## 5. Giới hạn

- Dev 20 ảnh, đã dùng để chọn F và cho thí nghiệm A. CI rộng. Cặp khác hẳn chỉ có 6 ảnh.
- Luật dùng tên các câu hỏi khác trên cùng ảnh (thông tin đầu vào, giống A_Q).
- Không chạy test, không thay kết quả chính P+F đã khóa.
