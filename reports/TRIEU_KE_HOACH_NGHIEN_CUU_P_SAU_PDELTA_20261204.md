# Kế hoạch nghiên cứu P sau kết quả sơ bộ PΔ

- **Ngày:** 04/12/2026.
- **Phạm vi:** Rà nguyên nhân P chưa giúp; chọn tối đa hai hướng thử cho phần mở rộng. Không sửa báo cáo, slide hoặc cấu hình freeze v2.
- **Quyết định:** Chốt **một hướng để chuẩn bị thử: N/P± — tên lớp âm và pseudo-exemplar dương/âm bằng cơ chế gốc của CountGD++**. Hướng **P-S — kiểm exemplar chỉ chứa một vật** chưa đủ điều kiện chốt chạy.
- **Trạng thái:** Kế hoạch nghiên cứu, chưa triển khai và chưa chạy thí nghiệm mới. Kết quả PΔ/P-gate mới chỉ do Trí báo lại; người dùng cho phép tạm bỏ qua việc thiếu artifact.
- **Nhãn AI:** Tài liệu do Codex soạn từ tài liệu, mã nguồn và trao đổi của nhóm. Trí/Triệu cần kiểm duyệt trước khi sử dụng học thuật. Các ngưỡng quyết định được đề xuất dưới đây không phải kết quả thực nghiệm.
- **Quan hệ với kế hoạch cũ:** Tài liệu này thay phần định hướng thử tiếp của [HUONG_THU_P_DELTA_20261202.md](C:/Users/diosodumb/Documents/ChatGPT/CS331/HUONG_THU_P_DELTA_20261202.md); giữ nguyên file cũ để truy lịch sử.

## 1. Kết luận nghiên cứu để quyết định công việc

**Chưa có bằng chứng rằng sửa cách xếp hạng bằng CLIP đã làm pseudo-exemplar tốt hơn theo nghĩa giúp lượt hai đếm tốt hơn.** Kết quả Trí báo nghiêng về lợi ích của việc tránh lượt hai ở một số query. Cần rà P ở ba tầng: có mẫu đúng trong nguồn ứng viên không; bộ kiểm có chọn được không; mẫu đúng có thực sự giúp mô hình không.

Hướng đáng thử nhất hiện tại là khai thác khả năng **positive/negative prompting được CountGD++ huấn luyện sẵn**. Nó trực tiếp tác động đến cách mô hình phân biệt mục tiêu và vật gây nhiễu, thay vì chỉ dùng CLIP gạt bớt mẫu. Đây là một hướng chưa thấy được dùng trong runner P đang đọc, nhưng **không mới so với paper CountGD++**.

Không chốt đủ hai hướng chỉ để đủ số lượng. VA-Count cung cấp cơ sở tốt cho việc kiểm “một exemplar có đúng một đơn vị vật không”, nhưng chưa đủ bằng chứng để coi bộ kiểm công khai của bài là một mô-đun có thể gắn ngay vào P và kỳ vọng cải thiện.

| Hạng mục | Quyết định | Lý do |
|---|---|---|
| Rà nguồn ứng viên, chất lượng mẫu và tác dụng của mẫu đúng | Làm trước hoặc cùng giai đoạn chuẩn bị; đây là chẩn đoán, không tính thành một cải tiến thứ ba | Nếu top-5 không có mẫu đúng, thay bộ xếp hạng không giải quyết được; nếu mẫu đúng vẫn không giúp, phải xem lại giả thuyết sửa P |
| **N/P±: cơ chế dương/âm gốc** | **Chốt một hướng nghiên cứu** | Có mô tả trực tiếp trong toàn văn CountGD++; API local hỗ trợ; không thêm checkpoint hoặc huấn luyện |
| **P-S: bộ kiểm một vật** | **Chưa chốt chạy; ứng viên dự phòng duy nhất** | Có cơ sở từ VA-Count và N4, nhưng còn lệch paper–code và chưa xác minh checkpoint |
| Tiếp tục quét margin PΔ, tăng M, đổi ngưỡng F hoặc thêm nhiều kỹ thuật khác | Không nằm trong kế hoạch này | Chưa tách được nguyên nhân; mở thêm lưới dễ biến thành tìm cấu hình hợp dev |

## 2. Bằng chứng đã đọc và giới hạn truy cập

### 2.1. Paper: đã đọc toàn văn PDF

Đã tải bản PDF, đọc toàn bộ nội dung từng trang, gồm phần phương pháp, thực nghiệm, kết luận, tài liệu tham khảo và phụ lục; đã render toàn bộ 43 trang và đối chiếu trực quan các hình, bảng, công thức liên quan. Đọc phần References không có nghĩa đã đọc các công trình được trích trong đó. Số trang dưới đây là trang PDF, tính từ 1.

