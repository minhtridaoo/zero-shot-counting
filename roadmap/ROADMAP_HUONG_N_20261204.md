# Roadmap hướng thử tiếp sau PΔ: O (chẩn đoán mẫu) + N (negative prompting gốc)

**Cập nhật 13/12 — O1 xong, toàn bộ thí nghiệm của bản 3 đã chạy.** Δ_select −1.33 [−9; +5] trên 3 ảnh (không kết luận được); Δ_use O-true − B0 **+2.88 [+0.66; +5.58]**: có mẫu đúng, lượt 2 vẫn kém B0. Kết luận và câu slide: [reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md](../reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md). Còn: nhóm rà, đưa vào slide dự phòng; không mở thêm thí nghiệm trên dev.

**Bàn giao Git 09/12:** Đã chuẩn bị gói kết quả O0/N và oracle để Triệu tự commit/push nhánh `codex/labels-n-artifacts-20261209`. S3/S5 đã xong; S4 O1 chưa chạy. Không có evaluator hoặc inference mới trong phiên chuẩn bị Git.


**Cập nhật 09/12 — hoàn tất O0/oracle và chấm N:** S1/S3 xong; S5 đủ artifact và đã chấm. N± FAIL tiêu chí chính/thực dụng, PASS ablation âm; mọi kết quả là thăm dò dev. S4 O1 **chưa chạy**; Q_change chỉ 3 query/3 ảnh. [Báo cáo](../reports/O0_N_V3_KET_QUA_20261209.md), [handoff](../HANDOFF/O0_N_KET_QUA_GUI_TRI_20261209.md). File mới nằm trong gói local, chưa commit/push. Cập nhật này thay các thông báo chờ ở phía dưới.


**Bổ sung 09/12 — trạng thái bàn giao mới nhất:** S1 đã có CSV 198 nhãn Triệu, phiếu app và CSV 40 nhãn Trí trong repo sau lần bàn giao này. Bản ghi tiếp xúc của Trí ở commit `24cdbfb` cần được hợp nhất nếu chưa có; 40 nhãn được ghi là có tiếp xúc. S5 đã có ZIP suy luận N ngày 07/12, kiểm hash/CRC, **chưa chấm hiệu quả**. Theo yêu cầu hiện tại, **S3 (O0/oracle), phần chấm của S5 và S4 (O1) chưa được chạy trong phiên bàn giao**. Xem [bàn giao nhãn và N](../HANDOFF/TRIEU_BAN_GIAO_NHAN_VA_N_20261209.md); các dòng lịch sử phía dưới không thay thế cập nhật này.



*Cập nhật 06/12/2026 theo **bản 3 của Triệu, Trí đã chốt dùng** (chat 06/12).*

- Đề xuất: [reports/HUONG_THU_N_NEGATIVE_V3_20261205.md](../reports/HUONG_THU_N_NEGATIVE_V3_20261205.md).
- Kế hoạch triển khai chi tiết: [reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md](../reports/KE_HOACH_TRIEN_KHAI_N_V3_20261206.md).
- Lịch sử, không dùng nữa:
  - bản gốc Triệu 04/12: [TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md](../reports/TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md);
  - bản 2 04/12, có cổng G1, nay đã bỏ: [HUONG_THU_N_NEGATIVE_V2_20261204.md](../reports/HUONG_THU_N_NEGATIVE_V2_20261204.md).

**Khác bản 2:**
- Không còn cổng G1: họ N (N0-img, N0-rand, N+, N±) **luôn chạy đủ**, so sánh chính cố định là **N± − N0-img**.
- O1 chỉ là chẩn đoán, đọc trên Q_change và Q_ok.
- N không cần nhãn, nên chạy được trước O1.

## Tiến độ (cập nhật live — sửa mỗi khi xong một việc)

*Cập nhật lần cuối: 13/12/2026 — O1 đã chạy và chấm; mọi bước thí nghiệm S1–S5 xong.*

| Bước | Việc | Trạng thái | Ai làm tiếp |
|---|---|---|---|
| S0 | Chốt hướng | ✅ Trí chốt bản 3 (06/12) | — |
| S0 | Khóa sha256 | ✅ `experiments/n_negative/PROTOCOL_LOCK.json` (06/12 18:01), commit `c0a55b7`. Mặc định áp dụng: bảng đồng nghĩa rỗng, ngân sách 60 phút/chế độ | — |
| S0 | Tick checklist §11; ghi mức tiếp xúc | Checklist người duyệt giữ nguyên. Triệu đã khai qua phiếu app; Trí có bản ghi qua chat và có tiếp xúc | Nhóm tự duyệt checklist, assistant không tick hộ |
| S1 | Gán nhãn 198 crop + 40 đo đồng thuận | ✅ Đủ và khớp hash; Trí có phiếu qua chat (không phải app); đồng thuận 38/40, κ=0.8611 có giới hạn tiếp xúc | — |
| S2 | Code `experiments/n_negative/` + `negative_names_v3.json` + notebook + README; tự kiểm dữ liệu giả | ✅ Xong 06/12; `selftest_fake.py` PASS (dựng lại B0 6.28, B2 9.15, P 8.85, C6 4.02, P+F 3.53). Chưa chạy được phần GPU | Triệu rà diff (không chặn) |
| S5 | Họ N + đối chứng cùng job T4 | ✅ Suy luận 07/12; chấm 09/12 đủ 60 query. Chính FAIL, ablation âm PASS, thực dụng FAIL; không đổi cấu hình | Nhóm rà báo cáo |
| S3 | O0 và khóa oracle manifest | ✅ Nguồn tốt 33/40; Q_ok 33/19 ảnh, Q_change 3/3 ảnh; khóa từ 198 nhãn Triệu | Triệu đưa file lên commit |
| S4 | O1 trên Kaggle | ✅ Trí chạy 13/12 (T4, commit `60bffd4`), mọi kiểm đạt. Δ_select −1.33 [−9.00; +5.00] (3 ảnh, 1/1/1); O-true − O-top1 trên Q_ok −0.12; Δ_use +2.88 [+0.66; +5.58] | — |
| S6 | Báo cáo và slide | 🟡 Có báo cáo O0/N (09/12) + O1 và tổng kết O → N (13/12). Báo cáo O1 đã sửa theo rà soát của Triệu. Slide dự phòng rút còn 2 trang (`final/slides_bosung/`). Bản rút gọn 10 trang + 2 dự phòng ở `final/slides_rutgon/`, dựng từ `main.tex` (Trí chốt 14/12 đây là bản mới nhất); slide chính không đổi. Chốt dừng thực nghiệm bản 3 | Trí xem → Triệu duyệt |

