# Roadmap hướng thử tiếp sau PΔ: O (chẩn đoán mẫu) + N (negative prompting gốc)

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

*Cập nhật lần cuối: 06/12/2026 (tối) — đã viết code, khóa giao thức, tự kiểm dữ liệu giả PASS. Chờ Trí chạy Kaggle `MODE="n"`.*

| Bước | Việc | Trạng thái | Ai làm tiếp |
|---|---|---|---|
| S0 | Chốt hướng | ✅ Trí chốt bản 3 (06/12) | — |
| S0 | Khóa sha256 | ✅ `experiments/n_negative/PROTOCOL_LOCK.json` (06/12 18:01), commit `c0a55b7`. Mặc định áp dụng: bảng đồng nghĩa rỗng, ngân sách 60 phút/chế độ | — |
| S0 | Tick checklist §11 bản 3; Triệu ghi mức tiếp xúc với `blind_key.json` | ⬜ Chờ. Không chặn chạy N; mức tiếp xúc bắt buộc trước S3 | Trí, Triệu |
| S1 | Gán nhãn 198 crop + 40 đo đồng thuận | 🟡 Triệu khóa local 198/198 (08/12, chỉ công bố hash: `reports/TRIEU_LABEL_COMMITMENT_20261208.json`). **Trí nộp 40/40 (09/12)**: `labels_subset.csv` sha256 `f295cbd04156…`, đã đưa vào repo. Còn: phiếu nộp của Trí; Triệu đưa `labels.csv` + phiếu nộp vào repo | Trí (phiếu nộp), Triệu (labels.csv) |
| S2 | Code `experiments/n_negative/` + `negative_names_v3.json` + notebook + README; tự kiểm dữ liệu giả | ✅ Xong 06/12; `selftest_fake.py` PASS (dựng lại B0 6.28, B2 9.15, P 8.85, C6 4.02, P+F 3.53). Chưa chạy được phần GPU | Triệu rà diff (không chặn) |
| S5 | Họ N + B0/B2/P/C6/P+F trên Kaggle 2×T4 | 🟡 **Triệu đã chạy suy luận 07/12** (trước khi nộp nhãn, output giữ kín, chưa chấm). Còn: Triệu đưa zip kết quả vào repo → assistant chấm. Ghi chú cũ:: notebook `experiments/n_negative/kaggle_n_negative_dev.ipynb`, `MODE="n"`, `REPO_REF=c0a55b7` (đã điền) | **Triệu** (Trí nhờ, 06/12), **sau khi nộp nhãn**: [HANDOFF/GIAO_VIEC_TRIEU_CHAY_N_20261206.md](../HANDOFF/GIAO_VIEC_TRIEU_CHAY_N_20261206.md) |
| S3 | O0: tổng hợp nhãn, dựng + khóa `oracle_manifest_v3.json` (Q_ok, Q_change) | ⬜ Chờ S1 | assistant |
| S4 | O1 trên Kaggle (O-top1, O-true, B0) | ⬜ Chờ S2, S3 | Trí |
| S6 | Báo cáo kết quả + slide dự phòng | ⬜ Chờ S4, S5 | assistant, Triệu rà |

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
| S1 | Triệu 2–3 giờ, Trí khoảng 30 phút | — |
| S2 | assistant 1–2 phiên; Triệu rà khoảng 1 giờ | — |
| S5 | Trí bấm chạy + tải kết quả | Trần 60 phút suy luận (chưa đo) |
| S3 | vài phút | — |
| S4 | như S5 | Trần 60 phút |
| S6 | assistant 1 phiên + Triệu rà | — |

## Luật chung (giữ từ PΔ)

- Mọi bước nạp mô hình chạy **Kaggle T4**. Máy cá nhân chỉ cắt ảnh, đọc JSON, tính metric.
- Hỏi Trí trước mỗi lần chạy, kể cả tự kiểm dữ liệu giả (AGENTS.md, quy tắc 4).
- Notebook ghim **mã commit**, không dùng tên nhánh.
- Script tự dừng nếu thư mục output đã có, hash bản khóa lệch hoặc kiểm parity lệch.
- Không sửa `.py` đã khóa hash, freeze v2, test, kết quả chính P+F. Không fit lại F.
- Sau mỗi bước: sửa bảng tiến độ ở trên, thêm mục WORKLOG, cập nhật `BAT_DAU_SESSION_MOI.md`, commit.
