# Hướng thử PΔ — bản 2 (03/12/2026): chọn pseudo-exemplar bằng độ phân biệt với lớp đối chứng

- **Đồ án:** CS331 — CountGD++ trên ảnh nhiều loại vật, không huấn luyện lại.
- **Bản gốc:** [HUONG_THU_P_DELTA_20261202.md](HUONG_THU_P_DELTA_20261202.md) (Triệu, soạn bằng Codex, 02/12). Bản này giữ nguyên giao thức, đối chứng P-gate và cách khẳng định của bản gốc. Bản này **chỉ sửa 4 điểm**, ghi ở mục 0.
- **Trạng thái:** Trí đồng ý triển khai trong chat 03/12/2026 ("rồi triển khai giúp tôi"). File này được khóa bằng sha256 trong [PROTOCOL_LOCK.json](../experiments/p_delta/PROTOCOL_LOCK.json) **trước khi** chạy bất kỳ bước nào; mọi script kiểm hash này và dừng nếu file bị sửa. Lúc khóa **chưa có kết quả PΔ nào**. Bước 3 (lượt 2 trên GPU) vẫn cần Trí duyệt riêng sau bước 0.
- **Phạm vi:** chỉ dev v2. Không thay freeze v2 hoặc kết quả chính P+F đã khóa. Không thay báo cáo/slide chính.
- **Nhãn AI:** trợ lý AI (Claude) sửa từ bản gốc và từ dữ liệu trong repo. Trí và Triệu cần duyệt trước khi khóa.

## 0. Những gì đã sửa so với bản 02/12

| # | Bản gốc | Bản 2 | Mục |
|---|---|---|---|
| 1 | Chỉ ghi chung chung "assignment CLIP cứng làm MAE present tăng" | Dẫn cụ thể kết quả A_V (45 lớp, luật "lớp đích phải thắng"). Nêu lý do PΔ vẫn đáng thử và rủi ro fallback B0 theo nhóm lớp gần nghĩa | §2, §7 |
| 2 | Mức B: PΔ (không F) phải thắng C6 thêm 0.3 | Mức B: **PΔ+F** so với **P+F** và **B2+F**, dùng đúng bounds/ngưỡng F đã khóa, không chỉnh lại. C6 chỉ để tham khảo | §5.4 |
| 3 | Đi thẳng vào chạy GPU | Thêm **bước 0** không cần CountGD++: tính bộ chọn PΔ trên ứng viên và cosine đã lưu. Có luật dừng trước khi chạy GPU | §5.0 |
| 4 | Lỗi tên lớp `cigaretts`, `sheeps`; link trỏ máy cá nhân | Thêm bảng ánh xạ tên. Đổi mọi link sang đường dẫn tương đối trong repo | §3.2, §9 |

Theo yêu cầu của Trí (03/12), **các bước nặng chạy trên Kaggle 2×T4**, không chạy CPU máy cá nhân. Phân loại nhẹ/nặng ở §6.

## 1. Mục tiêu và câu hỏi nghiên cứu

*(Giữ nguyên bản gốc.)* P hiện kiểm crop có đủ giống tên lớp đích không. PΔ hỏi thêm: crop có giống lớp đích **hơn** các lớp đối chứng không.

Phép thử cần tách hai khả năng:

1. P chưa giúp vì cách chọn pseudo-exemplar chưa tốt.
2. Mẫu tốt hơn vẫn không giúp, vì lượt 2 dùng exemplar chưa tốt.

Không mặc định khả năng 1 đúng. Bớt chạy lượt 2 không phải bằng chứng chọn mẫu tốt hơn.

**Câu hỏi chính:** với cùng tập ứng viên lượt 1, PΔ có chọn được mẫu tốt hơn và giảm lỗi đếm so với P gốc và P-gate không?

**Câu hỏi thực dụng (sửa):** nếu PΔ cải thiện nhánh P, **PΔ+F** có tốt hơn P+F và B2+F (cùng F đã khóa) không?

## 2. Bằng chứng hiện có và giả thuyết

