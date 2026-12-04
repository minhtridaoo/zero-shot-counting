# Roadmap hướng thử tiếp sau PΔ: O (mẫu đúng) → N (negative prompting) — 04/12/2026

*Assistant (Claude) soạn. Đề xuất chi tiết: [reports/HUONG_THU_N_NEGATIVE_V2_20261204.md](../reports/HUONG_THU_N_NEGATIVE_V2_20261204.md) (bản 2, **chưa khóa**). Bản gốc của Triệu: [reports/TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md](../reports/TRIEU_KE_HOACH_NGHIEN_CUU_P_SAU_PDELTA_20261204.md). Kế hoạch cũ (đến 02/12): [KE_HOACH_HOAN_THANH_20261110.md](KE_HOACH_HOAN_THANH_20261110.md), đã xong phần chính.*

## Tiến độ (cập nhật live — sửa mỗi khi xong một việc)

*Cập nhật lần cuối: 04/12/2026 — mới lập kế hoạch.*

| Bước | Việc | Trạng thái | Ai làm tiếp |
|---|---|---|---|
| S0 | Trí duyệt bản 2 → khóa sha256 | ⬜ Chờ Trí đọc checklist §9 | Trí |
| S1 | Gán nhãn bước 1 (198 crop + 40 đo đồng thuận) | 🟡 Gói đã xuất 03/12, chờ người gán | Triệu (198), Trí (40) |
| S2 | Viết code `experiments/n_negative/` + tự kiểm dữ liệu giả | ⬜ Chờ S0 | assistant |
| S3 | O0: tổng hợp nhãn → Q_ok | ⬜ Chờ S1 | assistant |
| S4 | O1 trên Kaggle T4 → **cổng G1** | ⬜ Chờ S2, S3, Trí duyệt chạy | Trí |
| S5 | N0-img, N0-rand (+ N+, N± nếu G1 đạt) | ⬜ Chờ S4 | Trí |
| S6 | Phân tích → báo cáo kết quả, slide dự phòng / Future Work | ⬜ Chờ S5 | assistant, Triệu rà |

## Sơ đồ

```mermaid
flowchart TD
    PD["PΔ xong 04/12<br/>PΔ − P-gate = +0.02 [−0.08; +0.12]<br/>lợi ích chỉ do tắt lượt 2"] --> Q{"Nút thắt là gì?<br/>(a) lượt 2 không nhạy với mẫu<br/>(b) top-5 hiếm có mẫu tốt"}
    S0["S0 · Trí duyệt + khóa sha256 bản 2"] --> S2["S2 · Viết code experiments/n_negative/<br/>(máy cá nhân, dữ liệu giả)"]
    Q --> S1["S1 · Gán nhãn 198 crop (Triệu) + 40 (Trí)"]
    S1 --> S3["S3 · O0: tổng hợp nhãn → Q_ok<br/>(CPU, chạy một lần)"]
    S3 --> K{"Q_ok có ≥ 8 query?"}
    K -- "Không" --> B["Ghi kết luận (b): nguồn ứng viên thiếu<br/>O2 bbox người vẽ — chỉ nếu Trí duyệt"]
    K -- "Có" --> S4["S4 · O1 (Kaggle T4)<br/>O-true vs O-top1 vs B0, k = 1"]
    S2 --> S4
    S4 --> G1{"Cổng G1<br/>O-true − O-top1 ≤ −0.30<br/>và O-true không kém B0"}
    G1 -- "Đạt: lượt 2 nhạy với mẫu" --> NF["S5 · N0-img, N0-rand, N+, N±<br/>chính: N± − N0-img"]
    G1 -- "Không đạt: nghiêng (a)" --> NT["S5 · Chỉ N0-img, N0-rand<br/>chính: N0-img − B0"]
    B --> NT
    NF --> S6["S6 · Báo cáo kết quả + slide dự phòng / Future Work<br/>cột đối chiếu: B0, C6, P+F đã khóa"]
    NT --> S6
```

*(GitHub và VS Code hiển thị được sơ đồ Mermaid. Nếu trình xem không hỗ trợ, đọc bảng tiến độ ở trên.)*

## Ước lượng công sức

| Bước | Thời gian người | GPU |
|---|---|---|
| S0 duyệt | 20–30 phút | — |
| S1 gán nhãn | Triệu 2–3 giờ, Trí khoảng 30 phút | — |
| S2 code + tự kiểm | assistant, 1 phiên | — |
| S3 tổng hợp | vài phút | — |
| S4 O1 | Trí bấm chạy + tải kết quả khoảng 20 phút | Vài phút (cài môi trường 10–15 phút) |
| S5 N | như S4 | Vài phút |
| S6 báo cáo/slide | 1 phiên + Triệu rà | — |

Đường găng là **S1 (gán nhãn)**. S2 làm song song được với S1.

## Luật chung (giữ từ PΔ)

- Mọi bước nạp mô hình chạy **Kaggle T4**. Máy cá nhân chỉ cắt ảnh, đọc JSON, tính metric.
- Hỏi Trí trước mỗi lần chạy (AGENTS.md, quy tắc 4).
- Script tự dừng nếu thư mục output đã có, và tự dừng nếu hash bản khóa lệch.
- Không sửa `.py` đã khóa hash, freeze v2, test, kết quả chính P+F.
- Sau mỗi bước: sửa bảng tiến độ ở trên, thêm mục WORKLOG, cập nhật `BAT_DAU_SESSION_MOI.md`, commit.
