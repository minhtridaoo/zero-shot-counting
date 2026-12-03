# Hướng thử PΔ: chọn pseudo-exemplar bằng độ phân biệt với lớp đối chứng

- **Đồ án:** CS331 — CountGD++ trên ảnh nhiều loại vật, không huấn luyện lại.
- **Ngày lập:** 02/12/2026.
- **Trạng thái:** Đề xuất nghiên cứu; chưa triển khai, chưa chạy thí nghiệm, chưa có kết quả của PΔ.
- **Phạm vi:** Một hướng sửa nhánh P; không thay cấu hình freeze v2, báo cáo chính hoặc slide hiện tại.
- **Nhãn AI:** Tài liệu này do trợ lý AI (Codex) soạn từ mã nguồn, kết quả và trao đổi của nhóm. Trí và Triệu cần kiểm duyệt trước khi dùng làm bản khai báo thí nghiệm hoặc đưa vào báo cáo học thuật.

## 1. Mục tiêu và câu hỏi nghiên cứu

P hiện kiểm tra một crop có đủ giống tên lớp đích hay không. PΔ bổ sung câu hỏi: **crop đó có giống lớp đích hơn các lớp đối chứng hay không?**

Mục tiêu của phép thử là phân biệt hai khả năng:

1. P chưa giúp vì cách kiểm và xếp hạng pseudo-exemplar chưa chọn được mẫu phù hợp.
2. Chọn mẫu tốt hơn vẫn không giúp đáng kể, vì lượt 2 còn có vấn đề khi sử dụng exemplar.

Không mặc định khả năng thứ nhất là đúng. Cũng không coi giảm số lần chạy lượt 2 là bằng chứng cho việc chọn mẫu tốt hơn.

**Câu hỏi chính:** Với cùng tập ứng viên lượt 1, PΔ có cải thiện chất lượng mẫu được chọn và giảm lỗi đếm so với P gốc và một đối chứng chỉ thay đổi việc bật/tắt lượt 2 cùng số lượng exemplar không?

**Câu hỏi thực dụng:** Nếu có cải thiện nhánh P, PΔ có vượt được C6 = B0+F hay không?

## 2. Bằng chứng hiện có và giả thuyết cần kiểm

| Nội dung | Trạng thái bằng chứng | Hàm ý cho hướng thử |
|---|---|---|
| P hiện lấy tối đa M ứng viên, lọc bằng cosine CLIP, rồi chọn tối đa ba mẫu theo thứ hạng CountGD++ | Đã đối chiếu mã `top_candidates`, `choose` và `ClipVerifier.score` | CLIP hiện đóng vai trò điều kiện qua cửa, không trực tiếp xếp hạng độ phân biệt lớp |
| P và B2 có cùng tập exemplar ở 108/120 query test | Kết quả hậu kiểm đã lưu; không có nghĩa mọi query trong số này đều có ba exemplar | P thường không thay đổi đầu vào, nhưng số này chưa xác định nguyên nhân |
| P+F chưa cho thấy lợi ích bổ sung rõ so với B2+F; C6 có MAE test thấp nhất theo ước lượng điểm | Bằng chứng trên test đã khóa; các pipeline có F hiệu chỉnh riêng | Chưa thể quy toàn bộ khác biệt cho riêng P; không dùng kết quả test để chỉnh PΔ |
| N4 ghi nhận exemplar sai lớp hoặc chứa nhiều vật | Mẫu các câu lỗi chọn có chủ đích, không đại diện toàn bộ tập | Cần kiểm chất lượng exemplar trên dev theo quy tắc định trước |
| Assignment CLIP cứng giảm shared box nhưng làm MAE present tăng | Bằng chứng thăm dò trên dev | PΔ vẫn có rủi ro loại mẫu đúng; phải đo cả chất lượng mẫu, coverage và fallback |

**Giả thuyết H-PΔ:** Một số ứng viên qua ngưỡng CLIP tuyệt đối với lớp X nhưng còn phù hợp hơn với lớp khác. Kiểm margin giữa các lớp và xếp hạng theo margin có thể chọn exemplar phù hợp hơn cho lượt 2.

Đây là giả thuyết, chưa phải lời giải thích đã được xác nhận cho thất bại của P. Ngưỡng 0.20 có thể là một yếu tố, nhưng dữ liệu hiện có chưa chứng minh việc tăng ngưỡng sẽ giải quyết vấn đề.

## 3. Thiết kế PΔ

### 3.1. Giữ nguyên nguồn ứng viên