| Nội dung | Bằng chứng | Hàm ý |
|---|---|---|
| P lấy tối đa M=5 ứng viên, lọc cosine ≥ 0.20, chọn tối đa 3 theo thứ hạng CountGD++ | Mã `top_candidates`, `choose`, `ClipVerifier.score` trong [pseudo_clip_verifier.py](../experiments/countgdpp/pseudo_clip_verifier.py) | CLIP chỉ là cửa qua, không xếp hạng |
| P trùng bộ mẫu với B2 ở 108/120 query test và **48/60 query dev** | [pseudo_exemplars.json (test)](../results/countgdpp/p1_test_kaggle_t4_20261111_1430_posthoc_20261111/pseudo_exemplars.json). Số dev đếm từ `chosen` trong [candidates.jsonl](../results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5/candidates.jsonl) | P thường không đổi đầu vào lượt 2 |
| Trên dev, P chọn 3 mẫu ở 38 query, 1 mẫu ở 2 query, 0 mẫu ở 20 query. Có 41 query có ứng viên (198 crop; 180 crop thuộc 37 query có mặt). P vẫn chọn mẫu ở 3 query vắng mặt | Đếm từ `candidates.jsonl` dev | Kích thước thực của phần kiểm người và bước 0 |
| B2+F ≈ P+F trên test (5.70 vs 5.82); C6 có MAE thấp nhất | [KET_QUA_TEST_CUOI_20261111.md](KET_QUA_TEST_CUOI_20261111.md) | Không dùng test để chỉnh PΔ |
| N4: có exemplar sai lớp hoặc chứa nhiều vật | [RA_SOAT_TRIEU_N4_20261029.md](RA_SOAT_TRIEU_N4_20261029.md) (mẫu chọn có chủ đích) | Cần kiểm chất lượng mẫu trên toàn dev |
| **Thí nghiệm gần nhất (A_V, 22/11, dev):** luật "giữ khung khi lớp đích thắng cả 45 lớp MUCCA" áp lên **khung đếm** của P+F. Tỉ lệ khung đúng loại tăng 70.2% → 92.6%, nhưng đếm thiếu tăng 126 → 332, MAE có mặt 5.05 → 8.40 (Δ +3.35, CI [+1.43; +5.65]). Với A_Q, bước lọc bỏ 85 khung sai loại nhưng cũng bỏ 97 khung đúng | [XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md](XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md) | Xem đoạn dưới bảng |

**Vì sao PΔ vẫn đáng thử dù A_V thất bại.** A_V lọc **khung đếm**: bỏ một khung đúng là đếm thiếu một vật. PΔ chỉ chọn **1–3 exemplar** từ top-5: chỉ cần vài mẫu thật đúng, bỏ nhầm vài ứng viên đúng không gây đếm thiếu trực tiếp. Vì vậy với PΔ, **chọn trúng quan trọng hơn giữ đủ**. Luật mà A_V thấy quá chặt có thể phù hợp hơn ở vị trí này.

**Rủi ro chính rút từ A_V:** CLIP trên ô cắt nhỏ hay cho vật đúng "giống lớp gần nghĩa hơn". Khi đó PΔ không còn ứng viên nào, nên **fallback về B0** ở nhiều query. Tỉ lệ fallback được báo theo **siêu nhóm** đã có trong `super_categories` của [selection_meta.json](../experiments/countgdpp/dev_test_v2/selection_meta.json) (tableware, fruit, vehicle, animal, locks, stationery…). Các nhóm có nguy cơ cao:

- `pens` / `pencils` / `rulers`
- `keys` / `key holders` / `padlocks`
- `plates` / `bowls` / `cups` / `glasses`
- quả mọng và quả nhỏ: `blackberries`, `blueberries`, `raspberries`, `red currants`, `cherries`, `strawberries`, `grapes`
- `cars` / `trucks`, `motorbikes` / `bicycles`
- `goats` / `sheep` / `cows`

Nếu PΔ chủ yếu fallback, nó thành "B0 có điều kiện", không phải "chọn mẫu tốt hơn". Bước 0 (§5.0) và P-gate dùng để phát hiện chuyện này.

**Giả thuyết H-PΔ (giữ nguyên):** một số ứng viên qua ngưỡng 0.20 với lớp X nhưng giống lớp khác hơn. Kiểm margin và xếp theo margin có thể chọn mẫu tốt hơn. Đây là giả thuyết, chưa phải lời giải thích đã xác nhận.

## 3. Thiết kế PΔ

### 3.1. Giữ nguyên nguồn ứng viên

*(Giữ nguyên.)* Chạy lượt 1 như B0. Lấy tối đa **M = 5** ứng viên theo đúng `top_candidates` (điểm token > 0.23, xếp giảm dần, clamp tọa độ, đánh dấu khung suy biến). Giữ checkpoint, revision CLIP `3d74acf9…`, `crop_box` của [p4_clip_score.py](../experiments/countgdpp/p4_clip_score.py) (làm tròn + clamp, không đệm), mẫu câu `a photo of {prompt}`. Không mở rộng M.