## Sơ đồ

```mermaid
flowchart TD
    PD["PΔ xong 04/12<br/>PΔ − P-gate = +0.02 [−0.08; +0.12]<br/>24 query chạy lượt 2: B0 141 · P 201 · PΔ 196 · P-gate 195"] --> V3["Bản 3 (Triệu, 05/12)<br/>Trí chốt 06/12"]
    V3 --> S0["S0 · Tick checklist §11<br/>Triệu ghi mức tiếp xúc<br/>khóa sha256"]
    V3 --> S1["S1 · Gán nhãn 198 + 40<br/>(Triệu, Trí)"]
    S0 --> S2["S2 · Code experiments/n_negative/<br/>negative_names_v3.json · notebook · README<br/>tự kiểm dữ liệu giả (Trí cho phép)"]
    S2 --> S5["S5 · Họ N trên Kaggle 2×T4<br/>N0-img · N0-rand · N+ · N±<br/>+ B0 · B2 · P · C6 · P+F cùng job"]
    S1 --> S3["S3 · O0: tổng hợp nhãn<br/>khóa oracle manifest (Q_ok, Q_change)"]
    S3 --> S4["S4 · O1 trên Kaggle<br/>O-true vs O-top1 (Q_change, Q_ok)<br/>O-true vs B0 (Q_ok)"]
    S2 --> S4
    S5 --> S6["S6 · Báo cáo kết quả + slide<br/>chính: N± − N0-img<br/>trạng thái PASS / FAIL / INSUFFICIENT"]
    S4 --> S6
```

*(GitHub và VS Code hiển thị được sơ đồ Mermaid. Nếu trình xem không hỗ trợ, đọc bảng tiến độ ở trên.)*

## Đường găng

**S0 → S2 → S5.** Họ N không cần nhãn nên không phải chờ S1. Nhánh O (S1 → S3 → S4) chạy song song và chỉ phục vụ chẩn đoán.

## Ước lượng công sức

| Bước | Người | GPU |
|---|---|---|
| S0 | Trí + Triệu khoảng 30–45 phút | — |
| S1 | Gán nhãn 198 crop + 40 đo đồng thuận | ✅ Đủ và khớp hash; Trí có phiếu qua chat (không phải app); đồng thuận 38/40, κ=0.8611 có giới hạn tiếp xúc | — |
| S2 | assistant 1–2 phiên; Triệu rà khoảng 1 giờ | — |
| S5 | Họ N + đối chứng cùng job T4 | ✅ Suy luận 07/12; chấm 09/12 đủ 60 query. Chính FAIL, ablation âm PASS, thực dụng FAIL; không đổi cấu hình | Nhóm rà báo cáo |
| S3 | O0 và khóa oracle manifest | ✅ Nguồn tốt 33/40; Q_ok 33/19 ảnh, Q_change 3/3 ảnh; khóa từ 198 nhãn Triệu | Triệu đưa file lên commit |
| S4 | O1 trên Kaggle | ⬜ Chưa chạy; manifest đã khóa, cần commit có thể tải và ghim ref mới theo runbook | Trí |
| S6 | Báo cáo và slide | 🟡 Đã có báo cáo O0/N riêng; O1 chưa có; báo cáo/slide chính chưa sửa | Nhóm rà; bổ sung O1 khi có |

## Luật chung (giữ từ PΔ)

- Mọi bước nạp mô hình chạy **Kaggle T4**. Máy cá nhân chỉ cắt ảnh, đọc JSON, tính metric.
- Hỏi Trí trước mỗi lần chạy, kể cả tự kiểm dữ liệu giả (AGENTS.md, quy tắc 4).
- Notebook ghim **mã commit**, không dùng tên nhánh.
- Script tự dừng nếu thư mục output đã có, hash bản khóa lệch hoặc kiểm parity lệch.
- Không sửa `.py` đã khóa hash, freeze v2, test, kết quả chính P+F. Không fit lại F.
- Sau mỗi bước: sửa bảng tiến độ ở trên, thêm mục WORKLOG, cập nhật `BAT_DAU_SESSION_MOI.md`, commit.