Với ảnh I và query X:

1. Chạy CountGD++ lượt 1 như B0.
2. Lấy tối đa **M = 5** ứng viên theo đúng quy tắc P hiện tại: điểm token đích > 0.23, xếp giảm dần theo CountGD++, cùng quy tắc giới hạn tọa độ và loại crop suy biến.
3. Giữ nguyên checkpoint, revision, tiền xử lý CLIP và mẫu câu `a photo of {prompt}`.

Không mở rộng M trong phép thử đầu. Nếu top-5 không có vật đúng, PΔ không thể chọn ra một exemplar đúng từ tập này; đó là một giới hạn cần đo, không phải lý do tự ý đổi tập ứng viên sau khi xem kết quả.

### 3.2. Ngân hàng tên lớp đối chứng

Đề xuất dùng **bộ từ vựng lớp cố định của MUCCA**, gồm các tên lớp trong metadata của bộ dữ liệu. Với query X, tập đối chứng là tất cả lớp còn lại:

\[
\mathcal N(X)=\mathcal V\setminus\{X\}.
\]

- Chốt và lưu danh sách tên lớp, ánh xạ query–class, template và mã băm trước khi chạy.
- Chỉ đọc danh mục tên lớp; không dùng danh sách lớp có mặt trong từng ảnh, GT count hoặc nhãn điểm để tạo đối chứng.
- Nếu một query không ánh xạ được vào danh mục đã chốt, dừng kiểm tra cấu hình; không tự suy ra lớp từ ảnh hay GT.
- Rà trước tên trùng/đồng nghĩa và lớp có quan hệ bao hàm. Nếu phải thay ngân hàng lớp, ghi phiên bản mới trước khi chạy và không thay sau khi nhìn kết quả.

Đây là thiết lập **biết trước bộ từ vựng MUCCA**. So với P chỉ dùng tên lớp đích, PΔ sử dụng thêm thông tin về các tên lớp có thể gặp. Cần công bố khác biệt này; chưa được suy rộng kết quả sang mọi tên lớp tùy ý.

### 3.3. Tính margin và chọn mẫu

Gọi cosine CLIP đã chuẩn hóa là:

\[
c(b,t)=\cos\big(f_{\mathrm{image}}(\operatorname{crop}(I,b)),f_{\mathrm{text}}(t)\big).
\]

Với ứng viên b và lớp đích X:

\[
m(b,X)=c(b,X)-\max_{Y\in\mathcal N(X)}c(b,Y).
\]

Ứng viên được nhận nếu đồng thời:

\[
\operatorname{valid}(b),\qquad c(b,X)\ge 0.20,\qquad m(b,X)>0.
\]

Xếp các ứng viên được nhận theo:

1. Margin giảm dần.
2. Nếu hòa: điểm CountGD++ giảm dần.
3. Nếu vẫn hòa: `proposal_id` tăng dần để bảo đảm quyết định xác định.

Chọn tối đa ba mẫu. Nếu không có mẫu nào đạt, trả kết quả B0 như fallback hiện tại. Nếu có mẫu, chạy lượt 2 với các mẫu được chọn, giữ nguyên cách chấm và ngưỡng cuối 0.23.

**Phép thử đầu không thêm F vào đầu ra PΔ.** C6 vẫn là đối chứng thực dụng riêng. Việc hiệu chỉnh F cho PΔ, nếu thực hiện sau này, phải là một thí nghiệm khác để tránh trộn tác dụng chọn mẫu với tác dụng bộ lọc.

Margin là chênh lệch cosine, **không phải xác suất đã hiệu chuẩn**. Điều kiện margin > 0 chỉ nói lớp đích đứng đầu trong ngân hàng đang xét, không bảo đảm crop đúng lớp hoặc chứa đúng một vật.

### 3.4. Mã giả

```text
candidates = top_candidates_from_stage1(M=5, score_threshold=0.23)
scores = CLIP(candidates, fixed_class_vocabulary)

for candidate in candidates:
    target_score = scores[candidate, target_class]
    negative_score = max(scores[candidate, other_classes])
    margin = target_score - negative_score

eligible = valid candidates with target_score >= 0.20 and margin > 0
selected = top 3 eligible by (margin DESC, CountGD score DESC, proposal_id ASC)

if selected is empty:
    return B0
else:
    return CountGD++ stage2(selected, final_threshold=0.23)
```

## 4. Đối chứng để phân biệt chọn mẫu tốt hơn với giảm dùng lượt 2