### 3.2. Ngân hàng tên lớp đối chứng (sửa: thêm ánh xạ)

Dùng 45 tên lớp trong `class_mapping.json` của MUCCA 1.0 (sha256 `4a9daeae…`, cùng file đã dùng cho A_V). Với query X, tập đối chứng là 44 lớp còn lại: 𝒩(X) = 𝒱 \ {X}.

**Bảng ánh xạ tên (khóa trước khi chạy).** Ánh xạ này **đã có sẵn** trong `prompt_fix` của `selection_meta.json` (dùng khi rút dev/test 05/11); PΔ dùng lại đúng ánh xạ đó, không đặt ánh xạ mới:

| Tên trong `class_mapping.json` | Tên dùng cho CLIP và khớp query | Lý do |
|---|---|---|
| `cigaretts` | `cigarettes` | Lỗi chính tả trong metadata; query test viết `cigarettes` |
| `sheeps` | `sheep` | Sai số nhiều; query test viết `sheep` |
| 43 tên còn lại | giữ nguyên | — |

- Query chỉ ánh xạ vào lớp **trùng tên sau bảng trên**. Nếu không khớp, dừng kiểm cấu hình, không tự suy ra lớp. Trên dev, cả 33 tên query đều khớp.
- **Không gộp** tên gần nghĩa và không bỏ lớp sau khi xem kết quả. Các nhóm dễ nhầm ở §2 được báo riêng tỉ lệ fallback.
- `glasses` mơ hồ (ly hay kính mắt). Giữ nguyên tên gốc và ghi là rủi ro, không sửa.
- Chỉ đọc danh mục tên lớp. Không dùng lớp có mặt trong từng ảnh, GT count hay nhãn điểm.
- Cache cosine cũ (A_V) dùng chữ `cigaretts`/`sheeps`. Bước 0 phải **tính lại hai cột này** với tên đã sửa (§5.0).

Đây là thiết lập **biết trước bộ từ vựng MUCCA**. Phải công bố điều này.

### 3.3. Margin và chọn mẫu

*(Giữ nguyên.)* c(b,t) là cosine CLIP đã chuẩn hóa giữa crop b và câu `a photo of t`.

m(b,X) = c(b,X) − max_{Y ∈ 𝒩(X)} c(b,Y)

Ứng viên được nhận khi: valid(b), c(b,X) ≥ 0.20 và m(b,X) > 0.

Xếp theo margin giảm dần, hòa thì theo điểm CountGD++ giảm dần, vẫn hòa thì theo `proposal_id` tăng dần. Chọn tối đa 3. Nếu không có mẫu nào, trả B0. Nếu có, chạy lượt 2 với ngưỡng cuối 0.23.

Margin là chênh lệch cosine, không phải xác suất. margin > 0 chỉ nghĩa là X đứng đầu trong ngân hàng tên lớp.

### 3.4. Mã giả

*(Giữ nguyên bản gốc §3.4.)*

## 4. Đối chứng

*(Giữ nguyên.)*

| Biến thể | Định nghĩa | Vai trò |
|---|---|---|
| B0 | Một lượt | Mốc không exemplar |
| P gốc | M=5, cosine ≥ 0.20, top-3 theo CountGD++ | Mốc trực tiếp |
| PΔ | §3 | Cần kiểm |
| P-gate | Cùng số mẫu k với PΔ trên từng query; k=0 trả B0; k>0 lấy k ứng viên **đầu tiên trong danh sách P nhận** (hợp lệ, cosine ≥ 0.20) theo thứ hạng CountGD++. Vì tập PΔ nhận nằm trong tập P nhận nên luôn đủ k | Tách "chọn mẫu nào (margin)" khỏi "có chạy lượt 2 không / mấy mẫu"; P-gate và PΔ chỉ khác nhau ở bước margin |
| **P+F, B2+F, PΔ+F, P-gate+F** (sửa) | Áp **F của cấu hình chính** (bounds `countgd` [0.2306, 0.9821], `clip` [0.1228, 0.3354], ngưỡng 0.6042 trong [freeze_v2_20261111.json](../results/countgdpp/freeze_v2_20261111.json)) lên đầu ra từng biến thể. Không chỉnh lại | Mức B thực dụng |
| C6 = B0+F | F đã khóa của C6 | Chỉ tham khảo |