| Paper, tác giả, năm, venue | Bản dùng và phạm vi đọc | Phần quan trọng cho quyết định |
|---|---|---|
| **CountGD++: Generalized Prompting for Open-World Counting** — Niki Amini-Naieni, Andrew Zisserman; **CVPR 2026** | [PDF v2](https://arxiv.org/pdf/2512.23351v2), 30/05/2026; **20/20 trang**, gồm toàn bộ phụ lục. Venue được xác nhận ở [metadata tác giả trên arXiv](https://arxiv.org/abs/2512.23351) | §3–4, tr. 2–5: kiến trúc và pseudo dương/âm; Bảng 2–3, tr. 8; phụ lục A, C và E |
| **Zero-shot Object Counting with Good Exemplars** — Huilin Zhu, Jingling Yuan, Zhengwei Yang, Yu Guo, Zheng Wang, Xian Zhong, Shengfeng He; **ECCV 2024** | [PDF v2](https://arxiv.org/pdf/2407.04948v2), 09/07/2024; **23/23 trang**, gồm toàn bộ phụ lục. Venue đối chiếu [repo tác giả](https://github.com/HopooLinZ/VA-Count) | §3.2–3.3: exemplar và học tương phản; tr. 10: huấn luyện; Bảng 2–3, tr. 12; phụ lục A.8, tr. 22–23: thất bại |

Bản lưu tại [research_p_20261204](C:/Users/diosodumb/Documents/ChatGPT/CS331/research_p_20261204):

| File | SHA-256 |
|---|---|
| CountGDpp_2512.23351v2.pdf | 020D84AFECB2E61719B8735BE224C8D3639811C35A1BA34421F570675B0BFE0C |
| VA_Count_2407.04948v2.pdf | 5DBBF1A16DF46830209C27FEC2996DCAB54860399ACC969B830865DC2053EEC2 |

VA_Count_2407.04948v1.pdf cũng đã được tải lúc đầu, nhưng được thay bằng v2 khi xác nhận phiên bản; các kết luận ở đây dựa trên v2. Không lấy abstract làm căn cứ thay cho toàn văn.

### 2.2. Mã và tài liệu nội bộ

Checkout local được kiểm có HEAD **880e5fa, 25/11/2026**, còn thay đổi local ở slide và các file HANDOFF chưa commit. Không pull, reset hay thay các thay đổi đó.

| Nguồn | Mức đọc dùng cho tài liệu này |
|---|---|
| [run_b2_verified_pseudo.py](C:/Users/diosodumb/Documents/CS331/experiments/countgdpp/run_b2_verified_pseudo.py), [pseudo_clip_verifier.py](C:/Users/diosodumb/Documents/CS331/experiments/countgdpp/pseudo_clip_verifier.py) | Toàn bộ hai file; xác định nguồn ứng viên, chọn mẫu, fallback và lời gọi model |
| [process_folder.py](C:/Users/diosodumb/Documents/CS331/CountGDPlusPlus/process_folder.py) | Các hàm preprocess, predict, get_boxes_from_prediction liên quan; không tuyên bố đã kiểm toàn bộ codebase |
| [N4 kết quả](C:/Users/diosodumb/Documents/CS331/reports/N4_KET_QUA_TANG_A_20261029.md), [N4 rà soát/đính chính](C:/Users/diosodumb/Documents/CS331/reports/RA_SOAT_TRIEU_N4_20261029.md) | Toàn bộ; bản rà soát/đính chính được ưu tiên khi diễn giải mâu thuẫn |
| [Điểm yếu và hướng giải quyết](C:/Users/diosodumb/Documents/CS331/reports/TRIEU_DIEM_YEU_VA_HUONG_GIAI_QUYET_20261122.md), [dev D9](C:/Users/diosodumb/Documents/CS331/reports/DEV_V2_D9_KET_QUA_20261111.md), [Related Work nội bộ](C:/Users/diosodumb/Documents/CS331/reports/RELATED_WORK_TRIEU_20261122.md) | Toàn bộ các tài liệu này; số liệu là kết quả đã báo trong repo, không phải lần tính lại ở phiên này |
| [Kế hoạch sửa pipeline 27/10](<C:/Users/diosodumb/Documents/CS331/hướng cái tiển/CS331_KE_HOACH_FIX_PIPELINE_DE_PUBLISH_20261027.md>), [đánh giá tiềm năng paper 27/10](<C:/Users/diosodumb/Documents/CS331/hướng cái tiển/CS331_Danh_gia_tiem_nang_Paper_va_Lo_trinh_20261027.md>) | Đọc các đoạn liên quan đến exemplar, oracle, đối chứng và negative prompting; **không đọc toàn bộ hai file** |
| AGENTS.md; BAT_DAU_SESSION_MOI.md; WORKLOG.md | Luật repo và các cập nhật đầu file; không coi phần lịch sử là tình trạng hiện tại của PΔ |
| VA-Count README, biclassify.py, grounding_pos.py, datasetmake.py trên repo tác giả | Đã đọc mã/tài liệu; chưa tải hoặc nạp checkpoint phân loại; chưa chạy tái lập |

**Chưa có:** mã chạy, run_config, predictions theo query, seed/GPU, CI chi tiết của PΔ/P-gate. Theo yêu cầu mới nhất, tạm bỏ qua và không chặn việc lập kế hoạch.

**Không làm trong phạm vi hiện tại:** review toàn bộ nhóm A, đọc lại toàn bộ báo cáo/slide mới nhất, hay kiểm nhất quán báo cáo–slide. Người dùng đã chuyển yêu cầu sang nghiên cứu hướng thử. Không mở thư mục _KEY_mo_sau_khi_review/.

DAVE, PseCo và các paper khác trong Related Work nội bộ **không được tính là paper đã đọc toàn văn trong nghiên cứu này**; không dùng chúng làm chứng cứ định lượng để chốt hướng.

## 3. Đọc đúng kết quả PΔ do Trí báo

| So sánh | Thông tin nhận được | Kết luận được phép ở thời điểm này |
|---|---|---|
| P → PΔ | MAE 8.85 → 7.20; Trí nói CI chênh lệch không chứa 0, chưa có hai đầu CI | Có tín hiệu tốt hơn P theo báo cáo của Trí; chưa kiểm được cách tính hoặc mức đóng góp từng query |
| PΔ và P-gate | 7.20 và 7.18; PΔ bỏ lượt hai ở 16 query | Gần nhau về MAE tổng; **không phải bằng chứng hai prediction giống hệt nhau**. Chênh 0.02 có thể che bù trừ giữa query |
| B0 và PΔ | 6.28 và 7.20 | PΔ chưa vượt việc không dùng lượt hai |
| P+F và PΔ+F | 3.53 và 4.27 | Theo số được báo, PΔ+F không thay được pipeline chính; cần biết hai nhánh dùng bounds/ngưỡng F nào để diễn giải nhân quả |

Cách đọc tạm thời: **chưa thấy lợi ích bổ sung của chọn mẫu theo margin so với đối chứng gate**. Không nâng thành kết luận “margin chắc chắn vô dụng” hoặc “P-gate luôn tốt hơn PΔ” khi chưa có chênh lệch ghép cặp và CI tương ứng.

Khi nhận artifact, cần xác nhận “16 query” là tổng query fallback hay số tăng thêm so với P; có bao nhiêu present/absent; P-gate có khớp cả số mẫu và thứ tự mẫu hay chỉ khớp việc bật/tắt lượt hai. Không tự dựng một P-gate khác rồi coi là đã tái lập kết quả Trí.

## 4. Rà P: nguyên nhân nào đã biết, nguyên nhân nào còn là giả thuyết?

| Tầng vấn đề | Bằng chứng sẵn có | Điều chưa được chứng minh / phép kiểm còn thiếu |
|---|---|---|
| **Nguồn ứng viên** | P lấy top-M từ raw lượt một theo max token chữ > 0.23, rồi CLIP kiểm. Cấu hình khóa dùng M=5 | Chưa biết bao nhiêu query present có exemplar đúng, đơn vật trong top-5. Các box đúng ở E3/N4 thuộc **lượt hai**, không chứng minh coverage top-5 lượt một |
| **Bộ kiểm** | P giữ crop có cosine ≥ 0.20, lấy tối đa 3 theo thứ hạng CountGD; cosine không trực tiếp xếp hạng lại | Ngưỡng tuyệt đối có thể thiếu phân biệt lớp; PΔ đã thử một phần nhưng kết quả hiện nghiêng về gate. Chưa đủ căn cứ tăng ngưỡng hoặc dùng CLIP lớn hơn |
| **Đơn vị vật của exemplar** | N4 có nhãn multi_object. VA-Count tách riêng bộ kiểm một vật | N4 dùng crop có lề, và nhãn sai loại/nhiều vật chưa độc lập. Chưa biết tỷ lệ trên toàn dev; chưa chứng minh mọi crop nhiều vật đều gây hại |
| **Mẫu ảnh và điểm chữ** | N4 có ví dụ ô tô: điểm chữ people 0.077, điểm exemplar 0.970; stock lọc theo max tín hiệu dương | Đây là cơ chế đủ giải thích một số ca. Chưa chứng minh thay mẫu đúng sẽ khôi phục toàn bộ điểm chữ/khung |
| **Tương tác trong mạng** | Paper mô tả prompt được trộn với đặc trưng ảnh và tham gia decoder; exemplar không chỉ thêm một điểm vào hậu xử lý | Khả năng exemplar sai làm thay đổi biểu diễn/query là giả thuyết hợp kiến trúc. Không thể quy toàn bộ lỗi còn lại cho nó chỉ từ chẩn đoán T |
| **Đường đi trong adapter** | Runner P gọi predict với hai danh sách negative rỗng, dù API gốc có negative_texts và negative_prompts | Cơ chế đối chứng âm chưa được thử trong runner đang đọc; chưa có kiểm GPU chứng minh adapter mới tương thích hoàn toàn |

### Những điểm phải sửa trong cách suy luận, trước khi sửa thuật toán

1. **1/21 không phải chất lượng exemplar trên toàn tập.** N4 chọn ca lỗi có chủ đích; 9/21 exemplar thuộc câu absent. Trong câu present, báo cáo rà ghi 1/12 là target; vẫn không phải mẫu đại diện.
2. **Multi-object không đồng nghĩa sai lớp.** Tách “đúng lớp đích?” và “đúng một đơn vị vật?” thành hai nhãn. Hiển thị biên bbox thật khi crop có lề.
3. **P và B0 không nhất thiết dùng cùng tập box sau lọc.** top_candidates dùng token chữ; stock final filter còn so max vùng token dương với vùng còn lại. Cần lưu cả raw proposal_id lẫn quyết định B0. Đây là khác định nghĩa cần kiểm, chưa đủ căn cứ gọi là bug.
4. **Crop CLIP khác đặc trưng exemplar CountGD++.** CLIP đọc crop pixel; CountGD++ dùng đặc trưng ảnh/ROI và tương tác với prompt. Crop được CLIP nhận đúng không bảo đảm hữu ích tương đương trong lượt hai.
5. **Shared-box thấp chưa đủ.** Gán cứng lớp hoặc bỏ nhiều box có thể giảm shared-box gần như theo thiết kế, trong khi recall và MAE present xấu đi.

### Gói chẩn đoán tối thiểu trên dev

Chốt quy tắc và danh sách query trước khi xem kết quả can thiệp. Dùng dev_test_v2 **20 ảnh / 60 query** theo manifest, không dùng test hoặc p4_unseen_v1 để chọn tham số.

| Mã | Việc | Đầu ra và cách đọc | Công sức dự kiến |
|---|---|---|---|
| A0 | Khi có artifact, rà PΔ/P-gate theo query: gate, k, danh sách mẫu có thứ tự, GPU/hash, F | Phân rã tổng chênh sai số tuyệt đối theo các nhóm rời nhau: khác gate; cùng gate khác k; cùng gate/k khác mẫu; cùng toàn bộ đầu vào. Các tổng phải khớp chênh MAE × số query | 1–2 giờ; tạm hoãn đến khi Trí gửi |
| A1 | Rà raw lượt một và pipeline P hiện có trên toàn dev | B0 replay, token spans, xyxy/cxcywh, resize, crop, threshold, seed, fallback; không đổi M/τ | 1–2 giờ |
| A2 | Kiểm mù toàn bộ top-5, tối đa 300 crop; ẩn tên phương pháp và điểm | Nhãn độc lập: đúng lớp / sai / chưa chắc; một vật / nhiều vật / phần vật / chưa chắc. Báo coverage có ít nhất một mẫu đúng đơn vật trên 40 query present, precision mẫu được P chọn, phân bố k, tỷ lệ fallback | 2–4 giờ; hai người phân xử ca chưa chắc |
| A3 | Can thiệp chọn mẫu đúng trong top-5, chỉ ở query present có mẫu phù hợp | So sánh mẫu đúng do người xác nhận với đối chứng cùng số exemplar; kiểm xem sửa chọn mẫu có giảm lỗi lượt hai | 1–2 giờ chuẩn bị, cộng GPU và chấm |
| A4 | Chỉ nếu A2 cho thấy nguồn ứng viên thiếu: dùng một bbox đúng do người vẽ trên query present | Chẩn đoán giới hạn của nguồn mẫu so với khả năng dùng mẫu đúng; không gọi đây là phương pháp tự động | 1–2 giờ gán, cộng GPU; tùy chọn có điều kiện đã khai báo |

**Chi tiết A3 để không lặp lại nhiễu gate:** Với mỗi query present đủ điều kiện, chọn đúng **một** exemplar đã xác nhận trong top-5, ưu tiên rank CountGD nhỏ nhất. Đối chứng dùng đúng **một** exemplar top-1 gốc, cùng image/query, seed và lượt hai; thêm B0 trên chính tập con. Không đưa query absent vào “oracle tự động trả 0”. Báo cả số query đủ điều kiện trên 40 và kết quả điều kiện trên tập con đó.

Giả thuyết A3: thay top-1 bằng một mẫu được xác nhận đúng lớp/đơn vật giảm MAE trên tập con. Tín hiệu thực dụng định trước: ΔMAE ≤ −0.30 so với top-1 và không kém B0; CI ghép cặp theo ảnh đi kèm. Nếu không đạt, chưa có cơ sở đầu tư thêm bộ kiểm top-5 chỉ từ giả thuyết này. Nếu đạt nhưng CI còn rộng, chỉ gọi là tín hiệu thăm dò.

A4 dùng một bbox đúng/đơn vật do người vẽ, cố định trước khi xem output can thiệp. So sánh với B0 và đối chứng một exemplar trên cùng query. Báo riêng các ca không có top-1 hợp lệ; không gộp chúng thành đối chứng cùng k. A4 kiểm giả thuyết “mẫu sạch ngoài top-5 có thể giúp”, dùng cùng mức giảm −0.30 và điều kiện không kém B0. Không đạt không chứng minh mọi cách dùng exemplar đều thất bại: chỉ kiểm một cách chọn và k=1.

A3/A4 dùng nhãn người và phải ghi **can thiệp chẩn đoán có thông tin đúng**, không báo như zero-shot và không gọi là cận trên toán học. Đây là phần kiểm nguyên nhân P, không phải hai hướng phương pháp mới.

## 5. Hướng được chốt: N/P± — phân biệt đích và đối chứng trong CountGD++

### 5.1. Cơ sở từ paper và giới hạn chứng cứ

CountGD++ §3–4 mô tả cả tên lớp và exemplar dương/âm. Với score dương s+ và score âm s− của cùng object query, điều kiện giữ ở đầu ra có dạng **s+ > 0.23 và s+ > s−**. Khi có cả tên lớp dương/âm, paper hướng dẫn chọn pseudo-exemplar dương và âm từ cùng lượt đầu rồi đưa lại vào lượt sau. Đây chính là một đường thực thi được thiết kế trong mô hình. [CountGD++ v2, tr. 2–5](https://arxiv.org/pdf/2512.23351v2)

Bảng 2 của paper cung cấp bằng chứng về khả năng dùng negatives: với exemplar nội ảnh, MAE Blood Cell giảm **11.56 → 1.73**, OmniCount Fruits **2.41 → 0.41** khi bổ sung prompt âm. Nhưng điều kiện có cả **negative text và negative visual exemplar được cung cấp**, không phải chỉ thêm một từ âm hoặc mẫu giả tự chọn. Bảng 3 PrACo còn dùng **pseudo và synthetic exemplars**. Không lấy các mức giảm này làm dự báo trên MUCCA hoặc bằng chứng riêng cho N0. [Bảng 2–3, tr. 8](https://arxiv.org/pdf/2512.23351v2)

**Giả thuyết chuyển giao:** nếu vật gây nhiễu nhận được biểu diễn âm phù hợp, các box giống mẫu sai có thể bị cạnh tranh bởi bằng chứng âm, giảm hiện tượng “chỉ cần giống một exemplar dương là được giữ”. Cơ chế này chưa được kiểm chứng trên dev của nhóm.

### 5.2. Đầu vào và công bằng thông tin

Với query lớp X, lấy các tên lớp còn lại trong **danh sách query input-only của cùng ảnh** làm đối chứng. Dùng mọi tên trong danh sách, kể cả tên có thể vắng mặt; không dùng count, cờ present/absent, nhãn điểm hoặc nhìn GT để chọn tên âm.

- Chốt mapping tên và thứ tự âm trước chạy; loại trùng/đồng nghĩa, đánh dấu quan hệ bao hàm bằng quy tắc chỉ dựa trên tên. Nếu manifest có xung đột ngữ nghĩa chưa xử lý, dừng chuẩn bị, không tự đổi theo output.
- N0, N+ và N± phải dùng **cùng danh sách âm và thứ tự**.
- Đây là điều kiện **biết tập tên được hỏi trong ảnh**, nhiều thông tin hơn bài toán chỉ nhận một tên tùy ý. Phải công bố khi so B0/P/C6.
- Nếu lớp gây nhiễu không có trong danh sách, cơ chế chưa có negative đúng cho nó. Ví dụ lỗi chó–cừu không tự được giải quyết nếu danh sách không chứa sheep.
- Không nối tự do “not Y” vào positive prompt. Truyền qua **negative_texts / negative_prompts** của API gốc.

### 5.3. Pipeline cụ thể, không huấn luyện

| Biến thể trong cùng một hướng | Cách chạy | Vai trò |
|---|---|---|
| **N0** | Một lượt với chữ dương X và danh sách chữ âm; không exemplar | Đối chứng tác dụng của **tên lớp âm**; mốc không chạy lượt hai trong cùng điều kiện thông tin |
| **N+** | Lượt đầu giống N0; chọn tối đa 3 exemplar dương; lượt hai dùng chúng cùng tất cả chữ âm, không exemplar âm | Tác dụng của mẫu dương khi đã có chữ âm |
| **N±** — biến thể chính khai báo trước | Cùng lượt đầu, **cùng mẫu dương, cùng k và cùng gate với N+**; thêm tối đa 3 exemplar cho mỗi lớp âm | Tác dụng bổ sung của exemplar âm |

Quy tắc chọn mẫu của họ N:

1. Lấy raw output của **cùng một forward có các tên dương/âm**, không so trực tiếp score từ những forward khác prompt.
2. Ánh xạ token thật của từng tên, bỏ token padding/dấu phân cách khỏi score **chọn mẫu lượt một**; khai báo rõ cách gom subword bằng max. Đối với một proposal, s_c là max sigmoid score trên token chữ của lớp c.
3. Proposal chỉ đủ điều kiện cho lớp c nếu s_c > 0.23 và s_c lớn hơn score của mọi lớp khác trong danh sách. Hòa thì không dùng làm exemplar. Xếp giảm theo s_c, hòa thứ hạng xử lý bằng proposal_id.
4. Chọn tối đa 3 proposal hợp lệ mỗi lớp; loại box suy biến; không nhân bản một mẫu cho đủ ba, không chèn bbox giả. Một proposal_id không được đồng thời làm dương và âm. Chưa thêm NMS/ngưỡng IoU mới để tránh mở thêm tham số.
5. Không có mẫu dương: **cả N+ và N± trả N0**. Có mẫu dương nhưng không có mẫu âm: N± trả đúng kết quả N+, dùng cache nếu đầu vào hoàn toàn trùng.
6. Lượt hai dùng cơ chế encode/exemplar và final filter gốc; không sửa attention mask, checkpoint, ngưỡng cuối 0.23 hoặc ghép trọng số chữ–ảnh.
7. Chưa gắn F vào N trong phép thử đầu. C6 và P+F vẫn là đối chứng thực dụng dùng đúng cấu hình F riêng đã khóa. Không hiệu chỉnh lại F để cứu một nhánh N thất bại.

Với manifest ba tên/ảnh, tối đa 3 mẫu dương và 6 mẫu âm. **Đây là quy tắc adapter đề xuất**, đặc biệt việc phân chia giữa nhiều lớp âm; không nhận là đã tái lập nguyên xi mọi cấu hình của paper.

### 5.4. Vị trí triển khai và kiểm kỹ thuật

Tạo runner/adapter nghiên cứu mới cạnh experiments/countgdpp/, không chỉnh file bị ghi hash. Tham khảo đường gọi ở run_b2_verified_pseudo.py và API ở process_folder.py:241–268.

Giữ checkpoint CountGD++ hiện có; CLIP chỉ cần cho các đối chứng P/F, không phải model mới của N. Lưu raw logits, input_ids, token spans từng lớp, box tọa độ gốc, proposal_id, mẫu có thứ tự, lý do chọn/loại, k dương/âm, gate, count, thời gian và VRAM.

Trước thí nghiệm hiệu quả, cần kiểm riêng:

- Không truyền negative có khớp B0/adapter hiện hành trên cùng T4 không.
- Số nhóm negative text và visual prompts có đúng hợp đồng API, kể cả nhóm rỗng.
- Token exemplar sau chèn còn nằm đúng nhóm dương/âm; không coi mọi token sau dấu chấm là từ âm thật trong bước chọn mẫu.
- N+ và N± dùng mẫu dương, seed/RNG và fallback giống nhau; khi không có exemplar âm, prediction phải trùng.
- Đổi tên query thực sự đổi token; đổi vai dương/âm thực sự đổi các nhóm đầu vào.

Đây là các điều kiện nghiệm thu **chưa được chạy**. Nếu adapter/checkpoint không hỗ trợ đường đi này như dự kiến thì dừng, không tự sửa kiến trúc đã huấn luyện.

### 5.5. Rủi ro và tài nguyên

| Khía cạnh | Nhận định |
|---|---|
| Vấn đề nhắm tới | (a) nguồn/tác dụng exemplar, (c) phân biệt lớp nhưng theo cơ chế model, (d) cạnh tranh điểm mẫu, (e) cặp người–xe |
| Chưa giải quyết trực tiếp | (b) ảnh dày/mất recall; (f) cỡ mẫu nhỏ. Không quảng bá như cách sửa FSC-147 |
| Nguy cơ lớn | Negative sai có thể loại chính vật đích; mẫu âm nhiều vật; lớp gần nghĩa/bao hàm; nhiều tên cạnh tranh query; phân biệt mạnh làm tăng đếm thiếu |
| Điểm giới hạn | N vẫn có thể chọn mẫu sai từ chính model. Không có bằng chứng negative luôn thắng exemplar dương sai; không có gì bảo đảm recall tốt hơn CLIP assignment |
| T4 | Khả thi về kiến trúc vì giữ model hiện có và batch 1; số ảnh exemplar âm có thể tăng VRAM. **Chưa đo** thời gian/bộ nhớ, không cam kết chạy vừa |
| Công sức | Khoảng 6–10 giờ viết/kiểm adapter và log, 2–4 giờ chấm/phân tích; không tính thời gian chờ GPU và gán nhãn A2 |
| Giới hạn chạy đề xuất | T4 16 GB, tuần tự, một cấu hình. Dành tối đa 2 GPU-giờ cho pilot; dừng khi OOM/lỗi parity. Không tự giảm resolution hoặc đổi cấu hình giữa các nhánh để hoàn tất bảng |

## 6. Ứng viên thứ hai chưa chốt: P-S — kiểm “đúng một vật”

### 6.1. Điều học được từ toàn văn VA-Count

VA-Count phân biệt hai vấn đề: vùng ảnh có liên quan tới lớp đích và vùng đó có biểu diễn một exemplar phù hợp không. Bộ kiểm một vật dùng backbone CLIP đóng băng và FFN được huấn luyện. Mô-đun đếm của bài còn được huấn luyện với density loss và contrastive loss. Vì vậy **VA-Count không phải toàn bộ phương pháp chỉ ghép CLIP lúc suy luận**. [§3–4, tr. 6–10](https://arxiv.org/pdf/2407.04948v2)

Bằng chứng định lượng cần đọc cả mặt thuận và không thuận:

| Bảng/điều kiện của VA-Count | Kết quả trong paper | Hàm ý đúng mức |
|---|---|---|
| Bảng 2, CARPK: Grounding DINO → thêm single-object filter | MAE 29.72 → 18.54 | Có bằng chứng filter hữu ích ở điều kiện này; không phải CountGD++/MUCCA |
| Bảng 3, FSC-147 test: G → G + filter | MAE 54.48 → 54.27; RMSE 159.30 → 159.76 | Filter riêng gần như không giảm MAE và RMSE xấu hơn; không đủ để hứa hẹn sửa P |
| Bảng 3: thêm contrastive loss vào mô hình đã có density loss | MAE 18.93 → 17.88; RMSE 116.65 → 129.31 | Có đánh đổi; đây là **huấn luyện**, không suy ra trừ hai density map lúc inference sẽ có cùng tác dụng |
| Phụ lục A.8 | Vẫn có exemplar là cả chuỗi hạt đậu hoặc chồng vật; có ảnh count gần đúng nhưng density sai | Một vật và đúng vị trí vẫn là vấn đề mở, kể cả với phương pháp chuyên xử lý exemplar |

Nguồn: [VA-Count v2, Bảng 2–3 tr. 12; tr. 22–23](https://arxiv.org/pdf/2407.04948v2).

### 6.2. Chưa đủ điều kiện lấy checkpoint gắn vào P

Paper tr. 10 ghi backbone **CLIP ViT-B/16**, 100 epoch, split 7:3. Mã suy luận công khai nạp **ViT-B/32 + ClipClassifier**, checkpoint best_model.pth, ngưỡng xác suất > 0.8. Script huấn luyện hiện chọn **ResNetClassifier**, để dòng ClipClassifier ở trạng thái comment. [grounding_pos.py](https://raw.githubusercontent.com/HopooLinZ/VA-Count/main/grounding_pos.py), [biclassify.py](https://raw.githubusercontent.com/HopooLinZ/VA-Count/main/biclassify.py)

[README tác giả](https://github.com/HopooLinZ/VA-Count) có liên kết tải classifier, nhưng chưa xác minh nội dung checkpoint, kiến trúc tương ứng và tiền xử lý. Nhận định “chưa tái lập được từ thông tin đang kiểm” không đồng nghĩa checkpoint hỏng hoặc tác giả sai.

**Điều kiện mở lại hướng P-S:**

1. A2 xác nhận lỗi đơn vị vật thực sự xuất hiện trên dev; A3/A4 cho tín hiệu rằng exemplar sạch có ích.
2. Tải được checkpoint công bố, chốt SHA/nguồn, kiến trúc, nhãn one/multiple, preprocess và điều kiện sử dụng; đối chiếu mâu thuẫn B/16–B/32–ResNet.
3. Dùng pretrained classifier đóng băng; không huấn luyện classifier mới để lách ràng buộc “không huấn luyện”.
4. Nếu đủ điều kiện, viết bản pre-declare riêng trước chạy: giữ top-5 và CLIP τ=0.20, thêm bộ kiểm một vật trước chọn tối đa ba mẫu, fallback B0; có đối chứng P-S-gate khớp **gate và k**, cùng B0/P/C6/P+F. Ngưỡng classifier chỉ được chốt sau kiểm nguồn; chưa xem dev outcome để chọn.
5. Mục tiêu khi đó phải là cải thiện count và chất lượng exemplar **hơn đối chứng gate/k**, đồng thời không làm MAE present/FPR absent xấu đi. Không lấy số query bỏ lượt hai làm thành công.

Chưa cam kết lịch chạy, số giảm MAE hay ngưỡng của P-S. Khả năng chạy classifier nhỏ trên T4 là hợp lý về kỹ thuật, **chưa benchmark**. Hướng này có thể thất bại vì domain shift và vì “một vật” không đồng nghĩa “đúng lớp”. Chưa chốt nó thành hướng thứ hai trong lịch triển khai.

## 7. Pre-declare cho N/P±

Các ngưỡng −0.30, +0.25 dưới đây là **mức thực dụng đề xuất trước chạy**, không xuất phát từ paper, không phải tính toán power và không là dự báo hiệu quả.

### 7.1. Giả thuyết, dữ liệu và đối chứng

| Nội dung | Khai báo |
|---|---|
| H-Ntext | N0 có thể tốt hơn B0 nhờ đối chứng bằng tên lớp âm |
| **H-Nvisual — giả thuyết chính** | N± giảm MAE so với N0, đồng thời N± tốt hơn N+ khi giữ nguyên mẫu dương và gate; lợi ích không chỉ từ bỏ lượt hai |
| Dữ liệu | Toàn bộ dev_test_v2: 20 ảnh/60 query, 40 present/20 absent theo manifest đã khóa; rà hash và số lượng trước chạy. Không chọn lại ảnh theo lỗi |
| Phạm vi suy luận | Dev đã được dùng nhiều lần, nên đây là **thăm dò có khai báo trước**, không phải đánh giá độc lập |
| Đối chứng bắt buộc | B0, B2, P (τ=0.20, M=5), C6, P+F; ba biến thể N0/N+/N± |
| Công bằng nền tảng | Tất cả suy luận cần so chạy trong cùng job/nền tảng T4, cùng checkpoint, preprocessing, RNG và dữ liệu. Chia sẻ forward/raw khi đầu vào giống. Không trộn số A2000 cũ với số T4 mới |
| F | Dùng đúng bounds/threshold đã khóa riêng cho C6 và P+F; chỉ báo, không chọn lại. Không tạo N+F trong phép thử này |
| PΔ/P-gate | Chỉ bổ sung cột tham khảo nếu nhận được artifact và xác nhận cùng điều kiện. Không coi MAE tổng người báo là dữ liệu ghép cặp |
| Nhãn chưa chắc | Giữ quy tắc dữ liệu hiện có; gắn cờ trước khi xem output mới, báo độ nhạy giữ/bỏ theo nhóm ảnh/query định trước; không sửa nhãn để tăng hiệu quả |

### 7.2. Metric và phân tích

- **Chính:** ΔMAE(N± − N0), ghép cặp theo query rồi bootstrap theo **ảnh**; âm là tốt.
- **Ablation bắt buộc:** ΔMAE(N± − N+), N+ − N0, N0 − B0. N± − N+ tách phần thêm mẫu âm vì k dương và gate giống nhau.
- **Thực dụng:** MAE/RMSE tổng; MAE present; FPR_absent = tỷ lệ absent có predicted count > 0; mean absent count; sai số có dấu, tổng đếm thừa/thiếu.
- **Theo nhóm:** cặp dễ nhầm/khác hẳn bằng nhãn nhóm có sẵn, present/absent; luôn báo n ảnh/n query. Nhóm mật độ chỉ mô tả nếu dev có đủ dữ liệu, không suy luận tới FSC-147 >40 từ dev.
- **Mẫu giả:** tỷ lệ mẫu đúng lớp, đơn vật, số mẫu mỗi query, coverage, fallback; nhãn chưa chắc báo riêng. Không dùng nhãn này làm đầu vào các nhánh tự động.
- **Wrong-class/recall:** shared-box IoU ≥ 0.8 với ghép một-một chỉ là chẩn đoán. Để kết luận “bớt nhầm lớp”, cần kiểm mù lớp thật và vật bị mất; point-in-box chỉ là xấp xỉ, không gọi AP/recall bbox chuẩn.
- **Thống kê:** bootstrap ghép cặp 10.000 lần, resample 20 ảnh cùng các query đi kèm, seed 20261204; báo CI percentile 95%. Chỉ một contrast chính; CI các contrast khác là phụ/thăm dò, không săn p-value giữa nhiều bảng.

Kiểm mù đầu ra có thể dùng một mẫu cố định trước chạy để giảm công: tối đa 5 box/query/nhánh N0, N+, N±, lấy ngẫu nhiên không phụ thuộc score với seed 20261204. Báo tỷ lệ sai lớp trung bình theo query có box, kèm số query không có box; không coi mẫu này là tỷ lệ micro trên mọi box. Coverage vật đúng dùng bảng đối sánh với nhãn điểm/người kiểm, nêu rõ giới hạn proxy và xử lý vật/box trùng. Nếu không làm phần kiểm lớp, chỉ kết luận về lỗi đếm, không kết luận cơ chế wrong-class đã được giải quyết.

### 7.3. Tiêu chí quyết định trước chạy

| Mức kết luận | Điều kiện |
|---|---|
| **Có tín hiệu đáng theo tiếp về lượt hai** | N± − N0 ≤ −0.30 MAE; MAE present của N± không tăng quá 0.25 so với N0; FPR_absent và mean absent count không tăng. Nếu chỉ giảm MAE bằng bù trừ present/absent, ghi đánh đổi |
| **Có tín hiệu riêng của exemplar âm** | Ngoài điều kiện trên, N± − N+ ≤ −0.30 MAE; kiểm xác nhận cùng gate/k dương. Nếu không đạt, chưa có cơ sở nói exemplar âm đóng góp |
| **Có ý nghĩa thực dụng so với cách đơn giản** | N± − C6 ≤ −0.30 MAE, present không kém C6 quá 0.25, FPR/mean absent không tăng. Luôn trình bày cả P+F; nếu còn kém P+F thì không đề xuất thay pipeline chính |
| **Bằng chứng còn yếu** | Đạt mức giảm điểm nhưng CI chứa 0: chỉ là tín hiệu dev; không gọi cải thiện chắc chắn. CI không chứa 0 trên dev tái dùng vẫn không biến thành xác nhận độc lập |
| **Thất bại của giả thuyết sửa pseudo** | N0 tốt nhưng N± không hơn N0; hoặc N± không hơn N+; hoặc cải thiện chỉ từ giảm recall/báo 0 nhiều hơn | 
| **Dừng kỹ thuật** | Sai parity, sai mapping token/coordinate, OOM hoặc thiếu output; không bỏ các query lỗi rồi công bố bảng tốt |

Kết quả N0 tốt còn N± kém phải được báo là **lợi ích của negative text, chưa có lợi ích của pseudo dương/âm**. Không đổi tên N0 thành một P mới để giữ câu chuyện ban đầu.

Kết quả không đạt các ngưỡng thực dụng không được diễn giải là chứng minh hiệu ứng bằng 0; đó là quyết định không tiếp tục theo tiêu chí đã khai báo.

## 8. Đối chiếu ý tưởng cũ và giới hạn tính mới

| Ý tưởng đã có | Nguồn đã đọc | Kế hoạch này khác ở đâu? |
|---|---|---|
| Kiểm pseudo trước lượt hai; oracle mẫu đúng | Kế hoạch sửa pipeline 27/10, §3 và §3.6 | **Không phải ý tưởng mới.** Nay ràng buộc cùng k/gate, đo coverage top-5, tách nhãn lớp/đơn vị vật, cập nhật theo kết quả âm P/PΔ |
| Negative prompting của CountGD++ | Đánh giá paper 27/10, C7; điểm yếu 22/11, hướng 2 | **Đã được đề xuất trước.** Nay cụ thể hóa API, nguồn tên âm không dùng GT, và N0/N+/N± để tách đóng góp |
| CLIP assignment giữa lớp | Thử nghiệm dev 22/11 được ghi trong báo cáo điểm yếu | N/P± dùng biểu diễn/attention và score dương–âm gốc, không gán lớp hậu xử lý bằng cosine CLIP. Tuy vậy rủi ro mất recall vẫn còn |
| PΔ margin | Kế hoạch 02/12 và số Trí báo | Không tiếp tục tối ưu margin trước khi biết lợi ích có vượt gate hay không |
| Kiểm “một vật” | N4 đã đề cập; VA-Count có classifier học riêng | **Không mới về ý tưởng.** Chưa có bộ kiểm đã xác minh tương thích để đưa vào lịch chạy |
| F và DAVE | Related Work nội bộ so F với CLIP verification theo cụm của DAVE | N/P± can thiệp vào prompt/lượt hai, khác vị trí với F. **Chưa đọc toàn văn DAVE trong phiên này**, nên không khẳng định đã khảo sát hết prior art hoặc tính mới so với DAVE |

Đóng góp khả dĩ của lần mở rộng là **kiểm chứng có đối chứng xem negative prompting sẵn có có cứu được tự chọn mẫu trên ảnh nhiều loại không**, cùng phân tích lý do thành công/thất bại. Không nhận đóng góp thuật toán positive/negative exemplar của paper gốc.

## 9. Thứ tự công việc và phần có thể dùng ngay

| Ưu tiên | Công việc | Điều kiện/đầu ra |
|---|---|---|
| 0 | Lưu tài liệu nghiên cứu này, giữ báo cáo chính và kết quả khóa | Đã có cơ sở viết Future Work; chưa cần chạy |
| 1 | A1–A2: rà nguồn mẫu và nhãn exemplar trên toàn dev | Báo coverage, precision, đơn vị vật và fallback; A0 bổ sung khi Trí gửi |
| 2 | Chuẩn bị adapter N và kiểm hợp đồng API; chốt manifest/tên âm/hash/metric | Không đổi phương pháp sau khi xem outcome |
| 3 | A3 và N0/N+/N± cùng các đối chứng, sau khi được phép chạy | A3 giải thích P; N kiểm hướng đã chọn. Hai mục trả lời hai câu hỏi, không dùng A3 để chọn hậu nghiệm nhánh N đẹp nhất |
| 4 | Phân tích theo bảng quyết định; ghi cả kết quả âm | Nếu N không vượt N0/C6 thì dừng mở rộng; không tăng thêm một lưới tuning |
| 5 | Chỉ xét P-S nếu đủ điều kiện §6 | Chưa chiếm lịch triển khai hiện tại |

Theo [AGENTS.md](C:/Users/diosodumb/Documents/CS331/AGENTS.md), quy tắc 4: **“Ask Trí before running evaluator/self-test/inference/training or other experiments.”** Tài liệu này chỉ chuẩn bị nghiên cứu; chưa chạy các việc đó và không thay người dùng/Trí ký duyệt.

**Có thể đưa vào Future Work hiện tại, với nhãn AI và sau người kiểm duyệt:** nêu ba việc có cơ sở: kiểm coverage/chất lượng/tác dụng exemplar; khảo sát negative prompting gốc với đối chứng N0/N+/N±; xem xét bộ kiểm đơn vị vật khi checkpoint được xác minh. Chỉ viết là hướng dự kiến, không thêm bảng kết quả giả hoặc hứa hẹn khắc phục người–xe/FSC-147.

Nếu cần xác nhận độc lập sau dev, phải có **tập ảnh mới thực sự chưa dùng để chỉnh**, rà trùng và lịch sử sử dụng, khóa giao thức trước chạy, ưu tiên đủ cặp khác hẳn và present/absent. Chưa có tính power nên không khẳng định một con số ảnh tùy ý là đủ. Không chạy lại test cũ, không dùng p4_unseen_v1 để tuning.

## 10. Những điểm chưa kiểm chứng cần giữ công khai

1. Chưa có artifact PΔ/P-gate; tạm bỏ qua theo người dùng. Các số trong §3 chưa được kiểm độc lập, không có CI đầy đủ.
2. Chưa biết coverage mẫu đúng/đơn vật top-5 trên toàn dev; N4 không thay được phép đo này.
3. Chưa biết mẫu đúng có cải thiện lượt hai; kiến trúc và ví dụ điểm số chưa đủ xác lập nguyên nhân chủ đạo.
4. N/P± có cơ sở paper và API, nhưng chưa kiểm tương thích checkpoint trên GPU, chưa benchmark T4, chưa có kết quả MUCCA.
5. Chưa xác minh checkpoint classifier VA-Count; lệch paper–code là lý do hoãn P-S, không phải bằng chứng bác bỏ phương pháp.
6. Hai paper được đọc kỹ để quyết định hướng, không phải khảo sát đầy đủ mọi phương pháp mới. Không khẳng định novelty hoặc ưu thế so với toàn bộ literature.
7. Dev đã được dùng nhiều lần. Dù khai báo trước phép thử tiếp, không được gọi kết quả trên dev là test độc lập.

**Việc cần nhận sau, không chặn kế hoạch hiện tại:** artifact PΔ/P-gate và xác nhận quyền chạy các phép kiểm/experiment khi nhóm muốn triển khai. Không yêu cầu người dùng gửi lại ngay để hoàn tất tài liệu này.