| Biến thể | Định nghĩa | Vai trò |
|---|---|---|
| B0 | Một lượt, cấu hình hiện tại | Mốc không dùng exemplar |
| C6 | B0+F, dùng cấu hình F đã khóa từ dev | Mốc thực dụng; không hiệu chỉnh lại cho phép thử này |
| P gốc | M=5, cosine ≥0.20, tối đa ba mẫu theo thứ hạng CountGD++ | Mốc trực tiếp của thay đổi PΔ |
| PΔ | Chọn mẫu theo quy tắc ở mục 3 | Phương pháp cần kiểm |
| P-gate | Với mỗi query, dùng cùng số mẫu k mà PΔ chọn. Nếu k=0 trả B0; nếu k>0 lấy top-k ứng viên hợp lệ theo thứ hạng CountGD++ gốc rồi chạy lượt 2 | Kiểm soát việc bật/tắt lượt 2 và số lượng mẫu, giúp đánh giá riêng lựa chọn danh tính exemplar |

P-gate không dùng GT. Nó dùng kết quả quyết định của PΔ để tạo một đối chứng có cùng lịch chạy lượt 2 và cùng số mẫu.

- PΔ tốt hơn P nhưng không hơn P-gate: lợi ích có thể chủ yếu đến từ bỏ lượt 2 hoặc giảm số mẫu.
- PΔ tốt hơn P-gate và chất lượng mẫu cũng tốt hơn: bằng chứng phù hợp với giả thuyết cách chọn mẫu có ích, nhưng vẫn chỉ trong phạm vi dev.
- PΔ chỉ ngang B0 do gần như luôn fallback: chưa chứng minh sửa được việc sử dụng exemplar.

Các biến thể trên chưa tách riêng hiệu ứng **lọc bằng margin** với **xếp hạng bằng margin**. Nếu phép thử đầu có tín hiệu, một ablation sau đó có thể tách hai bước; không bổ sung nhiều nhánh ngay trong lần thử đầu.

## 5. Bản đề xuất pre-declare

> Mục này là bản nháp để nhóm chốt trước khi chạy. Tại thời điểm viết, chưa có bản đăng ký đã khóa hoặc kết quả PΔ. Các mức 0.3 và 10 điểm phần trăm bên dưới là ngưỡng thực dụng đề xuất, không lấy từ một tiêu chuẩn của paper.

### 5.1. Dữ liệu và điều kiện chạy

| Hạng mục | Quy định đề xuất |
|---|---|
| Tập dùng | Toàn bộ dev v2: 20 ảnh, 60 query |
| Không dùng để phát triển | Test v2 hiện tại, p4_unseen_v1, 300 ảnh khảo sát FSC-147 đã có kết quả |
| Tham số thử đầu | M=5; cosine đích ≥0.20; margin >0; tối đa ba exemplar; ngưỡng lượt 1/lượt 2 giữ nguyên |
| Lưới tham số | Không có trong lần đầu. Không tăng M, đổi margin hoặc thêm context sau khi thấy kết quả rồi gộp thành cùng một phép thử |
| Máy chuẩn | Cùng một môi trường Kaggle/Colab T4, checkpoint/revision và code snapshot cho các biến thể so sánh |
| Cache | Chỉ tái sử dụng khi xác minh nguồn, cấu hình và tính tương thích. Nếu không xác minh được, chạy lại các đối chứng trên dev trong cùng môi trường |
| Vai trò của dev | Thăm dò cơ chế. Dev đã được dùng để chọn cấu hình trước đây; kết quả này không là xác nhận độc lập |
| Output | Thư mục và run ID mới; không ghi đè output, manifest hoặc freeze cũ |

Các hướng nảy sinh sau khi đã xem test phải được ghi nhận là nghiên cứu tiếp nối. Không dùng test hiện tại để chọn biến thể PΔ, và không thay phương pháp chính đã khai báo của báo cáo cũ.

### 5.2. Kiểm chất lượng exemplar

Kiểm các crop top-5 của **toàn bộ query dev**, không chỉ các ví dụ PΔ làm tốt. Với 60 query, có tối đa 300 crop trước khi loại trùng hoặc thiếu ứng viên.

Người kiểm được thấy crop, ảnh gốc và tên lớp cần đếm, nhưng không thấy điểm CLIP, thứ hạng margin hoặc biến thể đã chọn crop. Chốt quy tắc nhãn trước khi xem đầu ra so sánh:

- `single_target`: một vật đích rõ ràng, phù hợp làm mẫu.
- `wrong_class`: vật thuộc lớp khác, không có vật đích rõ ràng.
- `multi_object`: chứa nhiều vật đáng kể, dù có thể chứa vật đích.
- `uncertain`: không đủ căn cứ quyết định.

Không coi `multi_object` mặc nhiên là `wrong_class`. Tuy nhiên, tiêu chí exemplar nghiêm ngặt dưới đây chỉ tính `single_target` là đạt.

Các chỉ số cơ chế phải báo cùng nhau:

1. **Chất lượng mẫu được chọn:** tỷ lệ `single_target` trong số exemplar được chọn ở query present. Báo cả tử số/mẫu số; `uncertain` giữ trong mẫu số của chỉ số nghiêm ngặt và trình bày riêng.
2. **Độ phủ của nguồn ứng viên:** tỷ lệ query present có ít nhất một `single_target` trong top-5.
3. **Độ phủ của bộ chọn:** tỷ lệ query present mà biến thể chọn được ít nhất một `single_target`.
4. **Mức can thiệp:** tỷ lệ query thay đổi tập exemplar, phân bố số mẫu 0/1/2/3, tỷ lệ fallback B0 và tỷ lệ chạy lượt 2.
5. **Query absent:** báo tỷ lệ vẫn chọn exemplar và số mẫu được chọn. Không gộp vào mẫu số đánh giá chất lượng mẫu present vì absent không có exemplar đích hợp lệ.

Nhãn kiểm người chỉ dùng đánh giá cơ chế sau khi khóa quy tắc chọn. Không đưa nhãn này vào PΔ để chọn mẫu hay chỉnh margin.

### 5.3. Chỉ số kết quả đếm

- MAE toàn bộ query.
- MAE present.
- FPR absent và số đếm trung bình ở absent.
- MAE theo hai nhóm cặp dễ nhầm/khác hẳn, tách present nếu đủ dữ liệu.
- Tổng sai số đếm dư và đếm thiếu.
- Thời gian mỗi query, tỷ lệ thực sự chạy lượt 2 và bộ nhớ GPU đỉnh.

Nếu báo CI, dùng chênh lệch paired bootstrap theo **ảnh**, cùng các query của ảnh được lấy lại chung; ghi rõ CI dev mang tính thăm dò. Không coi 60 query là 60 quan sát độc lập. Không chọn cấu hình bằng CI đẹp nhất.

Shared box có thể báo phụ, nhưng không phải tiêu chí thành công chính của phép thử sửa exemplar. Giảm shared box bằng cách bỏ quá nhiều vật đích không phải cải thiện đáng chấp nhận.

### 5.4. Tiêu chí thành công và thất bại đề xuất

**Mức A — có tín hiệu sửa được nhánh P:** yêu cầu đồng thời:

1. MAE PΔ thấp hơn cả P gốc và P-gate ít nhất **0.3 vật/query**.
2. MAE present và FPR absent không cao hơn từng đối chứng P gốc và P-gate.
3. Tỷ lệ exemplar `single_target` tăng ít nhất **10 điểm phần trăm** so với P gốc, đồng thời độ phủ bộ chọn ở query present không giảm.

**Mức B — có tín hiệu cải thiện pipeline thực dụng:** ngoài Mức A, MAE PΔ thấp hơn C6 ít nhất **0.3**, MAE present và FPR absent không cao hơn C6.

Nếu số mẫu được chọn quá ít hoặc không có exemplar ở present khiến tỷ lệ chất lượng không xác định, không được coi là đạt tiêu chí chất lượng. Báo số lượng thực tế và diễn giải như một biến thể chủ yếu fallback về B0.

| Kết quả quan sát được | Cách kết luận trung thực |
|---|---|
| Mẫu tốt hơn, MAE không tốt hơn | Cải thiện bộ chọn chưa chuyển thành cải thiện đếm; cần nghiên cứu cách lượt 2 sử dụng mẫu |
| MAE tốt hơn P, không hơn P-gate | Chưa tách được lợi ích chọn mẫu khỏi lợi ích giảm/bỏ lượt 2 |
| Tốt hơn P và P-gate, chưa hơn C6 | Có tín hiệu cải thiện nhánh P, chưa có lợi thế thực dụng so với bộ lọc một lượt |
| Chất lượng mẫu cao nhưng độ phủ giảm mạnh | Bộ chọn quá khắt khe; chưa đạt mục tiêu sửa P theo tiêu chí đề xuất |
| Top-5 hiếm có mẫu đúng | Giới hạn nằm ở nguồn ứng viên; không kết luận đơn giản rằng tăng margin hay tăng τ sẽ giải quyết |
| Đạt Mức B trên dev | Đủ lý do lập nghiên cứu tiếp; chưa được gọi là cải thiện đã xác nhận trên dữ liệu độc lập |