Cách đọc (giữ nguyên):

- PΔ tốt hơn P nhưng không hơn P-gate: lợi ích có thể chỉ do bớt chạy lượt 2.
- PΔ tốt hơn cả P-gate và mẫu tốt hơn: phù hợp giả thuyết chọn mẫu có ích, nhưng chỉ trên dev.
- PΔ ngang B0 vì gần như luôn fallback: chưa sửa được cách dùng exemplar.

Không tách "lọc bằng margin" với "xếp bằng margin" trong lần thử đầu.

## 5. Bản đề xuất pre-declare

> Bản nháp để Trí và Triệu chốt trước khi chạy. Các mức 0.3 vật/query, 10 điểm phần trăm và 90% là ngưỡng thực dụng nhóm đặt, không lấy từ paper.

### 5.0. Bước 0 — mô phỏng bộ chọn, không chạy CountGD++ (mới)

**Mục đích:** biết PΔ có thực sự đổi đầu vào lượt 2 không, **trước khi** tốn GPU chạy lượt 2.

**Đầu vào (đã có):**

- Ứng viên top-5 và lựa chọn của P/B2: [candidates.jsonl](../results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5/candidates.jsonl) (60 query, 198 crop).
- Cosine 45 tên cho mọi khung B0 dev: [clip_cosines.json](../results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json). Cùng `crop_box`, cùng model/revision, lệch tối đa 1.37e-06 so với Kaggle.

**Khớp cache:** đối chiếu tọa độ ứng viên với khung B0 trong bundle, sai số < 1e-3 px. Đọc thử (không chạy mô hình) cho thấy **188/198 ứng viên khớp, 10 không khớp**, và cache dùng chữ `cigaretts`/`sheeps`.

**Cách làm đã chốt (03/12):** để mọi cosine đến từ một lần tính, bước 0 **tính lại cả 198 crop × 45 tên đã sửa trên Kaggle T4** (vài giây trên GPU), cùng model/revision, `crop_box`, mẫu câu và cách batch như `ClipVerifier`. Cache cũ chỉ dùng để kiểm. Hai phép kiểm, lệch thì dừng và không ghi số:

- **K1:** cosine với tên đích khớp `clip_cosine` đã lưu trong `candidates.jsonl` (< 1e-3), cả 198 crop.
- **K2:** với 188 crop khớp cache, cosine của 43 tên không đổi chính tả khớp cache 22/11 (< 1e-3).

Script: `experiments/p_delta/step0_clip_scores.py` (CLIP) rồi `experiments/p_delta/simulate_selector.py` (chỉ đọc JSON, in quyết định).

**Đầu ra:** cho mỗi query:

- danh sách ứng viên, cosine đích, lớp đối chứng mạnh nhất, margin;
- mẫu PΔ chọn, k, lý do loại hoặc fallback;
- mẫu P-gate chọn;
- PΔ có trùng bộ mẫu với P không.

Tổng hợp gồm: tỉ lệ fallback (tổng và theo nhóm dễ nhầm ở §2), phân bố k 0/1/2/3, số query PΔ ≠ P, số query PΔ ≠ P-gate.

**Luật dừng/chạy tiếp (khóa trước):** mẫu số là **41 query dev có ít nhất một ứng viên**. Query không có ứng viên luôn trùng nhau nên không tính.

| Kết quả bước 0 | Quyết định |
|---|---|
| PΔ trùng bộ mẫu với P ở **≥ 37/41 query (≥ 90%)** | **Dừng.** Không chạy GPU. Kết luận: "trên dev, đối chiếu lớp không đổi đầu vào lượt 2 đủ để kiểm" |
| PΔ fallback ở **≥ 90% query có mặt có ứng viên** (≥ 34/37) | **Dừng.** PΔ gần như là B0. Báo như một kết quả âm |
| PΔ ≠ P-gate ở **< 5 query** | Dừng: không tách được "chọn mẫu" khỏi "bật/tắt lượt 2" |
| Ngoài ba trường hợp trên | Chạy bước 3 (lượt 2 trên Kaggle 2×T4) |

Bước 0 **không** dùng nhãn kiểm người hay GT để quyết định.

### 5.1. Dữ liệu và điều kiện chạy

*(Giữ nguyên bản gốc, sửa dòng máy.)*

