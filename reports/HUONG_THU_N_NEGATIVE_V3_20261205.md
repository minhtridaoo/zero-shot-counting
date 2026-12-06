# Kế hoạch O → N bản 3: kiểm tác dụng của exemplar và thử negative prompting gốc

- **Gửi:** Trí và Triệu.
- **Ngày:** 05/12/2026.
- **Trạng thái:** **Bản đề xuất để duyệt — chưa khóa giao thức, chưa triển khai hoặc chạy thí nghiệm O/N.**
- **Phạm vi:** Một họ hướng cải tiến N; O là phần chẩn đoán P. Không thêm hướng thứ hai trong bản này.
- **Nhãn AI:** Codex soạn theo yêu cầu của Triệu, dựa trên bản O → N v2, artifact PΔ và rà soát ngày 05/12. Trí/Triệu kiểm duyệt nội dung học thuật và quyết định triển khai; tài liệu không thay chữ ký hay phê duyệt của người.
- **Mốc nguồn:** Repo tại commit [0d5086f](https://github.com/minhtridaoo/zero-shot-counting/commit/0d5086fff07c0452ddb0c92151f4bc365ebca3fe). Bản này kế thừa [O → N v2](https://github.com/minhtridaoo/zero-shot-counting/blob/0d5086f/reports/HUONG_THU_N_NEGATIVE_V2_20261204.md), không sửa các bản đã lưu hoặc giao thức PΔ đã khóa.
- **Tên file đề nghị trong repo:** reports/HUONG_THU_N_NEGATIVE_V3_20261205.md. File hiện tại chỉ là tài liệu bàn giao; chưa đưa lên GitHub.

## 1. Quyết định của bản 3

**Giữ một hướng N gồm N0-img, N0-rand, N+ và N±. Dùng O1 để hiểu tác dụng của mẫu đúng; không dùng kết quả O1 để bác bỏ hoặc tự động hủy N±.**

O1 thử mẫu dương trong điều kiện không có negative prompt. N± kiểm thêm tương tác với tên và exemplar âm. Hai phép thử liên quan nhưng không tương đương.

Phạm vi mặc định đề nghị duyệt là **chạy đủ họ N**, sau khi các kiểm kỹ thuật đạt. Nếu nguồn lực không đủ, nhóm phải thu hẹp phạm vi bằng phiên bản/ghi nhận khóa mới **trước khi xem outcome O/N**. Không dùng việc N± chưa chạy để kết luận hướng này thất bại; cũng không đổi so sánh chính sang một nhánh thuận lợi sau khi xem kết quả.

### Các thay đổi so với v2

| Nội dung | Bản 3 |
|---|---|
| G1 gộp tác dụng thay mẫu và khả năng vượt B0 | Tách thành hai phép đọc độc lập: thay mẫu có giúp không; lượt hai với mẫu đúng có đáng dùng so với B0 không |
| G1 không đạt thì loại N+/N± | Bỏ cổng này. O1 không quyết định có chạy họ N hay không |
| Coverage Q_ok/37 | Báo cả **Q_ok/40** trên mọi query present và **Q_ok/37** trên query present có ứng viên |
| Chỉ đánh giá O1 trên Q_ok | Thêm **Q_change**, xác định trước chạy từ nhãn và proposal_id, để đo can thiệp thực sự thay mẫu |
| Q_ok < 8 thì kết luận nguồn là nút thắt | Chỉ coi là dấu hiệu coverage hạn chế và mẫu chẩn đoán nhỏ; không xác lập nguyên nhân duy nhất |
| N0-img − N0-rand được gọi là đo “rò thông tin” | Gọi là so sánh **độ liên quan của tên âm**; công bố khác biệt điều kiện đầu vào |
| So sánh chính N thay đổi theo G1 | Cố định **ΔMAE(N± − N0-img)** trước chạy |
| Dự báo N từ tốc độ/VRAM PΔ | Số PΔ chỉ là tham khảo; đo N riêng |
| Dẫn quy tắc từ nhiều tài liệu | Ghi lại quy tắc cần triển khai trong chính v3 để tránh nhập nhằng |

## 2. Bằng chứng hiện có và câu hỏi còn mở

### 2.1. Kết quả PΔ đã xác minh được từ artifact

| So sánh trên dev | ΔMAE và CI 95% theo ảnh đã lưu | Kết luận được phép |
|---|---|---|
| PΔ − P | −1.65 [−3.30; −0.25] | PΔ tốt hơn P trên dev này |
| PΔ − P-gate | +0.0167 [−0.0833; +0.1167] | Không đạt lợi ích −0.30 đã khai báo so với đối chứng khớp gate và k |
| PΔ − B0 | +0.9167 [+0.0667; +1.9167] | Vẫn kém cách không dùng lượt hai |
| PΔ+F − P+F | +0.7333 [−0.1333; +1.6667] | Không đạt tiêu chí thay pipeline; CI chứa 0 nên không khẳng định kém hơn chắc chắn ở mức 95% |

Nguồn: [báo cáo PΔ](https://github.com/minhtridaoo/zero-shot-counting/blob/0d5086f/reports/P_DELTA_DEV_KET_QUA_20261204.md), [result.json](https://github.com/minhtridaoo/zero-shot-counting/blob/0d5086f/results/countgdpp/p_delta_dev_kaggle_2xt4_20261204_0032_eval/result.json). CI trên là kết quả đã lưu, không phải lần bootstrap mới của v3.

Rà soát 05/12 đã đối chiếu 18/18 file khớp hash; B0/B2/P khớp prediction nguồn ở 60/60 query. Phân rã từ prediction:

- Tổng lỗi tuyệt đối P → PΔ: 531 → 432, giảm 99.
- 16 query PΔ quay về B0 đóng góp 94/99, khoảng **95% mức giảm ròng**.
- 24 query vẫn chạy lượt hai: tổng lỗi B0 = 141, P = 201, PΔ = 196, P-gate = 195.
- PΔ và P-gate cùng count ở 50/60 query, nhưng 36 query trong đó cùng fallback theo thiết kế. Trên query thật sự chạy lượt hai, tỷ lệ là **14/24**.

**Diễn giải dùng trong v3:** Phần lớn lợi ích của PΔ đến từ bỏ lượt hai; lựa chọn theo margin chưa có lợi ích bổ sung so với đối chứng gate/k. Chưa biết các exemplar thay thế có tốt hơn theo nhãn người hay không. Không suy “chọn mẫu nào cũng như nhau” từ count gần bằng.

### 2.2. Câu hỏi nghiên cứu

| Mã | Câu hỏi | Phép kiểm |
|---|---|---|
| RQ-O0 | Top-5 lượt một có mẫu đúng/đơn vật không, và các selector có chọn được không? | Nhãn 198 crop hiện có, coverage và chất lượng selector |
| RQ-O1 | Khi giữ k=1, thay top-1 bằng mẫu được người xác nhận có giảm lỗi không? | O-true so O-top1; đọc riêng Q_change và Q_ok |
| RQ-O-use | Với mẫu đúng, lượt hai có tốt hơn B0 không? | O-true so B0 trên cùng query |
| RQ-Ntext | Tên âm phù hợp với ảnh có giúp hơn B0 và tên âm ngẫu nhiên không? | N0-img, N0-rand, B0 |
| **RQ-Nvisual** | Thêm pseudo-exemplar dương/âm có giúp hơn chỉ tên âm, và exemplar âm có tác dụng bổ sung không? | **N± − N0-img**; ablation N± − N+ |
| RQ-use | Họ N có đạt giá trị thực dụng so với C6 và P+F đã khóa không? | So cùng job/nền tảng, giữ nguyên F |

Các nguyên nhân thiếu mẫu tốt, selector chưa phân biệt được mẫu, cách lượt hai sử dụng mẫu và sai lệch score có thể **cùng tồn tại**. Không bắt mọi kết quả phải thuộc duy nhất một nguyên nhân.

## 3. Cơ sở khoa học và tính mới

**CountGD++: Generalized Prompting for Open-World Counting**, Niki Amini-Naieni và Andrew Zisserman, CVPR 2026. Đã đọc toàn bộ [PDF v2, 20 trang gồm phụ lục](https://arxiv.org/pdf/2512.23351v2) ở bước nghiên cứu trước. §3–4 mô tả negative text/visual prompts và cách sinh pseudo-exemplar dương/âm. Bảng 2–3 cho thấy hiệu quả trong các điều kiện có thêm loại prompt, nhưng có visual exemplar được cung cấp hoặc synthetic exemplar; không dùng số paper để dự báo mức giảm MAE trên MUCCA.

**Zero-shot Object Counting with Good Exemplars**, Huilin Zhu, Jingling Yuan, Zhengwei Yang, Yu Guo, Zheng Wang, Xian Zhong và Shengfeng He, ECCV 2024. Đã đọc toàn bộ [PDF v2, 23 trang gồm phụ lục](https://arxiv.org/pdf/2407.04948v2). Bài cung cấp cơ sở tách chất lượng exemplar khỏi độ tương đồng lớp, nhưng bộ kiểm một vật có huấn luyện và còn vấn đề xác minh checkpoint. **P-S tiếp tục hoãn**, không nằm trong các phép chạy của v3.

Hướng N là kiểm chứng khả năng **đã có trong CountGD++**, không phải đóng góp mới về thuật toán positive/negative exemplar. Đóng góp khả dĩ của nhóm là thử có đối chứng trên ảnh nhiều loại, phân tích khi nào exemplar giúp/hại và nêu đúng phạm vi.

## 4. Dữ liệu, nhãn và ràng buộc chung

- **Tập duy nhất cho phép trong bản này:** dev_test_v2, 20 ảnh/60 query; 40 present, 20 absent; 14 ảnh cặp dễ nhầm, 6 ảnh cặp khác hẳn theo metadata đã có.
- Dev đã được dùng để chọn F và nhiều phép thử. Mọi kết quả mới là **thăm dò trên dev tái sử dụng**, dù kế hoạch được khai báo trước.
- Không chạy lại test, không dùng p4_unseen_v1 để chọn mẫu, chỉnh tham số hoặc quyết định cấu hình.
- Không huấn luyện, không thay checkpoint, freeze v2, prediction gốc, code đã khóa hash hoặc kết quả chính.
- B0/B2/P và họ N cần so sánh phải có output trong cùng job/nền tảng. Nếu chia 2×T4, các nhánh của cùng query chạy trên cùng shard; không trộn số A2000 với T4.
- Mọi nhãn/count/GT chỉ được evaluator đọc. Runner N chỉ nhận ảnh, tên query và danh sách tên âm đã khóa. Runner O được nhận exemplar từ nhãn người, nhưng output phải tách riêng và ghi rõ đây là chẩn đoán có thông tin đúng.
- Với nhãn nghi vấn: khóa cách gắn cờ/xử lý trước output mới; báo độ nhạy nếu có. Không sửa nhãn theo nhánh cho kết quả thuận lợi.

### Gói gán nhãn được dùng lại

Gói HANDOFF/p_delta_label_package_20261203_1651.zip gồm **198 crop**, thuộc 41 query có ứng viên: 37 present và 4 absent. Triệu gán 198 crop, Trí gán 40 crop đối chiếu theo gói hiện hành; không mở đợt 300 crop mới.

Giữ bốn nhãn single_target / wrong_class / multi_object / uncertain. single_target đủ để định nghĩa mẫu cho O1. Các nhãn này **không tách đầy đủ hai trục đúng lớp và đúng một vật**, nên không dùng chúng để phân rã nhân quả sâu hơn mức dữ liệu cho phép.

Người gán nhãn không xem khóa hoặc đối chiếu crop với lựa chọn/output phương pháp trước khi nộp. Nếu đã xem thông tin có thể làm mất tính mù, ghi rõ mức tiếp xúc; không gọi một lần đánh giá là mù khi không còn đáp ứng điều kiện. Chỉ mở bảng nối crop–proposal sau khi nhãn đã nộp và khóa.

## 5. Nhánh O — kiểm nguồn mẫu và tác dụng của mẫu đúng

### 5.1. O0: tổng hợp nhãn và khóa tập con

Dùng công cụ tổng hợp hiện có sau khi nhãn hoàn tất, kèm selection.jsonl của bước 0 PΔ. Không chỉnh script PΔ đã khóa; nếu cần xuất thêm tập con thì tạo công cụ mới chỉ đọc nhãn đã khóa.

Định nghĩa:

| Tập | Định nghĩa, chỉ dùng thông tin có trước output O |
|---|---|
| Q_present | 40 query có mặt theo manifest |
| Q_cand | 37 query present có ứng viên trong top-5 nguồn |
| Q_ok | Query present có ít nhất một bbox hợp lệ được gán single_target trong top-5 |
| Q_change | Query trong Q_ok mà proposal_id của O-true khác proposal_id của O-top1 |
| Q_same | Q_ok trừ Q_change; hai cấu hình dùng cùng một mẫu |

Phải xuất cả:

- Coverage toàn pipeline = |Q_ok| / **40**.
- Coverage có điều kiện đã có ứng viên = |Q_ok| / **37**.
- n query và **n ảnh riêng biệt** của Q_ok, Q_change, Q_same.
- Tử/mẫu số chất lượng và coverage của P, PΔ, P-gate; uncertain giữ trong mẫu số chất lượng nghiêm ngặt.
- Đồng thuận trên 40 crop và các ca chưa chắc; không tự gán uncertain thành single_target.

Khóa manifest O gồm query_id, image_id, proposal_id, bbox, rank và lý do đủ điều kiện **trước chạy O1**. Nhãn người không được chuyển sang runner N.

### 5.2. O1: ba cấu hình, cùng k và cùng điều kiện

Trên toàn Q_ok:

| Cấu hình | Đầu vào |
|---|---|
| O-top1 | Ảnh + tên đích + đúng **1** bbox hợp lệ có rank CountGD nhỏ nhất trong top-5, không lọc CLIP hoặc dùng nhãn để chọn |
| O-true | Cùng ảnh/tên đích + đúng **1** bbox single_target có rank CountGD nhỏ nhất trong top-5 |
| B0 | Cùng ảnh/tên đích, không exemplar, không negative prompt |

Giữ ngưỡng cuối 0.23, preprocessing/checkpoint hiện có và seed 42. Lượt hai của mỗi cấu hình khôi phục RNG về cùng trạng thái sau lượt một. Nếu hai mẫu giống hệt thì dùng cache, ghi cờ; không coi đó là một can thiệp đã thay mẫu.

**So sánh chẩn đoán chính của O1:** Δ_select = MAE(O-true) − MAE(O-top1) trên **Q_change**. Đây là tập thực sự thay exemplar, được xác định trước outcome.

**Hai so sánh bổ sung bắt buộc:**

- O-true − O-top1 trên **Q_ok**, để biết lợi ích nếu áp cách chọn này cho toàn bộ query đủ điều kiện.
- Δ_use = O-true − B0 trên **Q_ok**, để biết lượt hai với mẫu đúng có đáng dùng so với một lượt không.

Tín hiệu thực dụng đề xuất: Δ_select ≤ −0.30. Đọc Δ_use ≤ 0 độc lập; không gộp thành kết luận về nguyên nhân.

| Quan sát | Được kết luận |
|---|---|
| Δ_select đạt mức giảm, nhưng Δ_use > 0 | Thay mẫu có tín hiệu hữu ích trong can thiệp này, nhưng chưa đủ để lượt hai vượt B0 |
| Δ_select đạt và Δ_use ≤ 0 | Có tín hiệu cho cả tác dụng thay mẫu và giá trị so B0 trên tập con được kiểm |
| Δ_select không đạt | Chưa đạt mức cải thiện đã đặt trong can thiệp top-5, k=1; chưa xác lập nguyên nhân và chưa bác bỏ exemplar nói chung |
| Q_change rỗng | Không có can thiệp thay mẫu thực sự; không thể dùng O1 để đo tác dụng sửa mẫu |
| Q_ok rỗng | O1 không thực hiện được với nguồn top-5; báo coverage 0, không suy mô hình không dùng được exemplar |

Nếu 0 < |Q_ok| < 8, vẫn có thể chạy đúng các query đó trong phạm vi đã duyệt, nhưng báo mẫu nhỏ và n ảnh; **8 không phải ngưỡng power**. Không thêm query ngoài dev để đủ số. Nếu CI chứa 0, dùng “tín hiệu chưa chắc”, không gọi là cải thiện đã xác nhận.

O1 chỉ kiểm lựa chọn trong top-5, k=1, không có negatives; không phải cận trên toán học và không phải phương pháp zero-shot tự động.

### 5.3. O2 và G1 cũ

**Bỏ G1 như cổng quyết định chạy N.** Hai kết quả Δ_select/Δ_use chỉ giúp diễn giải và xếp ưu tiên nghiên cứu sau này.

O2 dùng bbox người vẽ được **để ngoài lịch chạy v3**, tránh mở rộng việc gán nhãn và thay đổi can thiệp trong cùng kế hoạch. Nếu nguồn top-5 thiếu mẫu tốt, O2 là một câu hỏi chẩn đoán tiếp theo, phải có khai báo riêng trước chạy; không dùng lý do này để chỉnh M trong v3.

## 6. Nhánh N — thiết kế một họ hướng cải tiến

### 6.1. Biến thể và đối chứng

| Biến thể | Tên âm | Exemplar | Vai trò |
|---|---|---|---|
| B0 | Không | Không | Mốc một lượt hiện hành |
| B2, P | Không | Theo pipeline gốc/CLIP τ=0.20, M=5 | Mốc hai lượt và nhánh P |
| C6, P+F | Theo cấu hình khóa hiện hành | Theo nguồn B0/P | Đối chứng thực dụng; F giữ nguyên |
| **N0-img** | Các tên query còn lại của cùng ảnh | Không | Tác dụng negative text có liên quan đến ảnh |
| **N0-rand** | Hai tên giả ngẫu nhiên đã khóa từ vocabulary | Không | Đối chứng độ liên quan của tên âm |
| **N+** | Như N0-img | Tối đa 3 mẫu dương | Tác dụng mẫu dương khi đã có chữ âm |
| **N±** | Như N0-img | Cùng mẫu dương với N+; thêm tối đa 3 mẫu cho mỗi lớp âm | Biến thể chính; tách phần thêm exemplar âm |

N0-img/N0-rand không cần nhãn O0. N+/N± được giữ trong ablation đã khai báo, **không phụ thuộc O1 đạt hay không**. Các nhánh vẫn phải qua điều kiện kỹ thuật ở §8.

### 6.2. Tên âm: nguồn thông tin và cách khóa

**N0-img:** Chỉ lấy tên từ input-only queries của ảnh, bỏ tên đích, chuẩn hóa theo prompt_fix hiện hành và sắp theo chữ cái. Không đọc presence_status, count, lớp từ GT hoặc ảnh để bổ sung tên.

Manifest dev được dựng theo hai query present và một absent mỗi ảnh. Vì vậy N0-img được cung cấp tên đối chứng thường liên quan đến ảnh hơn một hệ thống chỉ nhận một tên đích. Đây là **giới hạn điều kiện đầu vào**, cần công bố khi so B0/P/C6.

**N0-rand:** Dùng vocabulary 45 tên đã áp prompt_fix. Loại tên đích; không loại theo siêu lớp, theo khả năng có mặt hoặc theo outcome. Cho phép tên rút được tình cờ trùng tên âm của N0-img; không rút lại để làm đối chứng dễ hơn.

Quy tắc giả ngẫu nhiên duy nhất đề nghị khóa:

1. Seed cố định **20261204**; danh sách 45 tên sắp theo chữ cái.
2. Với mỗi query và mỗi tên ứng viên c, tính SHA-256 của chuỗi UTF-8 “20261204|image_id|query_id|target|c”.
3. Sắp ứng viên theo digest tăng dần, hòa theo tên; lấy **hai tên không lặp** đầu tiên.
4. Sắp hai tên đã chọn theo chữ cái trước khi truyền vào model, giống quy tắc thứ tự của N0-img.
5. Xuất danh sách cụ thể theo query và SHA-256 trước chạy; không đổi seed hoặc rút nhiều lần để chọn kết quả.

Bảng loại đồng nghĩa/bao hàm được rà **chỉ từ tên** trước khóa. Bản nháp dùng tập loại mặc định gồm chính tên đích; không coi “gần nghĩa/dễ nhầm” là “đồng nghĩa”. Nếu nhóm xác nhận thêm cặp đồng nghĩa/bao hàm, phải ghi cặp, lý do và áp nhất quán trước tạo manifest tên âm. Nếu N0-img có xung đột tên/bao hàm chưa xử lý, dừng chuẩn bị để sửa đặc tả trước khóa; không sửa theo output. Quy tắc và danh sách cụ thể là thành phần bắt buộc của lock, không để script tự suy luận lúc chạy.

**Cách diễn giải contrast:** N0-img − N0-rand cho biết kết quả thay đổi khi tên âm liên quan hơn trong thiết lập này; nó không cô lập riêng rò nhãn, độ khó hoặc độ hiện diện. Một seed chỉ tạo một đối chứng đã khóa, không đo đầy đủ biến thiên giữa các ngân hàng ngẫu nhiên.

Nếu N0-img tốt và N0-rand không tốt: nói “tín hiệu phụ thuộc thông tin lớp đối chứng được cung cấp”; không suy “không còn zero-shot về huấn luyện”.

### 6.3. Sinh pseudo-exemplar cho N+ và N±

Đây là quy tắc adapter nghiên cứu dựa trên cơ chế gốc, không phải PΔ đổi tên:

1. Lượt một của N0-img nhận cùng ảnh, tên dương và các tên âm. Lưu raw proposals, logits, token IDs trước final filter.
2. Cho mỗi lớp c, score chọn mẫu s_c là max sigmoid trên **token chữ thật** của tên đó trong cùng forward. Loại padding/token đặc biệt/dấu phân cách khỏi phép tính này; lưu ánh xạ subword.
3. Proposal đủ điều kiện cho c khi bbox hợp lệ, s_c > **0.23**, và s_c lớn hơn score của mọi tên khác. Hòa lớp thì không dùng làm exemplar.
4. Xếp giảm s_c, hòa theo proposal_id tăng dần; chọn tối đa **3** mỗi lớp. Một proposal_id không đồng thời làm dương và âm. Không thêm NMS, ngưỡng margin, CLIP gate hay nhân bản bbox cho đủ ba.
5. N+ và N± dùng **cùng danh sách mẫu dương có thứ tự và cùng k**. N+ giữ mọi negative text nhưng không có negative visual; N± thêm mẫu âm theo đúng nhóm tên.
6. Không có mẫu dương: cả N+ và N± trả N0-img. Có mẫu dương nhưng không có mẫu âm: N± dùng đúng kết quả N+, cache khi đầu vào trùng.
7. Nhóm âm không có exemplar vẫn giữ đúng vị trí nhóm rỗng theo hợp đồng API. Thứ tự tên/nhóm âm nhất quán ở cả lượt.
8. Lượt hai và final filter dùng code/model gốc. Không chỉnh attention mask hay thay trọng số tổng hợp chữ–ảnh.

Khác P, nguồn chọn mẫu N là raw proposals của forward có cả tên dương/âm; **không giới hạn top-5 của P**. N+ và N± chung nguồn mới này nên so sánh giữa chúng mới tách được phần thêm mẫu âm. Không quy toàn bộ chênh N so P cho riêng bộ chọn mẫu.

Final filter gốc dùng max trên các vùng token dương/âm, có thể gồm exemplar và token đặc biệt; định nghĩa đó khác score token chữ dùng để chọn mẫu lượt một. Log rõ hai định nghĩa, không “sửa cho giống nhau” bằng cách thay code đã khóa.

### 6.4. F và chi phí

Không tạo N+F trong v3. C6 dùng F riêng của B0; P+F dùng F chính của P, đều đọc đúng freeze hiện hành. Không fit lại bounds/threshold cho output mới. B2 không F là đối chứng đủ cho nhánh hai lượt; không thêm cột B2+F nhập nhằng giữa F chính và F riêng vào quyết định của v3.

Không thêm checkpoint. Cần CountGD++ hiện có; CLIP phục vụ các đối chứng P/F. Số đo PΔ khoảng 0.8 giây/lượt và 2.2 GB/GPU chỉ là tham khảo, không phải benchmark N. N có thể tốn thêm encode exemplar âm.

Đề nghị ngân sách pilot tối đa **60 phút GPU cho phần inference sau cài môi trường**, batch 1, cùng resolution chuẩn. Đây là trần công sức, không phải dự báo thời gian. Nếu OOM hoặc vượt trần, dừng và báo thiếu; không tự giảm ảnh, resolution, số tên âm hoặc số mẫu để hoàn thành bảng.

## 7. Pre-declare metric, thống kê và cách quyết định

Các mức −0.30 và +0.25 là **ngưỡng thực dụng đề xuất trước chạy**, không phải hiệu ứng dự báo từ paper và không thay thế tính power.

### 7.1. So sánh cố định

| Vai trò | So sánh |
|---|---|
| **Chính của họ N** | **ΔMAE(N± − N0-img)** trên toàn bộ 60 query |
| Ablation exemplar âm bắt buộc | N± − N+ |
| Ablation mẫu dương | N+ − N0-img |
| Negative text, phụ | N0-img − B0; N0-rand − B0; N0-img − N0-rand |
| Thực dụng, phụ | N± − C6; N± − P+F |
| O1 chẩn đoán riêng | O-true − O-top1 trên Q_change; hai so sánh bổ sung trên Q_ok ở §5.2 |

Không đổi contrast chính dựa vào O1 hoặc nhánh N tốt nhất. Nếu N± không chạy đủ, contrast chính là **chưa đánh giá**, không lấy N0 thay làm thành công chính.

### 7.2. Metric bắt buộc

- MAE, RMSE tổng; MAE present.
- FPR_absent = tỷ lệ query absent có predicted count > 0; MeanAbsentCount.
- Sai số có dấu, tổng đếm thừa và đếm thiếu ở present.
- Theo cặp dễ nhầm/khác hẳn: cả metric và n ảnh/n query; không kết luận chắc chỉ từ 6 ảnh khác hẳn.
- Số exemplar dương/âm, tỷ lệ fallback, số query thực sự đổi đầu vào; thời gian và VRAM theo nhánh.
- O0: coverage và chất lượng selector với tử/mẫu số. Không tự áp nhãn crop cũ cho proposal N mới.
- Shared-box nếu báo: ghép một-một với IoU ≥ 0.8, ghi rõ mẫu số và ca hai tập rỗng; chỉ là chẩn đoán, không phải tiêu chí thành công chính.

Nếu dùng point-in-box để mô tả đúng loại/coverage, ghi **proxy theo nhãn điểm**, không gọi là AP hoặc accuracy chuẩn của CLIP. Để kết luận cơ chế “giảm wrong-class mà giữ vật đúng”, cần kiểm lớp/vật ở output bằng nhãn phù hợp. Nếu chưa làm phần này, chỉ kết luận về metric đếm và đối chứng, không suy cơ chế từ shared-box thấp.

### 7.3. Bootstrap

- N: bootstrap ghép cặp **10.000 lần**, seed **20261204**, resample 20 image_id có hoàn lại; giữ mọi query của ảnh cùng nhau. Trong mỗi mẫu, tính MAE theo query và lấy chênh giữa hai nhánh.
- O1: resample **các ảnh thực sự có trong Q_change hoặc Q_ok tương ứng**, kèm các query thuộc tập con đó. Không giả định đủ 20 ảnh; không resample query như mẫu độc lập.
- Báo CI percentile 95%, n ảnh và n query. Nếu một tập con chỉ có một ảnh, chỉ báo mô tả, không tạo CI bootstrap giả chắc chắn. Nếu tập rỗng, metric là không xác định, không gán 0.
- Các CI O và contrast phụ là thăm dò; một CI không chứa 0 trên dev tái dùng không biến kết quả thành xác nhận độc lập. Không săn ý nghĩa thống kê qua nhiều nhóm/seed.

### 7.4. Quyết định thực dụng cho N

Gọi “không hại theo guardrail so với B” là: MAE present ≤ B + 0.25; FPR_absent ≤ B; MeanAbsentCount ≤ B.

| Kết luận | Điều kiện điểm ước lượng |
|---|---|
| Có tín hiệu lượt hai hữu ích khi có negatives | N± − N0-img ≤ −0.30 MAE và không hại theo guardrail so N0-img |
| Có tín hiệu bổ sung riêng của mẫu âm | N± − N+ ≤ −0.30 MAE và không hại theo guardrail so N+; kiểm cùng mẫu dương/k/gate |
| Đáng kiểm chứng thực dụng trên dữ liệu mới | Đạt điều kiện chính; N± tốt hơn cả C6 và P+F ít nhất 0.30 MAE và không hại theo guardrail so từng mốc |
| Chỉ negative text có tín hiệu | N0-img tốt hơn B0 nhưng điều kiện chính/ablation mẫu âm không đạt; báo đúng là kết quả phụ của negative text |
| Có đánh đổi | Giảm MAE tổng nhưng vi phạm guardrail present/absent; báo đầy đủ, không gọi đã giải quyết X/Y |
| Chưa đủ dữ liệu | Thiếu nhánh/query do lỗi, OOM hoặc hết ngân sách; không loại các query lỗi để tạo bảng đạt |

Luôn đi kèm CI. Nếu đạt ngưỡng điểm nhưng CI chứa 0, chỉ gọi tín hiệu chưa chắc. Nếu không đạt ngưỡng, không suy hiệu ứng thật bằng 0 hoặc mọi cách dùng exemplar đều vô ích.

Evaluator mới phải phân biệt **đạt / không đạt / chưa đủ thông tin**. Với tiêu chí AND: đã có điều kiện sai thì kết luận không đạt; chỉ “chưa đủ” khi các điều kiện đã biết chưa bác bỏ và còn điều kiện thiếu. Không lặp tình trạng PΔ thiếu A3 làm che một thất bại đã biết.

## 8. Chuẩn bị triển khai và điều kiện dừng

Phần này là công việc đề xuất sau khi duyệt, **chưa được thực hiện trong phiên soạn v3**.

### Code và artifact dự kiến

Tạo mới dưới experiments/n_negative/, không sửa code PΔ đã khóa:

| File/nhóm | Mục đích |
|---|---|
| protocol_v3.json + PROTOCOL_LOCK.json | Phạm vi, hằng số, seed, contrast, tiêu chí, hash nguồn và trạng thái phê duyệt |
| negative_names_v3.json | Mapping tên chuẩn, bảng loại, hai danh sách âm từng query; chỉ từ input/vocabulary |
| oracle_manifest_v3.json | Q_ok/Q_change, mẫu O-top1/O-true; tạo sau khóa nhãn |
| run_oracle_o1.py | Chạy O1 tách khỏi inference tự động N |
| run_n_negative.py | Họ N cùng đối chứng; log đủ token/mẫu/đầu vào |
| evaluate_n.py | Metric, bootstrap và trạng thái tiêu chí rõ ràng |
| Notebook Kaggle | Chế độ O/N riêng; pin commit và dependencies; không dùng branch trôi |

Có thể import tiện ích thuần từ code cũ, nhưng kiểm rằng việc import không tự chạy model hoặc ghi output. Lưu dự đoán mới ở thư mục mới, không ghi đè artifact.

### Điều kiện kỹ thuật trước đọc metric hiệu quả

1. Không truyền negatives phải khớp B0, box atol 0.001 px và score atol 1e-5, cùng số box; kiểm đủ query nền trong job.
2. B2/P/C6/P+F giữ cấu hình, nguồn F và kiểm tái lập hiện hành. Sai lệch thì dừng; không tiếp tục với số nền khác.
3. N+ và N± khớp mẫu dương có thứ tự, k và gate; không mẫu âm thì prediction phải trùng.
4. Negative text, negative visual và entry rỗng khớp nhóm; đổi vai đích/âm thật sự đổi token/nhóm.
5. Kiểm tọa độ ảnh gốc, crop/resize, token spans, seed/RNG. Log cả trước và sau chèn exemplar.
6. Runner N không có đường đọc nhãn O, GT count hoặc presence_status.
7. Các phép thử trên dữ liệu giả, evaluator và model chỉ chạy khi có quyền chạy theo quy tắc của repo; bản kế hoạch không tự cấp quyền đó.

Lỗi parity, sai hash hoặc ánh xạ nhóm: dừng trước diễn giải hiệu quả. Nếu sửa lỗi triển khai, lưu phiên bản và lịch sử lỗi; không chọn lần chạy theo MAE thuận lợi.

## 9. Roadmap và phân công đề nghị

| Bước | Việc | Phụ thuộc | Người/đầu ra |
|---|---|---|---|
| S0 | Trí/Triệu rà v3, chốt phạm vi, metric và ngân sách | Tài liệu này | Bản duyệt thực tế, chưa tự đánh dấu |
| S1 | Hoàn tất 198 nhãn và 40 nhãn đối chiếu | Gói hiện có | Triệu/Trí; khóa nhãn trước mở bảng nối |
| S2 | Chuẩn bị code, manifest tên âm, pin môi trường; xin quyền cho các kiểm cần chạy | S0 | Assistant chuẩn bị, nhóm kiểm; không cần nhãn O |
| S3 | Tổng hợp O0, khóa manifest Q_ok/Q_change | S1 và quyền tổng hợp | Bảng coverage 40/37, chất lượng selector, số ảnh |
| S4 | Chạy O1 sau kiểm kỹ thuật | S2, S3 và quyền chạy | Kết quả chẩn đoán; không phát sinh cổng loại N |
| S5 | Chạy họ N và các đối chứng | S2, khóa giao thức và quyền chạy | Không phụ thuộc O1 đạt hay không |
| S6 | Đọc kết quả theo bảng quyết định, viết báo cáo mở rộng | Artifact hoàn tất | Trí/Triệu kiểm; giữ kết quả âm |

S1 và S2 có thể làm song song. N0-img/N0-rand có thể chuẩn bị trước khi có nhãn; nếu lịch chạy N trước O1 thì người gán nhãn vẫn không xem output N trước khi khóa nhãn. Không để kết quả O1/N0 thay đổi cấu hình N± hoặc contrast đã khóa.

Ước lượng người: gán nhãn khoảng 2–3 giờ của Triệu và khoảng 30 phút của Trí theo gói hiện có; chuẩn bị adapter/kiểm khoảng 6–10 giờ; phân tích 2–4 giờ. Đây là ước lượng kế hoạch, không phải thời gian đã đo của N.

## 10. Các kết luận được phép sau chạy

| Kết quả | Cách viết |
|---|---|
| Top-5 ít mẫu single_target | “Coverage mẫu đúng/đơn vật của nguồn top-5 thấp theo bộ nhãn này; chưa xác định đây là nguyên nhân duy nhất.” |
| O1 cải thiện so mẫu gốc nhưng còn thua B0 | “Chất lượng mẫu có tín hiệu tác động, nhưng lượt hai vẫn chưa có lợi thực dụng trong can thiệp k=1.” |
| O1 không đạt ngưỡng | “Chưa đạt mức giảm đặt trước trong phép thử này; chưa bác bỏ tương tác exemplar–negative prompting.” |
| N0-img tốt hơn N0-rand | “Tên âm liên quan đến ảnh có ích hơn trong thiết lập này; kết quả phụ thuộc điều kiện thông tin đầu vào.” |
| N0 tốt, N± không tốt hơn | “Lợi ích nằm ở negative text trong các biến thể đã thử; chưa có lợi ích bổ sung của pseudo dương/âm.” |
| N± hơn N+ và N0 theo tiêu chí | “Có tín hiệu cho exemplar âm trên dev, với cùng mẫu dương/k/gate; cần dữ liệu mới để xác nhận.” |
| Shared-box giảm nhưng present xấu đi | “Giảm trùng khung đi cùng đánh đổi đếm thiếu; chưa giải quyết X/Y.” |
| Mọi nhánh còn kém P+F/C6 | “Không đủ cơ sở thay pipeline chính.” |

Không ghi “nút thắt chắc chắn là lượt hai”, “mẫu nào cũng như nhau”, “chỉ do gate” hoặc “CLIP accuracy khoảng một nửa” từ các số hiện có.

## 11. Checklist duyệt và khóa — để trống đến khi người duyệt xác nhận

- [ ] Đồng ý một họ hướng N; O là chẩn đoán; P-S và O2 chưa chạy trong v3.
- [ ] Đồng ý bỏ G1 như cổng loại N±; cố định contrast chính N± − N0-img.
- [ ] Đồng ý Q_ok/40, Q_ok/37 và Q_change; cách đọc mẫu nhỏ và CI theo ảnh.
- [ ] Chốt bảng tên đồng nghĩa/bao hàm, thuật toán rút N0-rand và file danh sách âm cụ thể.
- [ ] Chốt ngưỡng 0.23, tối đa 3 mẫu mỗi lớp, quy tắc fallback/thứ tự/entry âm rỗng.
- [ ] Chốt metric, guardrail −0.30/+0.25, ngân sách và điều kiện dừng; không fit F.
- [ ] Trí/Triệu xác nhận phiên bản trước khi tạo lock; ghi người/ngày phê duyệt thật.
- [ ] Khóa hash tài liệu, manifest input/vocabulary/tên âm, checkpoint/model/adapter, freeze, dependencies và seed trước chạy N; khóa nhãn/manifest O trước O1.
- [ ] Phân biệt duyệt kế hoạch với quyền chạy evaluator/self-test/inference; ghi quyền chạy thực tế theo [AGENTS.md](https://github.com/minhtridaoo/zero-shot-counting/blob/0d5086f/AGENTS.md).
- [ ] Sau khi bản v3 được nhận vào repo, cập nhật roadmap/BAT_DAU/WORKLOG bằng trạng thái thật; không sửa lịch sử đã khóa.

**Trạng thái bàn giao:** mới soạn tài liệu. Không có kết quả O/N mới, không có protocol lock hoặc phê duyệt được tạo thay nhóm, chưa gửi thông điệp cho Trí.