Nếu muốn thay đổi thiết kế sau lần thử này, viết một bản khai báo mới, lưu toàn bộ kết quả cũ và thừa nhận dev đã được sử dụng thêm. Xác nhận cuối cùng cần tập mới độc lập; không chạy lại test v2 hiện tại để chọn phương pháp.

## 6. Kế hoạch triển khai và tính khả thi

| Việc | Thay đổi cụ thể | Công sức ước tính |
|---|---|---|
| Chốt giao thức | Ngân hàng tên lớp, thứ tự tên, mapping query, tiêu chí, output schema và seed | 1–2 giờ |
| CLIP chấm nhiều lớp | Mở rộng từ một prompt sang ma trận crop × tên lớp; cache text embeddings, mỗi crop chỉ cần mã hóa ảnh một lần | 2–3 giờ |
| Bộ chọn PΔ/P-gate | Hàm chọn riêng, tie-break xác định, không đổi hàm P gốc hoặc file freeze | 1–2 giờ |
| Kiểm tính đúng | Kiểm margin, mask lớp đích, trường hợp hòa, crop suy biến, fallback và P-gate dùng đúng k | 1–2 giờ |
| Kiểm người và tổng hợp | Xuất crop mù, gán nhãn, bảng metric và diễn giải thất bại | 3–5 giờ |

Tổng công sức dự kiến khoảng **1–2 ngày**, tùy tốc độ kiểm người; chưa bao gồm thời gian chờ GPU. Đây là ước tính, chưa có benchmark runtime của PΔ.

Không cần checkpoint mới hoặc cập nhật trọng số. Mô hình CountGD++ và CLIP hiện có đã chạy trên T4; PΔ bổ sung text embeddings và phép nhân ma trận nhỏ. Khả thi dự kiến trên T4 khi giữ cách nạp mô hình/batching hiện tại, nhưng vẫn cần đo bộ nhớ và thời gian thực tế.

Các vị trí liên quan trong mã hiện tại:

- [Bộ tạo ứng viên và CLIP verifier](C:/Users/diosodumb/Documents/CS331/experiments/countgdpp/pseudo_clip_verifier.py).
- [Runner P hai lượt](C:/Users/diosodumb/Documents/CS331/experiments/countgdpp/run_b2_verified_pseudo.py).
- [Freeze v2 để đọc cấu hình đối chứng, không sửa](C:/Users/diosodumb/Documents/CS331/results/countgdpp/freeze_v2_20261111.json).

Mỗi query cần lưu tối thiểu: box/proposal ID, điểm CountGD++, cosine lớp đích, lớp đối chứng mạnh nhất và cosine của nó, margin, danh sách mẫu được chọn, lý do loại/fallback, việc có chạy lượt 2 và output cuối.

## 7. Rủi ro và giới hạn

1. **CLIP vẫn có thể nhầm.** Margin chỉ biểu thị thắng trong tập tên lớp, không bảo đảm đúng ngữ nghĩa.
2. **Crop nhiều vật.** Crop chứa cả người và xe có thể gây so sánh không rõ ràng; phép thử đầu chưa thêm mô hình tách vật.
3. **Ứng viên bị giới hạn.** PΔ chỉ sắp lại/lọc top-5; không khôi phục vật đích không có trong tập này.
4. **Ngân hàng lớp ảnh hưởng kết quả.** Nhiều tên gần nghĩa có thể làm margin nhỏ; thiếu lớp gây nhầm có thể làm margin tự tin giả.
5. **Khác lượng thông tin đầu vào.** PΔ biết bộ từ vựng lớp; cần công bố, không gán toàn bộ lợi ích cho một công thức tốt hơn trong điều kiện thông tin giống hệt.
6. **Có thể chỉ trở thành B0 có điều kiện.** P-gate và thống kê fallback là bắt buộc để phát hiện điều này.
7. **Mẫu dev nhỏ và đã dùng nhiều lần.** Không chứng minh chắc lợi ích ở nhóm người–xe hoặc giải quyết hạn chế thống kê chỉ bằng thuật toán mới.
8. **Không trực tiếp xử lý ảnh dày.** PΔ chưa thay đổi F, scale ảnh hay khả năng phát hiện vật nhỏ; không hứa sửa được suy giảm trên FSC-147.