| Hạng mục | Quy định |
|---|---|
| Tập dùng | Dev v2: 20 ảnh, 60 query |
| Không dùng | Test v2, p4_unseen_v1, 300 ảnh FSC-147 |
| Tham số | M=5; cosine ≥ 0.20; margin > 0; ≤ 3 mẫu; ngưỡng giữ nguyên. Không có lưới tham số |
| Máy (sửa) | **Kaggle 2×T4** cho mọi bước chạy mô hình. Cùng notebook, checkpoint, revision và code snapshot cho mọi biến thể |
| Kiểm tái lập | B0 và P chạy lại trên Kaggle phải khớp `predictions` dev cũ. Lệch thì dừng |
| Output | Thư mục mới `results/countgdpp/p_delta_dev_kaggle_2xt4_<stamp>/`. Không ghi đè gì cũ |
| Vai trò dev | Thăm dò. Dev đã dùng để chọn cấu hình nên không phải xác nhận độc lập |

### 5.2. Kiểm chất lượng exemplar bằng người

*(Giữ nguyên, thêm số thực tế.)* Kiểm **toàn bộ 198 crop** ứng viên dev: 180 crop thuộc 37 query có mặt, 18 crop thuộc 4 query vắng mặt. Người kiểm thấy crop, ảnh gốc có vẽ khung, tên lớp. Người kiểm không thấy điểm CLIP, margin, thứ hạng hay biến thể nào chọn crop. Thứ tự crop xáo ngẫu nhiên (seed 331).

Nhãn: `single_target`, `wrong_class`, `multi_object`, `uncertain` (định nghĩa như bản gốc).

Cách làm đã chốt (03/12): `experiments/p_delta/export_blind_crops.py` xuất gói gán nhãn (`label_tool.html` + ảnh) và file khóa `blind_key.json` để riêng. Mỗi crop hiện 3 hình: ô cắt đúng như mô hình thấy, vùng quanh khung, cả ảnh. Triệu gán toàn bộ 198 crop. Trí gán lại 40 crop định sẵn (seed 332) để báo Cohen's κ; không sửa nhãn theo κ. Người gán không mở `blind_key.json`, `candidates.jsonl` hay kết quả bước 0 trước khi nộp nhãn. Tổng hợp bằng `experiments/p_delta/summarize_human_eval.py`.

Chỉ số báo cùng nhau: chất lượng mẫu được chọn, độ phủ nguồn ứng viên, độ phủ bộ chọn, mức can thiệp, query vắng mặt (như bản gốc §5.2).

Nhãn người **chỉ dùng để đánh giá**, không đưa vào bộ chọn.

### 5.3. Chỉ số kết quả đếm

*(Giữ nguyên.)* MAE toàn bộ, MAE có mặt, FPR và số đếm trung bình ở query vắng mặt, MAE theo cặp dễ nhầm/khác hẳn, đếm thừa/thiếu, thời gian, tỉ lệ chạy lượt 2, bộ nhớ GPU đỉnh. CI là paired bootstrap theo ảnh (20 ảnh, 5000 lần, seed 331), ghi rõ là thăm dò.

### 5.4. Tiêu chí thành công (sửa Mức B)

**Mức A — có tín hiệu sửa được nhánh P** (giữ nguyên), cần đủ cả ba:

1. MAE PΔ thấp hơn cả P gốc và P-gate ít nhất **0.3**.
2. MAE có mặt và FPR vắng mặt không cao hơn P gốc và P-gate.
3. Tỉ lệ `single_target` trong mẫu được chọn tăng ít nhất **10 điểm phần trăm** so với P gốc, và độ phủ bộ chọn ở query có mặt không giảm.

**Mức B — có tín hiệu thực dụng (sửa):** ngoài Mức A, cả hai điều sau phải đúng, **dùng F của cấu hình chính đã khóa, không chỉnh lại**:

1. MAE **PΔ+F** thấp hơn cả **P+F** (dev 3.53) và **B2+F** (dev 3.73) ít nhất 0.3.
2. MAE có mặt và FPR vắng mặt của PΔ+F không cao hơn P+F và B2+F.

C6 (dev 4.02) chỉ báo kèm. **Không** đặt điều kiện thắng C6: PΔ không có F đứng trên nền yếu hơn nhiều (B2 dev 9.15, B0 dev 6.28), nên so PΔ với C6 là so khác loại.

Ghi chú: F được chọn trên đầu ra tau0.200 của P. Áp nguyên F này lên PΔ là có lợi cho P+F. Đây là lựa chọn bảo thủ, đã ghi trước.

Nếu mẫu được chọn quá ít khiến tỉ lệ chất lượng không xác định, không coi là đạt; báo là biến thể chủ yếu fallback.

Bảng cách kết luận trung thực: giữ nguyên bản gốc §5.4. Thêm một dòng:

| Bước 0 dừng vì PΔ ≈ P hoặc PΔ ≈ B0 | "Đối chiếu lớp bằng CLIP trên top-5 không đổi được đầu vào lượt 2". Kết hợp với kiểm người để nói lỗi nằm ở nguồn ứng viên, bộ chọn hay lượt 2 |

## 6. Kế hoạch triển khai và máy chạy (sửa)

| Việc | Nặng/nhẹ | Máy |
|---|---|---|
| Chốt giao thức, bảng ánh xạ tên | — | — |
| Viết script mới (bước 0, xuất crop mù, runner PΔ/P-gate). Không sửa `.py` cũ | — | — |
| Xuất 198 crop mù (chỉ cắt ảnh, không mô hình) | Nhẹ | Máy cá nhân được |
| Gán nhãn người | — | Người |
| Bước 0: tính CLIP 198 crop × 45 tên (kiểm K1, K2), rồi mô phỏng bộ chọn | Có nạp CLIP | **Kaggle 2×T4** (cùng môi trường gốc, tránh lỗi torch/TF trên máy Triệu như 22/11) |
| Bước 3: CountGD++ lượt 1 + lượt 2 cho B0, P, PΔ, P-gate | Nặng | **Kaggle 2×T4**: chia 20 ảnh thành 2 phần 10 ảnh, mỗi GPU một tiến trình (`CUDA_VISIBLE_DEVICES=0/1`) |
| Áp F đã khóa, tính metric/bootstrap trên output đã lưu | Nhẹ (chỉ đọc JSON) | Máy cá nhân hoặc ngay trong notebook Kaggle |

Không cần checkpoint mới. Thời gian ước tính 1–2 ngày công, chưa gồm chờ GPU. Chưa có số đo thời gian thực của PΔ.

Mỗi query lưu tối thiểu: proposal ID, box, điểm CountGD++, cosine đích, lớp đối chứng mạnh nhất và cosine, margin, mẫu được chọn, lý do loại/fallback, có chạy lượt 2 không, output cuối.

## 7. Rủi ro và giới hạn

*(Giữ nguyên 8 mục bản gốc, thêm 2 mục.)*

9. **Fallback hàng loạt ở nhóm gần nghĩa** (bằng chứng A_V, §2). Báo tỉ lệ fallback theo nhóm.
10. **F đã khóa không chọn cho PΔ.** Mức B có thể bất lợi cho PΔ+F. Chấp nhận điều này để không chỉnh thêm trên dev.

## 8. Cơ sở khoa học và mức độ mới

*(Giữ nguyên bản gốc §8: CountGD++, VA-Count.)*

## 9. Nguồn nội bộ (sửa: đường dẫn tương đối)

- [Bản gốc PΔ 02/12](HUONG_THU_P_DELTA_20261202.md)
- [Bộ tạo ứng viên và CLIP verifier](../experiments/countgdpp/pseudo_clip_verifier.py) — không sửa
- [Runner P hai lượt](../experiments/countgdpp/run_b2_verified_pseudo.py) — không sửa
- [Freeze v2](../results/countgdpp/freeze_v2_20261111.json) — chỉ đọc
- [Kết quả dev D9](DEV_V2_D9_KET_QUA_20261111.md)
- [Kết quả test cuối](KET_QUA_TEST_CUOI_20261111.md) — chỉ bối cảnh
- [Hậu kiểm exemplar test](../results/countgdpp/p1_test_kaggle_t4_20261111_1430_posthoc_20261111/pseudo_exemplars.json)
- [Ứng viên dev](../results/countgdpp/p1_dev_kaggle_t4_20261111_1203_m5/candidates.jsonl)
- [Cosine 45 tên trên dev](../results/countgdpp/xy_clip_assign_dev_20261122_1755/clip_cosines.json)
- [Rà soát N4](RA_SOAT_TRIEU_N4_20261029.md)
- [Kết quả gán CLIP trên dev](XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md) và [khai báo](../experiments/xy_clip_assign/KHAI_BAO_TRUOC_XY_CLIP_20261122.md)

Kế hoạch triển khai từng bước và checklist duyệt: [KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md](KE_HOACH_P_DELTA_VA_THUYET_TRINH_20261203.md).