## 8. Cơ sở khoa học và mức độ mới

| Tài liệu | Liên hệ với PΔ | Phạm vi đã đọc để lập đề xuất |
|---|---|---|
| Niki Amini-Naieni, Andrew Zisserman. *CountGD++: Generalized Prompting for Open-World Counting*. Preprint 2025; CVPR 2026 theo repo tác giả. [Paper](https://arxiv.org/html/2512.23351v2), [repo](https://github.com/niki-amini-naieni/CountGDPlusPlus/) | Mô hình đã có positive/negative prompts và cơ chế loại ứng viên nghiêng về negative. PΔ dùng so sánh lớp ở bộ chọn exemplar CLIP bên ngoài, không phải cùng cơ chế nội bộ | Các phần kiến trúc/prompt và exemplar liên quan; phụ lục inference. Không đọc trọn toàn văn |
| Huilin Zhu, Jingling Yuan, Zhengwei Yang, Yu Guo, Zheng Wang, Xian Zhong, Shengfeng He. *Zero-shot Object Counting with Good Exemplars*. ECCV 2024. [Paper](https://arxiv.org/html/2407.04948v1), [repo](https://github.com/HopooLinZ/VA-Count) | Cơ sở cho việc xem chất lượng exemplar và phân biệt mẫu tốt/xấu là vấn đề trung tâm. VA-Count có thành phần học; PΔ không sao chép nguyên phương pháp đó | Abstract, Algorithm 1, phần Exemplar Enhancement và mô tả Noise Suppression liên quan. Không đọc trọn toàn văn |

Đây là **một biến thể thử nghiệm tiếp nối của nhóm**, chưa được xác minh là đóng góp thuật toán mới so với toàn bộ tài liệu. Nó giao với ý tưởng margin/đối chứng lớp mà nhóm đã thảo luận. Phần được cụ thể hóa ở đây là: thay đổi đúng bộ chọn P, giữ các tham số gốc cho lần đầu, dùng ngân hàng tên lớp không phụ thuộc GT từng ảnh, và thêm P-gate để kiểm nguyên nhân cải thiện.

Nếu PΔ có tín hiệu, một nghiên cứu tiếp theo nên đối chiếu với **native negative prompting của CountGD++**. Không gộp native negative prompting vào lần thử đầu vì sẽ đồng thời đổi đường suy luận và cách chọn exemplar.

## 9. Nguồn nội bộ và việc cần chốt trước khi chạy

Nguồn đã dùng:

- [Kết quả dev D9](C:/Users/diosodumb/Documents/CS331/reports/DEV_V2_D9_KET_QUA_20261111.md).
- [Kết quả test cuối — chỉ dùng làm bối cảnh nghiên cứu tiếp nối](C:/Users/diosodumb/Documents/CS331/reports/KET_QUA_TEST_CUOI_20261111.md).
- [Hậu kiểm exemplar và số tập mẫu không đổi](C:/Users/diosodumb/Documents/CS331/results/countgdpp/p1_test_kaggle_t4_20261111_1430_posthoc_20261111/pseudo_exemplars.json).
- [Rà soát N4](C:/Users/diosodumb/Documents/CS331/reports/RA_SOAT_TRIEU_N4_20261029.md).
- [Kết quả assignment CLIP trên dev](C:/Users/diosodumb/Documents/CS331/reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md).

Trước khi thực thi, nhóm cần chốt:

- [ ] Danh sách tên lớp và ánh xạ query; không sử dụng thông tin lớp có mặt từng ảnh.
- [ ] Định nghĩa nhãn kiểm người và cách xử lý crop nhiều vật/không chắc.
- [ ] Tiêu chí Mức A/Mức B, đối chứng P-gate và bộ metric.
- [ ] Mã nguồn/revision, máy T4, run ID và thư mục output mới.
- [ ] Bản pre-declare được lưu và khóa trước khi xem kết quả PΔ.

**Đầu ra mong muốn của lần thử:** một bảng chất lượng exemplar, một bảng kết quả đếm của năm biến thể, thống kê fallback và một kết luận phân biệt rõ “sửa được chọn mẫu”, “chỉ giảm dùng lượt 2” hoặc “chưa cải thiện”. Không cần sửa báo cáo/slide hiện tại để thực hiện nghiên cứu này.
