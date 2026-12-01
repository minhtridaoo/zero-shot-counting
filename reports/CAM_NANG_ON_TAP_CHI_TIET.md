---
title: "Cẩm nang ôn tập chi tiết — Đồ án CS331: đếm đúng class trong ảnh nhiều class với CountGD++"
subtitle: "Mỗi bước giải thích theo thứ tự Vì sao → Là gì → Làm thế nào → Số liệu từ đâu · Bản 27/11/2026, sửa 01/12: số trang khớp slide 47 trang (bản Trí sửa ngày 01/12), đi theo đúng thứ tự slide (phiếu chấm mục 1 → 7)"
---

# Cách đọc tài liệu này

**Vì sao có bản này.** Cẩm nang cũ (`CAM_NANG_DO_AN_CS331.md`) chủ yếu liệt kê số liệu. Đọc xong vẫn khó trả lời các câu như "số này ở đâu ra?", "sao lại làm bước này?". Bản này viết lại toàn bộ, mỗi phần theo bốn bước:

| Bước | Trả lời câu hỏi |
|---|---|
| **Vì sao** | Tại sao phải làm bước này? Không làm thì sao? |
| **Là gì** | Bước này cụ thể là gì, nói bằng lời thường |
| **Làm thế nào** | Làm từng bước ra sao: dữ liệu nào, script nào, ai làm |
| **Số liệu từ đâu, đọc thế nào** | Con số lấy từ file nào, tính bằng phép tính nào, và nên hiểu nó ra sao |

**Thứ tự** đi theo slide, cũng là thứ tự phiếu chấm: 1 Lý do → 2 Phát biểu bài toán → 3 Phương pháp → 4 Thực nghiệm → 5 Nhận xét, kết luận. Đầu mỗi mục có ghi số trang slide tương ứng.

**Thuật ngữ.** Slide dùng từ tiếng Anh (class, box, query, pseudo-exemplar). Tài liệu này dùng cùng các từ đó, kèm nghĩa tiếng Việt ở lần đầu. Bảng thuật ngữ đầy đủ ở Phụ lục A.

**Quy ước tên đường dẫn.** File nằm trong repo `github.com/minhtridaoo/zero-shot-counting`. Ví dụ `results/countgdpp/...` là đường dẫn tính từ thư mục gốc repo.

---

# Phần 0. Cả đồ án trong một trang

Đọc phần này trước để có bức tranh chung, rồi mới đi vào chi tiết.

| # | Vì sao làm | Làm gì | Ra gì |
|---|---|---|---|
| 1 | Muốn chắc là mình chạy CountGD++ đúng, trước khi kết luận gì về nó | Chạy lại checkpoint công khai trên benchmark FSCD-147 (1.190 ảnh) | MAE 8.34, bài báo 8.39 → môi trường đúng |
| 2 | Benchmark quen thuộc chỉ có một class mỗi ảnh, nên không biết mô hình có đếm **đúng class** không | Thử trên 5 ảnh nhiều class (pilot), xem từng box bằng mắt | Mô hình đếm lẫn class; chế độ hai lượt còn tệ hơn |
| 3 | Cần biết lỗi đến từ đâu thì mới sửa đúng chỗ | Blind review 117 box (N4), đọc mã nguồn, đo shared box | Ba vấn đề: box không đổi theo query; pseudo-exemplar sai class; lượt 2 chấm bằng phép max |
| 4 | Không có dữ liệu để huấn luyện lại, nên sửa ở bước suy luận | Hai bước dùng CLIP: **P** kiểm pseudo-exemplar, **F** lọc từng box | Cấu hình ứng viên P(τ 0.20, M 5) + F |
| 5 | Ít dữ liệu, nhiều tham số → dễ tự lừa mình | "Chọn trước, xem sau": khóa dữ liệu, viết luật chọn D9 trước, chọn trên dev, khóa cấu hình, test chạy một lần | Test: MAE 7.71 → 5.82 (−24%, CI không chứa 0) |
| 6 | Phải biết cải thiện đến từ đâu và áp dụng được tới đâu | Phân tích post-hoc; khảo sát 300 ảnh FSC-147; thử thêm trên dev | F mới là phần có ích, P hầu như không đổi gì; chỉ đúng cho ảnh nhiều class, ít đến vừa vật |

**Câu chốt để nhớ:** *CountGD++ thường khoanh cùng những vật dù đổi tên class. Nhóm thêm CLIP làm "người kiểm thứ hai" cho từng box, giảm 24% sai số trên tập test khóa trước. Bài X/Y mới giảm được một phần, chưa giải quyết xong.*

---

# Mục 1. Lý do và cơ sở thực hiện đề tài (slide 3–6)

## 1.1 Vì sao bài toán "đếm theo tên class" đáng làm

**Vì sao.** Đếm vật có rất nhiều ứng dụng: đếm người, xe, hàng trên kệ, tế bào, trái cây. Cách cũ là huấn luyện riêng một mô hình cho từng loại vật. Có 100 loại vật thì phải có 100 bộ dữ liệu và 100 lần huấn luyện. Rất tốn.

**Là gì.** Hướng **class-agnostic counting** (đếm không phân biệt class) cho phép người dùng chỉ định cần đếm gì **ngay lúc dùng**. Có hai cách chỉ định:

- vẽ vài **exemplar box** (khung mẫu) quanh vài vật cần đếm;
- hoặc chỉ gõ **tên class** bằng chữ (text prompt), ví dụ "bowls".

Đồ án chọn trường hợp **chỉ có tên class, không có khung mẫu**. Lý do: ngoài đời người dùng thường chỉ biết tên vật, không muốn ngồi vẽ khung.

**Vì sao chọn CountGD++.** CountGD++ (Amini-Naieni & Zisserman, CVPR 2026) là mô hình đếm theo text prompt mạnh hiện nay. Nó xây trên GroundingDINO, một mô hình phát hiện vật theo câu chữ. Checkpoint của nó công khai, nên nhóm chạy và kiểm được.

## 1.2 Vì sao chạy lại benchmark FSCD-147 trước tiên

**Vì sao.** Nếu môi trường cài sai (thư viện lệch, checkpoint sai, CUDA op lỗi) thì mọi kết luận sau đều vô nghĩa. Ta có thể tưởng "mô hình yếu" trong khi thật ra là "mình chạy sai". Muốn biết mình chạy đúng, cách đơn giản nhất là chạy lại đúng thí nghiệm của bài báo, rồi so với số họ công bố.

**Là gì.** FSCD-147 test là 1.190 ảnh. FSCD-147 chính là FSC-147 có thêm nhãn box. Bài báo CountGD++ báo kết quả trên tập này ở Table 1, dòng `Ours(t+p+s)`.

**Làm thế nào.**

1. Trí chạy notebook trên Kaggle (GPU T4) ngày 15/10, run `full_20261015T080230Z`.
2. Dùng đúng cấu hình bài báo: text + synthetic exemplar + pseudo-exemplar + adaptive cropping, `box_threshold = 0.23`, seed 42.
3. Ngày 20/10, assistant kiểm lại các file đầu ra (không chạy lại mô hình):
   - đủ 1.190 ảnh, không thiếu, không trùng;
   - tự tính lại MAE, RMSE từ số đếm từng ảnh trong `console.log`, khớp `metrics.json`;
   - GT trong log khớp nhãn điểm gốc.

**Số liệu từ đâu.** `reports/BENCHMARK_FSCD147.md`. File gốc: `workspace Trí and Triệu/Trí/countgdpp_paper_results/full_20261015T080230Z/metrics.json`.

| | MAE | RMSE |
|---|---:|---:|
| Bài báo (`Ours(t+p+s)`) | 8.39 | 27.03 |
| Nhóm chạy lại | **8.34** (8.336975) | **24.64** |

**Đọc số thế nào.**

- MAE 8.34 nghĩa là trung bình mỗi ảnh mô hình đếm lệch khoảng 8 vật.
- Số nhóm thấp hơn bài báo một chút. Điều này **không** có nghĩa nhóm làm tốt hơn: cùng checkpoint, chênh lệch nhỏ là do khác máy, khác phiên bản thư viện, khác thứ tự ngẫu nhiên.
- Kết luận đúng: **môi trường chạy đúng**. Đây không phải cải tiến của nhóm.

**Nếu bị hỏi** "sao không báo số FSCD-147 làm kết quả chính?" → Vì FSCD-147 mỗi ảnh chỉ có một class, nên không đo được câu hỏi của đồ án (đếm đúng class khi ảnh có nhiều class). Đó là lý do của mục 1.3.

## 1.3 Khoảng trống (gap): benchmark quen thuộc không kiểm việc đếm đúng class (slide 5)

**Vì sao đây là khoảng trống.** Trong FSC-147, gần như ảnh nào cũng chỉ có **một class nổi bật** (một đàn cừu, một rổ táo…), và class được hỏi luôn có trong ảnh. Một mô hình chỉ cần "đếm thứ nổi bật nhất trong ảnh" là đã đạt điểm cao, dù nó **không thật sự đọc câu chữ**. Vậy điểm cao trên FSC-147 chưa chứng minh mô hình hiểu prompt.

**Ai đã chỉ ra điều này.**

- **PrACo** (Ciampi và cs., WACV 2025): hỏi các mô hình về class **không có** trong ảnh, mô hình mạnh vẫn đếm ra số.
- **MUCCA** (Pacini và cs., 2026): bộ ảnh thật có **nhiều class trong cùng ảnh**, mỗi vật có một điểm nhãn kèm tên class. Nhờ vậy đo được "hỏi X có đếm nhầm sang Y không".

**Bài toán X/Y** (theo câu hỏi của thầy; trên slide, khung này nằm ở đầu slide 8 "Định nghĩa"). Cùng một ảnh có X và Y:

- hỏi X thì đếm X;
- đổi sang hỏi Y thì đếm Y, **không được đếm lại vật của X**;
- hỏi Z không có trong ảnh thì phải trả **0**.

## 1.4 Related work và vị trí của đồ án (slide 6; so sánh chi tiết ở slide 21)

**Vì sao cần mục này.** Để thầy thấy nhóm biết các hướng đã có, và đồ án đứng ở đâu so với chúng.

| Công trình | Làm gì | Có huấn luyện thêm? | Liên hệ với đồ án |
|---|---|---|---|
| CountGD / CountGD++ | Đếm theo text prompt trên nền GroundingDINO; CountGD++ thêm pseudo-exemplar hai lượt | có | mô hình gốc nhóm dùng |
| PseCo | SAM đề xuất vùng, classifier dựa trên CLIP phân loại | có | |
| VA-Count | Tìm exemplar tốt, học tương phản để loại exemplar xấu | có | gần ý tưởng bước P |
| DAVE | Phát hiện rồi kiểm lại; bản text dùng CLIP loại cả **cụm** box | có | gần ý tưởng bước F |
| PrACo, MUCCA | Chỉ **đánh giá** mức bám prompt | không | cách đánh giá |
| **Đồ án** | Chẩn đoán lỗi trên ảnh nhiều class; CLIP kiểm **từng box**; giao thức khóa trước | **không** | |

**Vị trí:** đồ án không huấn luyện mô hình mới (khác PseCo, VA-Count, DAVE), cũng không chỉ đánh giá (khác PrACo, MUCCA). Nhóm **chẩn đoán rồi sửa ở bước suy luận** của một mô hình có sẵn.

Nguồn: Related Work của Triệu `reports/RELATED_WORK_TRIEU_20261122.md`, đã đối chiếu lại tóm tắt arXiv ngày 25/11.

---

# Mục 2. Phát biểu bài toán (slide 7–10)

## 2.1 Input, output và ba yêu cầu (slide 8)

**Vì sao phải định nghĩa chặt.** "Đếm đúng" nghe đơn giản, nhưng một mô hình có thể sai theo nhiều kiểu khác nhau. Nếu chỉ đo một kiểu thì có thể bỏ sót kiểu khác. Ba yêu cầu dưới đây chặn ba kiểu "gian lận" khác nhau.

**Là gì.**

- **Input:** ảnh $I$ và tên class $t$ (chỉ chữ, không có khung mẫu).
- **Output:** số đếm $\hat n(I,t)$ và tập box $B(I,t)$, tức các khung mà mô hình cho là vật cần đếm. Số đếm = số box được giữ.

| Yêu cầu | Nói bằng lời | Chặn kiểu sai nào |
|---|---|---|
| **Y1** (present, có mặt) | Hỏi class có trong ảnh thì đếm gần đúng số thật | Đếm thừa hoặc thiếu thông thường |
| **Y2** (absent, vắng mặt) | Hỏi class không có trong ảnh thì trả 0 | Mô hình "lúc nào cũng đếm ra số", không đọc prompt |
| **Y3** (độc lập X/Y) | Đổi từ X sang Y thì tập box phải đổi; mỗi box chỉ thuộc đúng class được hỏi | Mô hình đếm đúng **số lượng** nhưng khoanh **nhầm vật** (ví dụ ảnh có 5 bát, 5 đĩa, hỏi bát mà khoanh 5 cái đĩa, số đếm vẫn đúng) |

Ví dụ cho Y3: chỉ nhìn số đếm thì kiểu sai thứ ba không lộ ra. Vì vậy cần thêm độ đo shared box (mục 4.3).

## 2.2 Vì sao mỗi ảnh có đúng 3 query, và vì sao Z phải "khó"

**Là gì.** Mỗi ảnh đánh giá có 3 query (câu hỏi):

- 2 **present query** X và Y: hai class có trong ảnh;
- 1 **absent query** Z: một class không có trong ảnh.

**Vì sao 2 present.** Phải có hai class cùng có mặt mới kiểm được Y3: hỏi X rồi hỏi Y trên cùng ảnh, xem box có đổi không.

**Vì sao Z phải khó.** Z được chọn **cùng nhóm nghĩa với Y** khi có thể. Ví dụ ảnh có đĩa và bát thì hỏi "spoons" (cũng là đồ ăn), không hỏi "airplanes". Lý do:

- Ở tập p4_unseen_v1, 7/10 absent query loại dễ đã trả 0 ngay ở lượt 1. Tức là câu hỏi dễ gần như không cho thông tin gì.
- Câu hỏi khó mới lộ ra việc mô hình có thật sự phân biệt được class gần nhau không.

**Vì sao người phải kiểm Z.** Nhãn MUCCA có thể thiếu: một vật có trong ảnh nhưng không được gán nhãn. Nếu Z thật ra có trong ảnh mà ta coi là vắng mặt, thì mô hình đếm đúng lại bị tính là sai. Vì vậy người kiểm (Trí với dev, Triệu với test) mở ảnh gốc, xác nhận Z thật sự không có. Nếu nhìn thấy Z thì đổi sang ứng viên kế tiếp.

## 2.3 Ba câu hỏi nghiên cứu (slide 9; trên slide nằm trước hình minh họa)

**Vì sao chia thành ba câu.** Ba câu đi theo đúng thứ tự logic: phải biết sai ở đâu (RQ1) thì mới sửa (RQ2), và sửa xong phải kiểm trên dữ liệu mới (RQ3).

| RQ | Câu hỏi | Trả lời bằng gì |
|---|---|---|
| RQ1 · Chẩn đoán | CountGD++ sai ở đâu trên ảnh nhiều class? Lỗi đến từ bước nào? | Pilot, N4, shared box, biến thể T |
| RQ2 · Cải tiến | Giảm được lỗi mà **không huấn luyện lại** không? | Hai bước P và F |
| RQ3 · Kiểm chứng | Mức cải thiện có giữ được trên ảnh **chưa từng dùng** khi cấu hình đã khóa trước không? | Test 40 ảnh chạy một lần |

**Bốn đóng góp:**

1. Chẩn đoán bằng số đo: shared box X/Y, tỉ lệ pseudo-exemplar sai class, phần lỗi do phép max (biến thể T).
2. Hai bước dùng CLIP, không huấn luyện (P và F), mỗi bước có đối chứng riêng để biết bước nào có ích.
3. Giao thức "chọn trước, xem sau".
4. Báo cáo trung thực cả kết quả âm và phạm vi áp dụng.

## 2.4 Hình minh họa: mcac_12 (slide 10)

**Vì sao chọn ví dụ này.** Thầy cần **thấy tận mắt** lỗi X/Y trước khi nghe giải thích. Một hình có ba query cạnh nhau nói nhanh hơn mọi bảng số.

**Là gì.** Ảnh mcac_12 trong tập test, có đĩa, bát, cốc, ly. Ba query:

| Query | GT | B2 đếm |
|---|---:|---:|
| X = "plates" (đĩa) | 16 | 36 |
| Y = "bowls" (bát) | 3 | 36 |
| Z = "spoons" (thìa, không có) | 0 | 34 |

**Số liệu từ đâu.**

- GT: `experiments/countgdpp/dev_test_v2/test/manifest.csv`, query t01_1, t01_2, t01_3.
- Số đếm B2: `per_query_counts` trong `results/countgdpp/p1_test_kaggle_t4_20261111_1430_eval/result.json`, tức lần chạy test duy nhất.
- "36/36 box trùng": lấy 36 box của query "plates" và 36 box của query "bowls". Với mỗi box của "plates", tìm xem có box nào của "bowls" trùng với nó không (IoU ≥ 0.5, giải thích IoU ở mục 4.3). Cả 36 đều có. Hình vẽ bằng `final/shared/figures/make_slide_figures.py` từ dự đoán đã lưu.

| "plates": đếm 36 (GT 16) | "bowls": đếm 36 (GT 3) | "spoons": đếm 34 (GT 0) |
|---|---|---|
| ![](../final/shared/figures/xy_mcac12_B2_t01_1.png){width=100%} | ![](../final/shared/figures/xy_mcac12_B2_t01_2.png){width=100%} | ![](../final/shared/figures/xy_mcac12_B2_t01_3.png){width=100%} |

**Đọc thế nào.** Đổi tên class mà mô hình gần như không đổi box. Mô hình đang "đếm thứ nổi bật trong ảnh" chứ không đọc prompt. Đây chính là lỗi X/Y.

---

# Mục 3. Phương pháp giải quyết (slide 11–21)

## 3.1 CountGD++ một lượt: B0 (slide 12; B0 và B2 chung một slide)

**Vì sao cần hiểu kỹ.** Muốn sửa thì phải biết chính xác mô hình đếm thế nào, và lỗi chen vào ở bước nào. Phần này mô tả đúng theo mã nguồn nhóm dùng, `CountGDPlusPlus/process_folder.py`.

**Các bước của B0:**

1. **Mã hóa.** Ảnh và câu chữ, ví dụ `"bowls ."`, được đưa vào mô hình. Dấu chấm là quy ước của GroundingDINO để kết thúc một cụm từ. Vì vậy trong demo không cho gõ dấu chấm trong tên vật.
2. **Đề xuất box.** Mô hình sinh ra đúng **900 box đề xuất** (con số cố định trong cấu hình, `num_queries`).
3. **Chấm điểm.** Mỗi box có một điểm cho từng token (từng mảnh chữ) của câu. Điểm của box là **giá trị lớn nhất** trên các token đứng trước dấu chấm:
   $$s(b) = \max_{k \in \text{token trước dấu chấm}} s_k(b)$$
4. **Giữ box.** Box có $s(b) > 0.23$ được giữ. 0.23 là ngưỡng mặc định của CountGD++, nhóm giữ nguyên.
5. **Đếm.** Số đếm = số box được giữ.

**Hệ quả của 900 box:** mô hình không bao giờ đếm được quá 900. Trong demo, ảnh hàng trăm cái đĩa cho đúng 900 ở B0 và B2. Đó là trần của mô hình, không phải số vật.

## 3.2 CountGD++ hai lượt: B2 (slide 12)

**Vì sao CountGD++ có lượt 2.** Chữ "bowls" chỉ mô tả chung chung. Nếu mô hình được **xem vài cái bát thật trong chính ảnh này**, nó sẽ biết bát ở ảnh này trông ra sao, và tìm các vật giống thế. Tác giả CountGD++ gọi các box mẫu tự chọn này là **pseudo-exemplar** (khung mẫu giả: mẫu do chính mô hình chọn, không do người vẽ). Trên ảnh một class, cách này hợp lý: box chắc nhất gần như chắc chắn đúng class.

**Các bước của B2:**

1. Chạy lượt 1 y như B0.
2. Lấy tối đa **3 box điểm cao nhất** (có điểm > 0.23) làm pseudo-exemplar.
3. Chạy **lượt 2** với câu chữ cộng 3 pseudo-exemplar. Mỗi exemplar được thêm vào như một token riêng.
4. Giữ box có điểm > 0.23, đếm.
5. Nếu lượt 1 không có box nào qua 0.23 thì không có exemplar, B2 trả luôn kết quả của B0.

> **Hình dung:** lượt 1 giống người đếm đọc tên vật rồi khoanh những thứ trông giống. Lượt 2 giống việc người đó chỉ vào 3 vật mình chắc nhất và nói "đếm hết những thứ trông như mấy cái này". **Nếu 3 vật đó sai class, lượt 2 sẽ đếm sai một cách rất tự tin.**

**Vì sao điều này nguy hiểm ở ảnh nhiều class.** Ở ảnh có cả đĩa và bát, box chắc nhất khi hỏi "bowls" có thể lại là một cái đĩa. Khi đó lượt 2 đi tìm thêm "những thứ giống cái đĩa này", và đếm thừa đĩa.

## 3.3 Chẩn đoán: tìm ra ba vấn đề như thế nào (slide 13–16)

**Vì sao phải chẩn đoán trước khi sửa.** Nếu sửa mò, ta có thể sửa đúng một chỗ không phải nguyên nhân chính. Nhóm dùng ba nguồn bằng chứng, mỗi nguồn trả lời một câu hỏi.

### Nguồn 1: Pilot (14–20/10) — "có lỗi thật không?"

**Vì sao làm pilot.** Trước khi đầu tư công sức, cần xem lỗi có thật không, bằng một bộ thử nhỏ mà người xem từng box bằng mắt được.

**Là gì.** 5 ảnh MUCCA, 15 query, toàn present query (chưa có absent). Chạy B0 và B2. Trí và Triệu xem bằng mắt cả 15 query.

**Số liệu** (nguồn `reports/PILOT_SUMMARY.md`, file `results/countgdpp/pilot_eval_20261020/metrics.json`):

| | B0 | B2 |
|---|---:|---:|
| MAE | 19.4 | 22.0 |
| Đếm đúng tuyệt đối | 1/15 | 1/15 |

- Pseudo-exemplar đúng class: **23/42** (14 query có 3 mẫu, query chairs không có mẫu; phân loại bằng mắt).
- Query "blackberries" (GT 21): B2 đếm **79**.

**Đọc thế nào, và vì sao chỉ coi là giả thuyết.** Triệu tự kiểm ngày 27/10 và thấy: bỏ riêng query blackberries thì B0 = 19.5, B2 = 18.14, **chiều so sánh đảo ngược**. Tức là "B2 kém B0" ở pilot phụ thuộc vào đúng một câu. 15 câu là quá ít để kết luận, nên pilot chỉ dùng làm **giả thuyết**. Nhóm vẫn giữ query blackberries trong số liệu, vì đó là lỗi thật của mô hình, không bỏ để số đẹp hơn.

### Nguồn 2: Blind review N4 (27–29/10) — "lỗi bắt đầu từ đâu?"

**Vì sao làm.** Số đếm chỉ cho biết sai bao nhiêu, không cho biết sai **vì sao**. Muốn biết, phải nhìn từng box và hỏi "box này thật ra là vật gì?".

**Vì sao "blind" (mù).** Người gán nhãn không được biết box nào do cách nào giữ lại. Nếu biết, người đó dễ vô tình chấm nghiêng về cách mình mong thắng.

**Là gì.**

- Lấy 7 query lỗi trong tập p4_unseen_v1: 4 query "people" bị đếm sai và 3 absent query bị báo > 0.
- Triệu gán nhãn mù 117 box, mỗi box ghi vật thật là gì.
- Trí gán riêng query u01_1 để đối chiếu: hai người đồng ý **9/9** box.
- **Quan trọng:** đây là các query được **chọn vì bị lỗi**, để phân tích lỗi. Không phải mẫu đại diện cho cả tập, nên không được nói "CountGD++ chỉ chọn đúng 1/21 exemplar" như một tỉ lệ chung.

**Số liệu** (nguồn `reports/N4_KET_QUA_TANG_A_20261029.md`):

| Phát hiện | Số |
|---|---|
| Pseudo-exemplar đúng class | **1/21**. Trong đó 9 mẫu thuộc absent query (không thể đúng class), nên chỉ tính present query thì **1/12** |
| 20 mẫu còn lại | 10 box chứa nhiều vật cùng lúc, 10 box sai class |
| Box mà bộ lọc v1 giữ lại | **0 box đúng class** (lọc điểm 0/78, Fusion 0/14). Ví dụ hỏi "people" thì 9/9 box là chó |
| Ảnh mcac_88 | Hỏi "people" và hỏi "cars": **21/21 box trùng nhau** (IoU ≥ 0.8) |
| Vật đúng có trong ứng viên không | Có: 13/18 ứng viên là người thật, nhưng bị lọc mất |

**Đọc thế nào.** Lỗi **bắt đầu từ pseudo-exemplar**: chọn sai mẫu thì lượt 2 đi tìm vật giống mẫu sai. Và vật đúng vẫn có trong danh sách ứng viên, chỉ là không được chọn. Hai điều này dẫn tới ý tưởng bước P (mục 3.5).

### Nguồn 3: Đọc mã nguồn — "vì sao box sai lại được giữ?"

**Là gì.** Khi Triệu rà soát N4, nhóm đọc lại cách lượt 2 chấm điểm. Ở lượt 2, phép max trong công thức điểm (mục 3.1) chạy trên **cả token chữ lẫn token exemplar**:

$$s_{\text{lượt 2}}(b) = \max\big(\underbrace{s_{\text{text}}(b)}_{\text{giống "people"?}},\ \underbrace{s_{\text{exemplar}}(b)}_{\text{giống mẫu giả?}}\big)$$

**Ví dụ thật đã lưu** (query "people"): một box ô tô có text score chỉ **0.077** (không giống "people" chút nào) nhưng exemplar score **0.970** (rất giống mẫu giả, vì mẫu giả cũng là ô tô). Max = 0.970 > 0.23 → box ô tô **được giữ** khi hỏi người.

**Đọc thế nào.** Chỉ cần giống mẫu giả là được giữ, bất kể có giống câu chữ hay không. Đây là một cơ chế cụ thể giải thích vì sao lượt 2 làm lỗi nặng thêm. Nhưng nó giải thích được **bao nhiêu phần** thì phải đo, xem mục 3.4.

Ảnh mcac_88 (tập p4_unseen_v1, chế độ B2): hỏi "people", "cars" hay "bicycles" thì mô hình đều khoanh gần như cùng những chiếc ô tô.

| "people": 21 (GT 6) | "cars": 22 (GT 22) | "bicycles": 24 (GT 0) |
|---|---|---|
| ![](../final/shared/figures/xy_mcac88_B2_u07_1.png){width=100%} | ![](../final/shared/figures/xy_mcac88_B2_u07_2.png){width=100%} | ![](../final/shared/figures/xy_mcac88_B2_u07_3.png){width=100%} |

### Tổng hợp: ba vấn đề (slide 13)

| Vấn đề | Bằng chứng | Nguyên nhân (giả thuyết) | Hướng xử lý |
|---|---|---|---|
| **VĐ1.** Đổi query, box gần như không đổi | Test: 64% box là shared box giữa X và Y; mcac_88: 21/21 box "people" trùng box "cars" | Mô hình bám vào vật nổi bật hơn là bám prompt | **F**: CLIP kiểm từng box theo đúng prompt |
| **VĐ2.** Pseudo-exemplar hay chọn nhầm class | N4: 1/12 đúng class ở present query | Lấy 3 box điểm cao nhất, không kiểm class | **P**: CLIP kiểm pseudo-exemplar trước lượt 2 |
| **VĐ3.** Lượt 2 làm lỗi nặng thêm | B2 kém B0 ở pilot, p4_unseen_v1 và test | Lượt 2 chấm bằng max(text, exemplar) | **T**: chỉ chấm bằng text score, để kiểm giả thuyết |

Số 64% ở VĐ1 được giải thích kỹ ở mục 4.8.

## 3.4 Phép thử T: phép max giải thích được bao nhiêu? (slide 16)

**Vì sao làm.** Nhóm có giả thuyết **H1: lượt 2 gây hại là do phép max**. Một giả thuyết chỉ đáng tin khi đã thử bác bỏ nó. Cách thử: bỏ phép max đi, xem tác hại còn lại bao nhiêu.

**Là gì.** Biến thể **T** giữ nguyên lượt 2 (cùng pseudo-exemplar như B2) nhưng chấm box **chỉ bằng text score**, bỏ phần exemplar khỏi phép max.

**Làm thế nào.** T không cần chạy lại GPU: lúc chạy B2, file thô `stage2_raw.npz` đã lưu điểm của từng token. Chỉ cần tính lại điểm box từ các token chữ. Script: `evaluation/p4_unseen_T_diagnostic.py` (tập p4) và `evaluation/dev_posthoc_T_C6.py` (dev).

**Logic đọc kết quả:**

- Nếu H1 đúng hoàn toàn, bỏ max thì T phải về gần B0.
- Nếu T vẫn gần B2, phép max không phải nguyên nhân.
- Ở giữa thì max giải thích một phần.

**Công thức "phần tác hại T gỡ được":**
$$\frac{\text{MAE}_{B2} - \text{MAE}_T}{\text{MAE}_{B2} - \text{MAE}_{B0}}$$
Mẫu số là toàn bộ tác hại của lượt 2, tử số là phần T lấy lại được.

| Tập | B0 | T | B2 | Phần gỡ được | T so với B0 |
|---|---:|---:|---:|---|---|
| dev v2 (20 ảnh) | 6.28 | 8.55 | 9.15 | (9.15 − 8.55) / (9.15 − 6.28) = 0.60 / 2.87 ≈ **21%**, CI [5%, 60%] | +2.27, CI [+0.52, +4.12] |
| p4_unseen_v1 (10 ảnh) | 6.77 | 8.80 | 13.00 | 4.20 / 6.23 ≈ 67% | +2.03, CI [−0.37, +5.33] |

**Đọc thế nào.**

- Bỏ max **có giúp**: trên dev, B2 − T = +0.60, CI [+0.12, +1.23], không chứa 0.
- Nhưng T **vẫn kém B0** (trên dev CI không chứa 0). Vậy max chỉ giải thích **một phần**.
- Tỉ lệ dao động mạnh (21% và 67%), CI rộng. Nên chỉ nói "một phần", không nói con số chính xác.
- **Giả thuyết H2 (chưa kiểm):** pseudo-exemplar còn làm lệch **chính text score**. Token chữ và token exemplar đi cùng nhau qua các lớp kết hợp đặc trưng, nên ở lượt 2 điểm "giống people" đã bị kéo theo mẫu giả. Hình dung: người đếm vừa được chỉ cho xem vài chiếc ô tô, nên nhìn gì cũng thấy giống. **Phải nói rõ đây là giả thuyết.**

**Vì sao T trên test không có.** T chỉ là phép thử cơ chế, dùng trên dev và tập chẩn đoán. Test chỉ chấm các cách đã khai báo trong file khóa.

## 3.5 Cải tiến P: CLIP kiểm pseudo-exemplar trước lượt 2 (slide 17)

**Vì sao.** VĐ2 cho thấy lượt 2 hỏng vì mẫu giả sai class, trong khi vật đúng vẫn có trong ứng viên. Vậy thay vì sửa ở cuối, ta **sửa đầu vào của lượt 2**: kiểm mẫu trước khi dùng.

**Vì sao dùng CLIP để kiểm.** CLIP (Radford và cs., ICML 2021) được học từ rất nhiều cặp ảnh và chú thích. Nó có hai bộ mã hóa, một cho ảnh, một cho chữ, cùng đưa về một không gian vector. Ô ảnh càng khớp câu thì **cosine** giữa hai vector càng cao. CLIP độc lập với CountGD++, nên nó là một "người kiểm thứ hai" có góc nhìn khác. **CLIP không đếm.** Nó chỉ trả lời: "ô ảnh này có giống class được hỏi không?"

Cấu hình CLIP: `openai/clip-vit-base-patch32`, revision cố định `3d74acf9…` (để ai chạy lại cũng ra đúng điểm đó), câu mẫu `"a photo of {tên class}"`.

**Thuật toán P(τ, M)** (mã `experiments/countgdpp/pseudo_clip_verifier.py`, hàm `top_candidates` và `choose`):

1. Từ lượt 1, lấy **M** box có điểm cao nhất (và > 0.23).
2. Cắt (crop) từng box ra khỏi ảnh, tính cosine CLIP với câu "a photo of {t}".
3. Chỉ giữ box có cosine **≥ τ**. Trong số đó, lấy tối đa 3 box theo điểm CountGD++ giảm dần làm pseudo-exemplar.
4. Không box nào qua → không chạy lượt 2, trả kết quả B0.

**Tham số và cách chọn.** τ thử trong {0.18, 0.20, …, 0.28}, M thử {5, 10}, chọn trên dev theo luật D9 (mục 4.4). Kết quả khóa: **τ = 0.20, M = 5**.

**Kết quả thực tế** (giải thích ở mục 4.7): P chọn lại **y hệt** bộ mẫu của B2 ở 108/120 query test. P đúng hướng nhưng **quá nhẹ tay**.

## 3.6 Cải tiến F: lọc từng box bằng điểm kết hợp (slide 18–19)

**Vì sao.** VĐ1 cho thấy box cuối cùng chứa nhiều vật sai class. CountGD++ tự chấm thì hay chấm nhầm (nó chính là nguồn lỗi). Cần thêm một ý kiến thứ hai cho **từng box**: CLIP.

**Vì sao không chỉ dùng CLIP, cũng không chỉ dùng điểm CountGD++.** Mỗi nguồn sai theo kiểu riêng:

- trên pilot (kiểm chéo theo ảnh), lọc chỉ bằng CLIP có MAE 6.8, lọc chỉ bằng điểm CountGD++ 4.6, Fusion nằm giữa (5.8);
- nhưng trên 10 ảnh mới p4_unseen_v1, Fusion lại tốt hơn lọc điểm (−1.73, CI [−3.2, −0.3]), và giữ ít box sai class hơn hẳn (31 so với 92).

Vì kết quả hai tập ngược nhau, nhóm không chọn một nguồn riêng lẻ mà giữ cả hai trong một điểm kết hợp, rồi để dev quyết định (D8 có cả S, lọc chỉ bằng điểm, lẫn F).

**Là gì.** Với mỗi box $b$: $a_b$ là điểm CountGD++, $c_b$ là cosine CLIP.

1. **Chuẩn hóa min–max** từng điểm về khoảng [0, 1]:
   $$\tilde a_b = \mathrm{clip}\Big(\frac{a_b - a_{\min}}{a_{\max} - a_{\min}}, 0, 1\Big), \qquad \tilde c_b \text{ tương tự}$$
2. **Trộn đều:** $F_b = 0.5\,\tilde a_b + 0.5\,\tilde c_b$.
3. **Giữ box** nếu $F_b \ge \theta$.

**Vì sao phải chuẩn hóa.** Hai điểm khác thang đo: điểm CountGD++ của box được giữ nằm trong khoảng 0.23–0.98, còn cosine CLIP chỉ khoảng 0.12–0.34. Cộng thẳng thì CLIP gần như không có tiếng nói. Chuẩn hóa đưa cả hai về cùng thang [0, 1].

**Vì sao trọng số 0.5/0.5.** Đặt cố định từ bản v1 (21/10), không chọn trên dữ liệu. Thêm một tham số trọng số sẽ thêm một chỗ để "khớp" với ngẫu nhiên của dev.

**Bounds và θ được "học trên dev" như thế nào** (mã `experiments/countgdpp/select_offline_v2.py`, hàm `evaluate` và `fit_threshold`):

- $a_{\min}, a_{\max}$ = điểm CountGD++ nhỏ nhất và lớn nhất trên **mọi box** của nguồn đó trên 60 query dev. $c_{\min}, c_{\max}$ tương tự với cosine.
- θ: xếp mọi giá trị F trên dev, thử các ngưỡng ở giữa hai giá trị liền nhau, cộng thêm một ngưỡng ngay dưới giá trị nhỏ nhất và một ngưỡng ngay trên giá trị lớn nhất. Chọn ngưỡng làm **tổng sai số tuyệt đối trên dev nhỏ nhất** (hòa thì xét tổng bình phương, rồi lấy ngưỡng nhỏ hơn).
- Mỗi nguồn box (B0, B2, P) có bộ bounds và θ riêng, vì điểm của mỗi nguồn phân bố khác nhau (quyết định D2).

**Giá trị đã khóa** (`results/countgdpp/freeze_v2_20261111.json`):

| | $a$ (CountGD++) | $c$ (CLIP) | θ |
|---|---|---|---:|
| P+F (cấu hình chính) | [0.2306, 0.9821] | [0.1228, 0.3354] | **0.604** |
| C6 = B0+F | [0.2307, 0.9643] | [0.1473, 0.3268] | **0.427** |

**Ví dụ tính tay** (test t05_1, hỏi "blueberries", ảnh có 5 loại quả, GT 7). Box 1: $a = 0.911$, $c = 0.251$.

- $\tilde a = (0.911 - 0.2306) / (0.9821 - 0.2306) = 0.6804 / 0.7515 ≈ 0.905$
- $\tilde c = (0.251 - 0.1228) / (0.3354 - 0.1228) = 0.1282 / 0.2126 ≈ 0.603$
- $F = 0.5 × 0.905 + 0.5 × 0.603 ≈ 0.754 ≥ 0.604$ → **giữ**

| Box | $a$ | $c$ | F | Quyết định | Vật thật | Đúng / sai |
|---|---:|---:|---:|---|---|---|
| 1 | 0.911 | 0.251 | 0.753 | giữ | việt quất | ✓ |
| 2 | 0.761 | 0.215 | 0.571 | bỏ | việt quất | ✗ bỏ nhầm |
| 3 | 0.888 | 0.274 | 0.793 | giữ | quả khác | ✗ giữ nhầm |
| 4 | 0.727 | 0.218 | 0.554 | bỏ | không có vật | ✓ |

(F ghi 0.753 thay vì 0.754 ở hàng 1 là do tính với số chưa làm tròn.)

**Đọc thế nào.** F dọn được box rác (box 4), nhưng có thể bỏ nhầm vật đúng (box 2), và vẫn giữ vật sai class khi CLIP cũng nhầm (box 3). Ở query này, cấu hình chính giữ 8/65 box của lượt 2, GT 7. Một ví dụ cho thấy cả mặt mạnh lẫn mặt yếu, nên dùng nó trên slide: slide 18 là bảng 4 box, slide 19 là cả ảnh mcac_25 (B0 36 · B2 65 · P+F 8 · C6 9).

## 3.7 Bản v1: vì sao không dừng ở đó (slide dự phòng 41)

**Vì sao kể lại v1.** Nó giải thích vì sao bản cuối có hình dạng như hiện nay.

**Là gì.** Ngày 20–21/10, nhóm thử lọc box của B2 bằng điểm CountGD++ (ngưỡng 0.907) hoặc bằng Fusion 50/50 (tiền thân của F). Ngưỡng chọn trên 5 ảnh pilot rồi khóa. Sau đó kiểm trên **p4_unseen_v1**: 10 ảnh MUCCA mới, 30 query (20 present + 10 absent), tập này khóa trước khi chạy.

**Số liệu** (nguồn `reports/P4_6_UNSEEN_RESULTS_20261027.md`):

| Cách | MAE 30 query | MAE present | Đếm TB ở absent (đúng = 0) | Box sai class |
|---|---:|---:|---:|---:|
| B0 | 6.77 | **5.70** | 8.9 | 106 |
| B2 | 13.00 | 12.95 | 13.1 | 238 |
| B2 + lọc điểm | 7.27 | 8.75 | 4.3 | 92 |
| B2 + Fusion | **5.53** | 7.80 | **1.0** | **31** |

**Đọc thế nào và rút ra gì.**

- Fusion có MAE chung tốt nhất, nhưng gần như **chỉ nhờ phần absent** (đếm TB 13.1 → 1.0).
- Ở present query, Fusion (7.80) còn **kém B0** (5.70): bộ lọc chỉ phủ 50% điểm vật đúng, tức bỏ khoảng một nửa vật đúng.
- Bài học 1 → **luật D9** sau này cấm "thắng MAE chung bằng cách hy sinh present query".
- Bài học 2 → lọc ở cuối không đủ, nên v2 thêm bước P để **sửa nguồn lỗi** (mẫu giả).
- Bài học 3 → nảy ra ý "áp bộ lọc lên B0 thay vì B2", tức **C6**. Nhóm ghi lại như giả thuyết và đưa C6 vào làm đối chứng bắt buộc, không chỉnh trên tập này rồi báo như kết quả độc lập.

## 3.8 Tổng thể các biến thể và vai trò từng cái (slide 20)

![Sơ đồ pipeline: chỗ sinh lỗi và chỗ nhóm sửa](figures/fig_pipeline.png){width=100%}

**Vì sao cần nhiều biến thể.** Cấu hình chính P+F gồm hai bước. Nếu nó tốt hơn B0, ta chưa biết **bước nào** gây ra cải thiện. Mỗi đối chứng trả lời một câu hỏi riêng.

| Ký hiệu | Mô tả | Trả lời câu hỏi nào |
|---|---|---|
| **B0** | CountGD++ một lượt, ngưỡng 0.23 | Mốc so sánh chính |
| **B2** | CountGD++ hai lượt, 3 mẫu tự chọn | Cơ chế gốc có hại không? |
| **P+F** | P(τ 0.20, M 5) rồi lọc F | **Cấu hình chính**, khóa trước test |
| **B2+F** | Lượt 2 gốc rồi lọc F | Bỏ P đi thì sao? → tách đóng góp của P |
| **C6 = B0+F** | Lọc F ngay sau lượt 1, bỏ hẳn lượt 2 | Có cần lượt 2 không? → đối chứng bắt buộc |
| T, S | Chỉ chấm bằng text score / lọc bằng ngưỡng điểm cao hơn 0.23 | Phép thử cơ chế, lọc đơn giản (chỉ trên dev) |

**Vì sao C6 là "bắt buộc".** N4 cho thấy ở mcac_88, đổi prompt và đổi mẫu mà box cuối gần như không đổi. Có thể lượt 2 hỏng nặng tới mức sửa mẫu cũng không cứu được. Nếu vậy thì cách đúng là bỏ lượt 2. Không có C6 thì nhóm không kiểm được khả năng này.

## 3.9 Điểm khác biệt so với các phương pháp khác (slide 21)

**Vì sao cần slide này.** Phiếu chấm mục 3 yêu cầu "nổi bật điểm khác biệt". Nhưng nhóm **chưa chạy** PseCo, VA-Count, DAVE trên cùng dữ liệu, nên chỉ so được **cách làm**, không so được số.

| Cách | Lấy exemplar / vật ứng viên | Loại vật sai bằng gì | Huấn luyện thêm? |
|---|---|---|---|
| CountGD++ gốc | Tự lấy top-3 box làm pseudo-exemplar | Không kiểm class của exemplar; giữ box theo ngưỡng điểm | — |
| PseCo | SAM đề xuất mask cho mọi vật | Classifier dựa trên CLIP | có (distill) |
| VA-Count | Mô-đun vision-language tìm exemplar tiềm năng | Học tương phản tách exemplar tốt / kém | có |
| DAVE | Phát hiện với độ phủ cao | Phân cụm đặc trưng; bản text dùng CLIP loại theo **cụm** box | có |
| **Đồ án** | **P**: CLIP kiểm top-M box trước khi lấy mẫu | **F**: CLIP + điểm CountGD++ quyết định **từng box** | **không** |

**Ba điểm khác:** (1) không huấn luyện, không đổi mô hình, gắn thẳng vào bước suy luận; (2) kiểm từng box thay vì từng cụm; (3) đo thêm shared box X/Y và absent query trên ảnh nhiều class.

**Câu phải nói kèm:** "Nhóm chưa so trực tiếp, nên không khẳng định tốt hơn. Mốc so sánh số là CountGD++ B0, B2."

## 3.10 Vì sao không huấn luyện lại

1. Câu hỏi của đồ án là về **chính mô hình công khai**: nó sai ở đâu, sửa ở bước suy luận được không.
2. MUCCA chỉ có 200 ảnh. Dùng để huấn luyện thì không còn đủ ảnh độc lập để kiểm.
3. Sửa ở bước suy luận dễ tái lập: chạy được trên Kaggle T4 miễn phí, ai cũng kiểm lại được.

---

# Mục 4. Thực nghiệm (slide 22–32)

## 4.1 Dữ liệu chính: MUCCA và bốn tập không trùng ảnh (slide 23)

**Vì sao MUCCA.** MUCCA là bộ ảnh thật có **nhãn điểm cho nhiều class trong cùng ảnh**. Thiếu điều đó thì không đo được bài X/Y: phải biết trong ảnh có bao nhiêu đĩa **và** bao nhiêu bát thì mới chấm được cả hai query.

**Là gì.** MUCCA 1.0 (Zenodo 19231375, giấy phép CC-BY-4.0): 200 ảnh thật, 45 class, mỗi ảnh 2–7 class (trung vị 2), tổng 12.265 điểm nhãn. Mỗi vật được đánh **một điểm ở tâm**, kèm tên class.

**Vì sao chia bốn tập không trùng ảnh.** Mỗi tập có một vai trò. Một ảnh đã dùng để thiết kế hay chọn tham số thì không còn "mới" để kiểm nữa.

| Tập | Ảnh / query | Dùng để | Vì sao tách riêng |
|---|---|---|---|
| Pilot | 5 / 15 | Tìm lỗi, làm bản v1 | Đã xem kỹ bằng mắt, đã dùng để chọn ngưỡng v1 |
| p4_unseen_v1 | 10 / 30 | Kiểm v1, blind review N4 | Đã dùng để phân tích lỗi; ý tưởng T, C6 ra đời từ đây |
| **dev v2** | 20 / 60 | Chọn cấu hình | Được phép nhìn và chọn |
| **test v2** | 40 / 120 (chấm 119) | Đo một lần duy nhất | Không ai được nhìn kết quả trước khi khóa cấu hình |

**Rút dev/test bằng script** (`experiments/countgdpp/select_dev_test_v2.py`). Mỗi luật đều có lý do:

| Luật | Vì sao |
|---|---|
| Script **chỉ đọc nhãn**, không đọc kết quả mô hình | Để không ai (kể cả vô tình) chọn ảnh mà mô hình làm tốt hay làm dở |
| Bỏ 15 ảnh đã dùng (pilot + p4_unseen_v1) | Ảnh đã xem thì không còn mới |
| Mỗi ảnh chọn một cặp (X, Y), mỗi class **3–40 vật** (D4) | Dưới 3 thì quá ít để đếm có ý nghĩa; trên 40 thì người kiểm đếm tay không nổi |
| Lấy **hết** ảnh có cặp **khác hẳn** (khác siêu nhóm, ví dụ người–xe) | Đây đúng là dạng X/Y thầy hỏi, nhưng MUCCA chỉ có **19 ảnh** đủ điều kiện, nên lấy hết |
| Phần còn lại lấy cặp **dễ nhầm** (cùng siêu nhóm, ví dụ đĩa–bát), xoay vòng qua các siêu nhóm (D5) | Để tập đa dạng, không bị một kiểu cặp chiếm hết |
| Chia dev/test theo ảnh, theo từng loại cặp, seed 331 (D7) | Hai tập có tỉ lệ loại cặp giống nhau; seed cố định để ai chạy lại cũng ra đúng tập đó |

**Kết quả rút** (`experiments/countgdpp/dev_test_v2/selection_meta.json`): dev 6 ảnh khác hẳn + 14 dễ nhầm; test **13 khác hẳn + 27 dễ nhầm**.

**Người kiểm nhãn trước khi khóa.** Trí kiểm 20 ảnh dev, Triệu kiểm 40 ảnh test: mở ảnh gốc, đếm lại, xác nhận Z thật sự vắng mặt. Hai quyết định chốt trước khi chạy:

- **D11:** GT giữ đúng số điểm MUCCA. Chỗ người đếm ra khác thì ghi `needs_review` kèm số người đếm, rồi làm bảng độ nhạy. *Vì sao:* nếu người kiểm tự sửa GT theo ý mình thì không ai kiểm lại được. Giữ số gốc và báo độ nhạy thì minh bạch hơn.
- **D12:** loại query t37_1 ("pens", ảnh mcac_204) khỏi chấm. *Vì sao:* đó không phải đếm lệch mà là MUCCA **gán nhầm class**: 3 vật thật ra là bút chì gỗ. Hỏi "pens" thì không có đáp án đúng rõ ràng. Vì vậy test còn **119** query.

Sau đó hai file dữ liệu được đặt trạng thái `LOCKED` và ghi mã băm SHA-256. *Vì sao dùng hash:* hash là "dấu vân tay" của file, đổi một byte là hash đổi. Ai cũng kiểm được dữ liệu chưa bị sửa sau khi khóa.

## 4.2 Tổng hợp mọi bộ dữ liệu và lần đánh giá (slide 24)

**Vì sao cần bảng này.** Đồ án có nhiều lần chạy trên nhiều tập, dễ bị lẫn. Bảng giúp thầy thấy mỗi con số thuộc lần nào, điều kiện gì.

| Lần đánh giá | Nguồn ảnh | Ảnh / query | Mục đích | Điều kiện |
|---|---|---|---|---|
| Kiểm môi trường | FSCD-147 test | 1.190 / 1.190 | Tái lập số bài báo | Cấu hình t+p+s của bài báo (có crop, có exemplar GPT-5) |
| Pilot, p4_unseen_v1 | MUCCA | 5/15; 10/30 | Tìm lỗi, kiểm v1, N4 | Chỉ text prompt |
| dev v2 | MUCCA | 20 / 60 | Chọn cấu hình theo D9 | Chỉ text prompt |
| test v2 | MUCCA | 40 / 119 | Kết quả chính, chạy một lần | Chỉ text prompt, cấu hình đã khóa |
| Khảo sát phạm vi | FSC-147 test | 300 / 300 | Ảnh một class: giữ hay bỏ lượt 2? | Rút ngẫu nhiên seed 331; không crop, không exemplar GPT-5 |

**Điểm phải nói rõ:** FSCD-147 và FSC-147 **không phải hai bộ độc lập**. FSCD-147 là FSC-147 có thêm box: cùng ảnh, cùng split test. 300 ảnh khảo sát là tập con của 1.190 ảnh kiểm môi trường. Hai lần chỉ khác điều kiện chạy, nên hai con số (8.34 và 13.88) **không so trực tiếp** với nhau.

## 4.3 Độ đo (metric): mỗi chỉ số đo cái gì, vì sao cần (slide 25)

Mọi số trên test tính trên 119 query: **79 present, 40 absent**.

### MAE — chỉ số chính

**Vì sao chọn.** Dễ hiểu nhất: "trung bình mỗi query mô hình sai bao nhiêu vật".

**Cách tính.** Với mỗi query, sai số $e_q = \hat n_q - n_q$ (absent query có $n_q = 0$).
$$\text{MAE} = \frac{1}{|Q|}\sum_q |e_q|$$

**Ví dụ thật** (B0 trên test): cộng sai số tuyệt đối của 119 query được **917**, chia 119 → **MAE 7.71**. Trong 917 đó:

- 657 đến từ 79 present query (đếm thừa 580 + đếm thiếu 77);
- 260 đến từ 40 absent query. Ở absent query, đếm ra bao nhiêu thì sai bấy nhiêu.

Cấu hình chính P+F: tổng 693 → 693 / 119 = **5.82**.

### RMSE

**Vì sao cần thêm.** MAE coi sai 1 vật ở 10 query bằng sai 10 vật ở 1 query. RMSE bình phương sai số trước khi lấy trung bình, nên phạt nặng các query sai rất nhiều. Hai cách có MAE gần nhau mà RMSE khác xa thì một cách có những lần "sai thảm".
$$\text{RMSE} = \sqrt{\frac{1}{|Q|}\sum_q e_q^2}$$

### MAE present

**Vì sao.** MAE chung có thể tốt lên chỉ nhờ absent query (như Fusion ở v1). MAE present kiểm riêng yêu cầu Y1. Đây cũng là điều kiện trong luật D9.

### FPR_absent

**Vì sao.** Đo yêu cầu Y2: có trả 0 khi class vắng mặt không.

**Cách tính:** số absent query mà mô hình đếm > 0, chia cho số absent query. Ví dụ B0: 10/40 = **0.25**; P+F: 9/40 = 0.225; C6: 4/40 = 0.10.

**Lưu ý:** FPR chỉ đếm **có sai hay không**, không đếm sai bao nhiêu. B0 chỉ báo nhầm ở 10 query, nhưng tổng đếm nhầm là 260 vật, tức trung bình khoảng 26 vật mỗi query báo nhầm. Mức sai này đã nằm trong MAE.

### Tổng đếm thừa / tổng đếm thiếu

**Vì sao.** Biết mô hình sai **theo hướng nào**. Một bộ lọc có thể giảm MAE bằng cách đổi lỗi đếm thừa thành lỗi đếm thiếu. Hai hướng sai này cần cách sửa khác nhau.

**Cách tính:** cộng các $e_q > 0$ (thừa) và cộng các $|e_q|$ với $e_q < 0$ (thiếu), trên 79 present query.

### Shared box X/Y — đo yêu cầu Y3

**Vì sao.** Số đếm không lộ ra việc khoanh nhầm vật (mục 2.1). Cần đo trực tiếp: đổi query X → Y thì box có đổi không.

**IoU là gì.** Diện tích phần giao của hai box chia cho diện tích phần hợp. Hai box trùng khít có IoU = 1, không chạm nhau có IoU = 0. IoU ≥ 0.5 được coi là "cùng một vật".

**Cách tính** (script `evaluation/test_xy_overlap_analysis.py`):

1. Với mỗi ảnh, lấy các box được giữ của query X và của query Y.
2. Mỗi box của X: có box nào của Y với IoU ≥ 0.5 không? Có thì đánh dấu "dùng chung". Làm tương tự cho mỗi box của Y.
3. Gộp trên mọi ảnh: tỉ lệ = số box dùng chung / tổng số box của X và Y.
4. Tính trên 39 ảnh, bỏ ảnh mcac_204 vì query t37_1 đã bị loại (D12).

**Ví dụ:** mcac_12 với B2, cả 36 box "plates" đều có box trùng ở "bowls".

**Đọc thế nào:** càng thấp càng tốt. Mô hình lý tưởng có tỉ lệ gần 0%, vì đĩa và bát là các vật khác nhau.

### Kiểm từng box theo điểm nhãn

**Vì sao.** Shared box cho biết box có đổi không, nhưng chưa cho biết box giữ lại **là vật gì**. MUCCA có điểm tâm của từng vật kèm class, nên xếp được mỗi box vào một trong ba nhóm:

- **đúng class:** chứa ít nhất một điểm của class được hỏi;
- **chỉ class khác:** chỉ chứa điểm của class khác;
- **không trúng:** không chứa điểm nào (thường là mảnh nhỏ của một vật, hoặc nền).

**Hạn chế phải nói:** cách xếp này **dễ dãi**. Một box to phủ cả bát lẫn đĩa vẫn tính là "đúng class". Vì vậy tỉ lệ "đúng class" là mức trên, tỉ lệ "class khác" là mức dưới. N4 cũng cho thấy kiểm tự động lạc quan hơn người kiểm (3/21 so với 1/21).

### Khoảng tin cậy 95% bằng bootstrap theo ảnh

**Vì sao cần CI.** Chỉ có 40 ảnh test. Giả sử P+F tốt hơn B0 1.88 MAE: đó là khác biệt thật, hay do tình cờ test có vài ảnh hợp với P+F? CI trả lời câu hỏi "nếu lấy một bộ 40 ảnh khác cùng kiểu, chênh lệch có thể dao động trong khoảng nào".

**Vì sao lấy mẫu lại theo ẢNH, không theo query.** Ba query trên cùng ảnh **không độc lập**: ảnh khó thì cả ba thường cùng sai. Nếu lấy mẫu lại từng query riêng lẻ, ta giả vờ có 119 mẩu thông tin độc lập trong khi thật ra chỉ có khoảng 40. CI khi đó **hẹp giả tạo**, trông chắc chắn hơn sự thật.

**Cách làm từng bước** (Efron, 1979; 5000 lần, seed 331):

1. Bốc ngẫu nhiên 40 ảnh từ 40 ảnh test, **có hoàn lại**. Một ảnh có thể được bốc 2–3 lần, ảnh khác không được bốc.
2. Lấy mọi query của các ảnh đã bốc, tính MAE của cách A và cách B, lấy hiệu A − B.
3. Lặp 5000 lần, được 5000 giá trị hiệu.
4. Sắp xếp. Giá trị ở vị trí 2.5% và 97.5% là hai đầu của CI 95%.

**Đọc CI:**

- CI **không chứa 0** (ví dụ [−3.66, −0.44]): gần như mọi bộ ảnh giả lập đều cho cùng chiều, nên chênh lệch **đáng tin**.
- CI **chứa 0** (ví dụ [−3.32, +0.24]): chưa đủ bằng chứng để nói cách nào hơn. **Không có nghĩa là hai cách bằng nhau.** Muốn nói "bằng nhau" thì phải làm kiểm định tương đương, nhóm không làm.

## 4.4 Giao thức "chọn trước, xem sau" (slide 26)

**Vì sao chặt như vậy.** Dữ liệu ít (60 query dev), tham số nhiều (τ, M, bounds, θ, cộng khoảng 90 cấu hình). Thử đủ nhiều thì kiểu gì cũng có một cấu hình **tình cờ** hợp với 60 query đó. Nếu chọn cấu hình tốt nhất trên một tập rồi báo số của chính tập đó, con số sẽ đẹp hơn thực tế. Cách duy nhất để con số cuối **không thiên lệch** là: chọn xong, khóa lại, rồi mới nhìn một tập hoàn toàn mới, đúng một lần.

> Ví dụ đời thường: làm 90 đề thi thử rồi khoe đề điểm cao nhất thì chưa nói lên trình độ. Phải khóa cách học lại, rồi thi một đề chưa từng thấy.

![Giao thức chọn trước, xem sau](figures/fig_protocol.png){width=100%}

**Năm bước:**

1. **Dữ liệu được người kiểm, khóa bằng hash** (mục 4.1).
2. **Viết luật chọn D9 trước khi chạy dev.** *Chọn cấu hình có MAE dev nhỏ nhất, với điều kiện MAE present ≤ của B0 **và** FPR_absent ≤ của B0. Không cấu hình nào đạt thì báo kết quả âm (B0 là tốt nhất).*
   - *Vì sao có hai điều kiện:* chặn kiểu "thắng" của Fusion v1, tức giảm MAE chung bằng cách hy sinh present query, hoặc ngược lại.
   - *Vì sao viết trước:* nếu viết luật sau khi đã thấy bảng dev, ta dễ vô tình viết luật sao cho cấu hình mình thích thắng.
3. **Chạy dev, chọn, khóa.** Triệu chạy dev trên Kaggle T4 ngày 11/11. Assistant chấm theo D9 bằng `bundle_offline_v2.py` + `select_offline_v2.py`. Trí khóa cấu hình vào `results/countgdpp/freeze_v2_20261111.json` (sha256 `64e89ef5…`). File khóa ghi luôn bounds, θ và 4 **đối chứng báo kèm**: B0, B2, C6, B2+F.
4. **Test chạy một lần.** Triệu chạy trên Kaggle T4 ngày 11/11, run `p1_test_kaggle_t4_20261111_1430`. Chấm bằng **một** script đọc file khóa (`apply_freeze_v2.py`).
5. **Kiểm lại.** Assistant kiểm hash của file khóa và dữ liệu, rồi tính lại mọi số từ đầu ra thô: khớp tuyệt đối. Ngày 22/11, một script kiểm viết riêng, không dùng code chấm của repo (`evaluation/check_fsc147_survey_independent.py --selftest-w8`), tính lại cả năm cách trên test và cũng khớp. Kết quả xấu cũng **không chạy lại**. Đối chứng không được đổi thành phương pháp chính sau khi xem test.

**Kiểm tái lập — vì sao cần và kiểm gì:**

- **Kiểm A:** CLIP chạy trên Kaggle chấm lại các box phải cho cùng điểm như bản đã lưu (lệch lớn nhất cỡ 3e-7). *Vì sao:* nếu CLIP trên máy khác cho điểm khác thì bộ lọc F không còn là bộ lọc đã khóa.
- **Kiểm C:** chạy lại trên T4 phải khớp tuyệt đối lần chạy trước; trên dev, B2 chạy lại trùng B2 đã lưu 60/60 query. *Vì sao:* chứng minh T4 tự lặp lại được, nên chênh lệch giữa các cách không phải do ngẫu nhiên của máy.
- **Kiểm thêm:** lượt 1 trong lần chạy P phải trùng hệt B0. *Vì sao:* P, B2 và B0 cùng dựa trên lượt 1; lượt 1 lệch thì so sánh không công bằng.
- *Lưu ý khi bị hỏi:* các tài liệu cũ mô tả Kiểm A/C hơi khác nhau. Bản trên theo `reports/TRIEU_P1_COLAB_T4_20261103.md`, nơi đặt ra hai kiểm này; báo cáo chi tiết mục 5.3 gộp phần "lượt 1 trùng B0" vào Kiểm A.
- **Chỉ so các cách trong cùng một lần chạy trên T4** (D1). *Vì sao:* GPU khác nhau (T4 với A2000) cho số lệch nhẹ, 5/15 query lệch 1 box ở lượt 1. So khác máy thì không biết chênh lệch do phương pháp hay do máy.

## 4.5 Kết quả dev và vì sao số dev "lạc quan" (slide dự phòng 43–44)

**Số liệu** (nguồn `reports/DEV_V2_D9_KET_QUA_20261111.md`; dev 20 ảnh, 60 query: 40 present, 20 absent):

| Cách | MAE | MAE present | FPR_absent |
|---|---:|---:|---:|
| B0 | 6.28 | 8.25 | 0.20 |
| B2 | 9.15 | 12.00 | 0.20 |
| **P(τ 0.20, M 5)+F** | **3.53** | **5.05** | **0.05** |
| P(τ 0.18–0.22, M 10)+F | 3.62–3.63 | 5.03–5.22 | 0.05–0.20 |
| B2+F | 3.73 | 5.15 | 0.20 |
| P+T+F | 3.78 | | |
| C6 = B0+F | 4.02 | 5.80 | 0.05 |

- Có **17 cách** đạt hai điều kiện của D9. Trong đó MAE nhỏ nhất là P(τ 0.20, M 5)+F, nên D9 chọn nó.
- Bảng thứ hạng đầy đủ có **90 dòng** (2 lần chạy M = 5 và M = 10, mỗi lần nhiều nguồn box × {không lọc, +S, +F}), 81 cấu hình khác nhau sau khi bỏ trùng. Nguồn: `results/countgdpp/p1_dev_kaggle_t4_20261111_1203_posthoc_20261115/summary.json`.

**Vì sao số dev lạc quan.** Bounds và θ được chọn **chính trên 60 query này** để tổng sai số nhỏ nhất (mục 3.6). Cấu hình thắng lại được chọn vì có MAE dev nhỏ nhất trong khoảng 80 cấu hình sát nhau. Cả hai bước đều "khớp" với dev. Vì vậy 3.53 **không** phải ước lượng cho ảnh mới. Số để báo cáo là số test.

## 4.6 Kết quả test — trả lời RQ3 (slide 27; bảng đủ có RMSE ở dự phòng 40)

**Nguồn:** `results/countgdpp/p1_test_kaggle_t4_20261111_1430_eval/result.json`; báo cáo `reports/KET_QUA_TEST_CUOI_20261111.md`.

| Cách | MAE | MAE present | FPR_absent | Δ MAE so với B0 [CI 95%] |
|---|---:|---:|---:|---|
| B0 | 7.71 | 8.32 | 0.250 | — |
| B2 | 9.61 | 10.24 | 0.250 | +1.90 [+0.81, +3.03] |
| **P+F (chính, đã khóa)** | **5.82** | **6.84** | **0.225** | **−1.88 [−3.66, −0.44]** |
| B2+F (báo kèm) | 5.70 | 6.81 | 0.250 | −2.01 [−3.94, −0.40] |
| C6 = B0+F (báo kèm) | 4.63 | 6.48 | 0.100 | −3.08 [−6.62, −0.51] |

![MAE test và chênh lệch so với B0, kèm CI 95%](figures/fig_results_test.png){width=80%}

**Các con số này tính ra như thế nào:**

- MAE B0 = 917 / 119 = 7.706; MAE P+F = 693 / 119 = 5.824 (tổng sai số tuyệt đối chia số query).
- Δ = 5.824 − 7.706 = **−1.88**.
- "Giảm 24%" = 1.882 / 7.706 ≈ 24.4%.
- CI [−3.66, −0.44] từ bootstrap theo ảnh (mục 4.3), tính trong `apply_freeze_v2.py`.
- So từng query với B0: P+F tốt hơn ở 42 query, kém hơn ở 24, bằng ở 53 (`vs_B0_image_bootstrap` trong `result.json`).

**Đọc thế nào — câu nói đúng:**

- "So với CountGD++ một lượt, cấu hình đã khóa giảm MAE **24%** (7.71 → 5.82). CI 95% không chứa 0, nên mức giảm đáng tin ở mức 95%." Đây là **so sánh chính, khai báo trước**.
- "Lượt 2 gốc làm kết quả kém đi: B2 − B0 = +1.90, CI không chứa 0." Đây là lần thứ ba thấy điều này (sau pilot và p4_unseen_v1), lần này trên tập lớn hơn và khóa trước.
- "So với B2, MAE giảm 39% (9.61 → 5.82)." **Chỉ là con số mô tả.** Phép so P+F với B2 không nằm trong kế hoạch kiểm định khai báo trước, nên nhóm không tính CI và không nói "có ý nghĩa thống kê".
- C6 có số tốt nhất (4.63) nhưng là đối chứng. So với P+F: −1.19, CI [−3.32, +0.24], **chứa 0**, nên chưa đủ chắc C6 hơn. Nhóm không đổi C6 thành kết quả chính (mục 4.12 giải thích vì sao).

**Độ nhạy D11.** 15/120 query test có ghi chú cần xem lại nhãn. Thay GT bằng số người đếm thì MAE đổi dưới 0.06 và thứ tự các cách không đổi (Triệu tính). Vậy kết luận không phụ thuộc vào mấy nhãn đáng ngờ đó.

## 4.7 Phân rã: cải thiện đến từ F, không đến từ P (slide 28)

**Vì sao phân tích thêm.** RQ2 hỏi "cách sửa nào có ích". Bảng test cho biết P+F tốt hơn, nhưng chưa cho biết nhờ P hay nhờ F. Các phân tích sau là **post-hoc**: làm sau khi có kết quả test, bằng CPU trên đầu ra đã lưu, chỉ để giải thích, không dùng để chọn hay đổi gì.

### P gần như không đổi gì

**Cách tìm ra:** đọc lại bộ pseudo-exemplar mà P và B2 chọn ở từng query test, so từng cái. Script `evaluation/test_pseudo_exemplar_check.py`.

**Kết quả:** **108/120 query (90%), P chọn y hệt bộ mẫu của B2.**

**Vì sao:** với M = 5, P xét 5 box đầu, và τ = 0.20 khá thấp so với khoảng cosine 0.12–0.34. Nên 3 box đầu thường đều qua ngưỡng, và P chọn lại đúng 3 box mà B2 vốn chọn. Theo cách kiểm điểm nhãn (dễ dãi), tỉ lệ mẫu đúng class chỉ tăng từ 82% (B2) lên 85% (P).

**Bằng chứng thứ hai:** B2+F so với P+F = −0.13, CI [−0.41, +0.18], chứa 0. Bỏ P đi, kết quả gần như không đổi.

**Đọc thế nào:** P đúng hướng nhưng **quá nhẹ tay** để thay đổi đầu vào lượt 2. Ngưỡng τ cao hơn có thể khác, nhưng chọn lại sau khi xem test là vi phạm giao thức, nên nhóm chỉ ghi vào hướng phát triển.

### F đổi lỗi đếm thừa thành lỗi đếm thiếu

| 79 present query | Tổng đếm thừa | Tổng đếm thiếu |
|---|---:|---:|
| B0 | +580 | −77 |
| B2 | +751 | −58 |
| P+F | +243 | **−297** |

**Đọc thế nào:**

- B0 vốn **đếm thừa** rất nhiều (580 vật). Lượt 2 còn thêm khung (751).
- F cắt mạnh phần thừa (751 → 243) nhưng đếm thiếu tăng (58 → 297). F bỏ những box mô hình không chắc, trong đó có cả vật đúng (như box 2 trong ví dụ việt quất).
- Tổng lỗi giảm (B0 657 → P+F 540 ở present query), nên MAE giảm. Nhưng xu hướng đếm thiếu là cái giá phải nói rõ.

## 4.8 F thật sự làm gì với từng box (slide 29)

**Nguồn:** `reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md`; script `evaluation/test_xy_overlap_analysis.py`.

| Cách | Box giữ (present) | Đúng class | Chỉ class khác | Không trúng | Shared box X/Y [CI 95%] |
|---|---:|---:|---:|---:|---|
| B0 | 1481 | 60.4% | 34.6% | 5.1% | 64% [51, 75] |
| B2 | 1671 | 56.6% | 34.6% | 8.8% | 71% [58, 81] |
| P+F | 924 | 66.3% | 32.7% | **1.0%** | 59% [40, 74] |
| C6 | 746 | **76.9%** | **21.3%** | 1.7% | **24%** [11, 37] |

**Đọc từng điều:**

1. **Khoảng 1/3 box CountGD++ đếm là vật class khác** (34.6%). Đây là nguồn lỗi chính khi ảnh có nhiều class.
2. **CountGD++ phần lớn trả cùng một nhóm vật dù hỏi X hay Y:** B0 64%, B2 71%. Lượt 2 làm nặng thêm.
3. **Lượt 2 thêm chủ yếu box rác:** "không trúng" tăng 5.1% → 8.8%. Ví dụ blueberries: B2 thêm 50 box là từng hạt nhỏ của quả mâm xôi đen.
4. **F áp sau lượt 2 dọn gần hết box rác** (8.8% → 1.0%), số box giảm gần một nửa. Nhưng tỉ lệ box class khác gần như không giảm (32.7%), và shared box vẫn 59%. Tức là **F dọn rác, nhưng chưa tách được X với Y**.
5. **C6 (F áp ngay sau lượt 1) tách tốt hơn rõ:** shared box 24%, box class khác 21.3%. Lý do có thể: C6 lọc **trước khi** lượt 2 kịp thêm các box "giống mẫu giả".
6. **Ở absent query**, 92–100% box đếm nhầm nằm trên một **vật có thật khác** trong ảnh, không phải trên nền. Mô hình "trỏ lại" vào vật có sẵn thay vì trả 0. Tổng số box đếm nhầm ở absent query: B0 260 (trong đó 249 nằm trên vật có nhãn), C6 chỉ còn 39.

**CI của shared box** cũng tính bằng bootstrap theo ảnh, chỉ để mô tả. Hai ảnh của C6 không còn box nào ở cả X lẫn Y, nên mẫu số của C6 là 37 ảnh.

## 4.9 Theo loại cặp: cải thiện đến từ đâu (slide dự phòng 47)

**Vì sao xem.** Test có hai loại cặp với bản chất khác nhau. Gộp chung có thể che mất việc phương pháp chỉ giúp một loại. Script `evaluation/test_stratified_posthoc.py`.

| Cách | Cặp khác hẳn (13 ảnh): MAE / Δ so với B0 [CI] | Cặp dễ nhầm (27 ảnh): MAE / Δ so với B0 [CI] |
|---|---|---|
| B0 | 4.59 / — | 9.23 / — |
| B2 | 7.05 / +2.46 [+0.38, +4.74] | 10.85 / +1.63 [+0.39, +2.86] |
| **P+F** | 5.10 / +0.51 [−0.72, +1.82] | **6.18 / −3.05 [−5.43, −0.96]** |
| C6 | 5.72 / +1.13 [−0.87, +3.51] | **4.10 / −5.13 [−10.16, −1.60]** |

![MAE theo loại cặp và phân rã lỗi](figures/fig_strata_errors.png){width=100%}

**Đọc thế nào (điểm phải chủ động nói với thầy):**

- **Cải thiện đến từ cặp dễ nhầm** (quả với quả, đĩa với bát). Ở đó B0 đếm thừa rất nhiều và bộ lọc có tác dụng rõ.
- **Cặp khác hẳn** (người–xe), đúng dạng X/Y ban đầu: B0 đã khá tốt (4.59). Các cách lọc **chưa khác biệt chắc** (CI chứa 0) và có xu hướng đếm thiếu ở present query (MAE present: B0 3.54, P+F 6.12, C6 8.50). Bù lại, C6 giảm báo nhầm absent ở nhóm này (FPR 0.46 → 0.08).
- Nhóm khác hẳn chỉ có 13 ảnh, **thiếu lực thống kê**. Đây là phân tích post-hoc, chỉ mang tính mô tả.

## 4.10 Bốn ví dụ (slide 19, dự phòng 45–46)

Màu box: xanh = đúng class; đỏ = class khác; xám = không trúng điểm nhãn nào. Chấm trắng = điểm nhãn của class được hỏi. Hình trong `reports/figures/`, vẽ bằng `evaluation/make_report_figures.py`.

![Thành công — "blueberries", GT 7](figures/fig_example_t05_1_mcac_25.png){width=100%}

![Lỗi X/Y còn sót — "bowls", GT 3](figures/fig_example_t01_2_mcac_12.png){width=100%}

![Thất bại — "dogs", GT 4](figures/fig_example_t33_1_mcac_171.png){width=100%}

![Lọc quá tay — "people", GT 31](figures/fig_example_t40_1_mcac_224.png){width=100%}

| Loại | Query | Câu chuyện | Dạy điều gì |
|---|---|---|---|
| Thành công | t05_1 "blueberries", GT 7 | B0 36, B2 65, **P+F 8**, C6 9. B2 thêm 50 box xám là từng hạt của quả mâm xôi | F dọn box rác rất tốt |
| Lỗi X/Y còn sót | t01_2 "bowls", GT 3 | Chồng đĩa bị đếm là bát ở mọi cách (P+F 17, C6 20) | CLIP cũng nhầm đĩa chồng với bát |
| Thất bại | t33_1 "dogs", GT 4 | Ảnh có 80 cừu, 7 dê, 4 chó. Đàn cừu (cùng vài con dê) bị đếm là chó (66–101) ở mọi cách | CLIP không tách được các con vật gần giống nhau ở ô cắt nhỏ |
| Lọc quá tay | t40_1 "people", GT 31 | Không có box sai class, nhưng F bỏ cả người thật (P+F 13, C6 3) | Một ngưỡng chung cho mọi ảnh gây đếm thiếu ở ảnh đông vật |

## 4.11 Khảo sát 300 ảnh FSC-147: cải tiến áp dụng được tới đâu (slide 30)

**Vì sao làm.** Kết luận "lượt 2 gây hại" và "F giúp" đều rút ra trên ảnh nhiều class. Thầy có thể hỏi: "bỏ lượt 2 hay thêm F có làm hỏng ảnh bình thường (một class) không?". Không kiểm thì không trả lời được.

**Là gì và làm thế nào.**

- Khai báo trước ngày 20/11 (`experiments/fsc147_survey/KHAI_BAO_TRUOC_FSC147_20261120.md`): ghi rõ câu hỏi, so sánh chính, cách đọc CI **trước khi chạy**.
- Mẫu cố định 300 ảnh từ FSC-147 test, rút ngẫu nhiên seed 331. GT từ 8 đến 621 vật (trung vị 36); 163 ảnh ≤ 40 vật, 137 ảnh > 40 vật.
- Chạy một lần trên Kaggle T4 (Triệu chạy ngày 22/11), 5 cách, tham số giữ nguyên từ freeze v2.
- Không crop, không exemplar GPT-5: để cùng điều kiện "chỉ text" như thí nghiệm MUCCA.
- So sánh chính là **B0 − B2** (giữ hay bỏ lượt 2), bootstrap ghép cặp theo ảnh.
- Assistant kiểm độc lập bằng script viết riêng, không import code repo: **PASS**.

**Số liệu** (nguồn `reports/TRIEU_FSC147_KHAO_SAT_20261122.md`; mọi query đều present):

| Cách | MAE | Bias | Đếm thừa / thiếu | MAE ảnh ≤ 40 vật | MAE ảnh > 40 vật |
|---|---:|---:|---|---:|---:|
| B0 | 13.88 | −1.54 | 1.851 / 2.312 | 3.95 | 25.69 |
| B2 | **13.32** | −0.23 | 1.964 / 2.033 | **3.44** | **25.09** |
| P+F | 18.01 | −14.68 | 500 / 4.904 | 3.50 | 35.28 |
| B2+F | 17.98 | −14.79 | 478 / 4.915 | 3.65 | 35.02 |
| C6 | 25.11 | −20.93 | 627 / 6.907 | 5.34 | 48.64 |

Bias = trung bình của (đếm − GT). Âm nghĩa là có xu hướng đếm thiếu.

| So sánh | Δ MAE | CI 95% | Đọc |
|---|---:|---|---|
| **B0 − B2 (chính)** | +0.55 | [−3.00, +4.30] | Chưa thấy khác biệt rõ |
| P+F − B2 | +4.69 | [+2.25, +7.50] | P+F kém hơn trên mẫu này |
| P+F − B0 | +4.14 | [+0.56, +8.09] | P+F kém hơn trên mẫu này |

**Đọc thế nào:**

1. Trên ảnh một class, **giữ hay bỏ lượt 2 chưa khác nhau rõ**. Vậy "lượt 2 gây hại" chỉ đúng cho **ảnh nhiều class**. Điều này hợp lý: ảnh một class thì box chắc nhất gần như luôn đúng class, nên mẫu giả không gây nhầm.
2. **Cấu hình của nhóm kém hơn**, chủ yếu ở ảnh > 40 vật (35.28 so với 25.09), do **đếm thiếu** (ở nhóm này thiếu 4.416 vật so với 1.910 của B2).
3. **Giải thích có thể:** θ của F được chọn trên ảnh MUCCA 3–40 vật, nên lọc quá tay ở ảnh dày. Khảo sát **chưa tách được** ảnh hưởng của mật độ vật với khác biệt giữa hai bộ dữ liệu. Chỉ nói "có thể".
4. Ở ảnh ≤ 40 vật, P+F và B2 gần nhau (3.50 và 3.44), nhưng không kiểm định tương đương, nên không nói "bằng nhau".
5. → **Phạm vi:** cải tiến mới kiểm chứng trên ảnh nhiều class, ít đến vừa vật. Ảnh một class, đông vật thì nên giữ CountGD++ gốc.

**Giới hạn khi nói:** chỉ đúng cho mẫu 300 ảnh và điều kiện này, không phải benchmark đầy đủ; không nói gì về absent query; không so với 8.34 / 8.39.

## 4.12 Hướng thử thêm trên dev và bài học chọn cấu hình (slide 31)

### Bước A: gán mỗi box cho class giống nhất

**Vì sao thử.** F chưa tách được X với Y (59% shared box). Ý tưởng nhắm thẳng vào Y3: một box chỉ nên thuộc về **một** class.

**Là gì.** Với mỗi box đang được giữ, CLIP so ô cắt với tên **mọi class được hỏi trên cùng ảnh** (X, Y, Z). Box chỉ được giữ nếu nó giống class đang hỏi **nhất**. Bước này không có tham số nào để chỉnh.

**Làm thế nào.** Khai báo trước ngày 22/11 (`experiments/xy_clip_assign/KHAI_BAO_TRUOC_XY_CLIP_20261122.md`), Trí đồng ý trước khi chạy. **Chỉ chạy trên dev**, không chạy trên test. CLIP tính lại trên CPU khớp điểm Kaggle (lệch lớn nhất 1.37e-6).

**Số liệu** (nguồn `reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md`):

| Dev (20 ảnh) | P+F | P+F + bước A |
|---|---:|---:|
| Shared box X/Y | 61.6% | **2.9%** |
| Box đúng class | 70.2% | 83.0% |
| FPR absent | 0.05 | 0.00 |
| **MAE present** | **5.05** | 6.92 |
| Đếm thừa / thiếu | 76 / 126 | 19 / 258 |

So sánh chính: shared box −0.587, CI [−0.735, −0.404]; MAE present +1.88, CI [−0.03, +3.73].

**Đọc thế nào:** **đánh đổi.** Bước A tách X/Y gần như hoàn toàn và có chọn lọc: bỏ 67% box sai class (127 → 42) nhưng chỉ 30% box đúng class (327 → 230). Tuy vậy 30% vật đúng bị bỏ nhầm làm đếm thiếu tăng gấp đôi, nên số đếm không tốt hơn. Chỗ nghẽn **không nằm ở luật gán**, mà ở độ tin cậy của CLIP trên ô cắt nhỏ với các class gần nghĩa.

### Bài học về chọn cấu hình: C6

| Cách | Dev | Test | Thay đổi |
|---|---:|---:|---:|
| B0 (không chọn tham số nào) | 6.28 | 7.71 | +1.42 |
| **P+F** (thắng theo D9) | 3.53 | 5.82 | **+2.29** |
| B2+F | 3.73 | 5.70 | +1.96 |
| **C6** | 4.02 | 4.63 | **+0.61** |

Trên dev, C6 đứng thứ 25/90 cấu hình (thứ 7/15 khi gom theo họ phương pháp). Trên test, C6 tốt nhất trong 5 cách được báo. **Vì sao thứ hạng đổi,** xếp từ chắc nhất tới chỉ là giải thích:

1. **Thứ hạng nằm trong nhiễu ở cả hai tập.** C6 − P+F: dev +0.48 [−0.62, +1.63], test −1.19 [−3.32, +0.24]. Cả hai CI đều chứa 0. "Đảo thứ hạng" không chứng minh C6 hơn P+F, chỉ cho thấy 60 query dev không đủ phân biệt các cách đứng đầu. Ở dev, 7 họ đứng đầu chỉ cách nhau khoảng 0.48 MAE (4.02 − 3.53; trước đây báo cáo và slide ghi 0.49 do làm tròn từng số trước khi trừ; ngày 01/12 đã sửa thành 0.48 ở slide dự phòng 43–44 và báo cáo LaTeX), trong khi một CI điển hình rộng khoảng 2.
2. **"Lời nguyền người thắng".** Chọn cấu hình có MAE nhỏ nhất trong khoảng 80 cấu hình gần bằng nhau thì cấu hình thắng thường là cấu hình **gặp may nhất** trên dev. Sang dữ liệu mới, nó "hụt" nhiều nhất. Bảng trên khớp đúng: test khó hơn dev một chút (B0 cũng tăng +1.42), nhưng P+F hụt +2.29, còn C6 chỉ +0.61.
3. **C6 có ít tham số hơn.** C6 chỉ chọn 5 số của F. P+F chọn thêm τ, M và đi qua lượt 2, tức thêm nguồn biến động. Càng nhiều lựa chọn thì càng dễ khớp với ngẫu nhiên.
4. **Cơ chế:** C6 lọc trước khi lượt 2 kịp thêm box theo mẫu giả (mục 4.8).

**Bài học:** khi các cách đứng đầu nằm trong cùng khoảng nhiễu, nên ưu tiên **cách đơn giản hơn**, hoặc dùng dev lớn hơn. Nhóm **không đổi** kết quả chính sau khi xem test. Nếu đổi sang C6, con số 4.63 sẽ thành ước lượng thiên lệch, đúng loại lỗi mà giao thức ngăn chặn. C6 là **giả thuyết mạnh cho lần kiểm sau**, kèm lưu ý: trên FSC-147 ảnh dày, C6 kém nhất (MAE 25.11).

## 4.13 Chi phí tính toán (slide dự phòng 42)

Đo trên Kaggle T4, lần chạy test, bỏ query đầu vì khởi động mất 3.3 s (nguồn `reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md` mục 4):

| Cách | Lượt 1 | Lượt 2 (khi chạy) | Số query có chạy lượt 2 | Trung bình |
|---|---:|---:|---:|---:|
| B0 | 0.89 s | — | — | **≈ 0.89 s** |
| B2 | 0.89 s | 0.88 s | 85/119 | **≈ 1.52 s** |
| P | 0.89 s | 0.88 s | 83/119 | **≈ 1.50 s** + CLIP |

- Lượt 2 chỉ chạy khi lượt 1 có box > 0.23 (mục 3.2), nên không phải query nào cũng chạy.
- Runner của lần test **không ghi thời gian CLIP**. Số CLIP duy nhất có là ở khảo sát FSC-147: bước chấm CLIP cho box của **cả ba nguồn** (B0, B2, P) mất 404 s cho 300 query. Đó là tổng của bước chấm, không phải thời gian CLIP riêng của một cấu hình.
- C6 bỏ được lượt 2, nên tiết kiệm khoảng 40% thời gian CountGD++.

## 4.14 Demo: chạy model thật trên ảnh mới (slide 32)

**Vì sao cần demo chạy thật.** Phiếu chấm mục 4.4 yêu cầu demo. App chỉ xem lại kết quả đã lưu thì không chứng minh được phương pháp chạy trên **ảnh mới**. Vì vậy demo chính phải nhận ảnh bất kỳ và chạy model ngay.

**Là gì.** Web Gradio: Ctrl+V dán ảnh (hoặc kéo thả) → nhập tên vật, ví dụ `bowls, plates` → bấm **Chạy**. Mỗi tên vật hiện 4 ảnh box cạnh nhau (B0, B2, P+F, C6), số đếm, thời gian. Khi có ≥ 2 tên vật thì có thêm bảng shared box X/Y.

**Làm thế nào — các điểm phải giữ đúng:**

| Điểm | Vì sao |
|---|---|
| Cùng checkpoint, cùng môi trường như lần test, kiểm hash | Để demo là đúng phương pháp đã báo cáo, không phải một bản khác |
| P(τ 0.20, M 5); F với θ **riêng** của từng cách (P+F 0.604, C6 0.427) | Mỗi cách có bounds và θ riêng (D2); dùng chung một ngưỡng là sai |
| Lượt 1 chạy **một lần** và dùng chung cho cả bốn cách | Giống runner gốc; bốn cách khác nhau chỉ ở các bước sau |
| Model nạp một lần lúc mở app | Mỗi lần bấm không phải chờ nạp lại |
| Ảnh mới không có GT → **không tính MAE**; có ô GT tùy chọn | Không có đáp án thì không có sai số; ảnh demo không vào bảng kết quả nghiên cứu |
| Khi chạm 900 box, app cảnh báo | 900 là trần của mô hình, không phải số vật |

**Chạy ở đâu:**

- **Kaggle T4:** notebook `demo/live/kaggle_live_demo.ipynb` dựng môi trường giống hệt lần test rồi in một link `https://….gradio.live`. Laptop không dùng được vì torch trên máy chỉ có bản CPU, máy không có nvcc để build phần CUDA của model, và GPU chỉ 4 GB.
- **Đã kiểm trên CPU laptop** (chỉ để kiểm chức năng, chậm khoảng 10 s mỗi lượt):
  - chạy 3 query test (plates, bowls, blueberries): số đếm cả bốn cách trùng `result.json`, tức wrapper khớp pipeline đã khóa;
  - kiểm giao diện bằng Edge với Ctrl+V thật, 2 ảnh mới từ Wikimedia Commons: đạt 11/11 bước.
- **Trạng thái tới 27/11:** bản GPU trên Kaggle **chưa chạy**, chờ Trí mở phiên Kaggle. Dự phòng khi mất mạng: app xem lại kết quả test đã lưu (`demo/app_replay.py`).

![Demo chạy trên CPU: ảnh cừu và chó, query "sheep, dogs"](../final/shared/figures/demo_live_cpu_sheep.png){width=70%}

**Thấy gì khi thử ảnh mới:** ảnh cừu và chó, B2 dùng chung **10/10** box cho hai tên vật, đúng lỗi X/Y đồ án nghiên cứu. Đây là điểm "thực nghiệm khác tài liệu tham khảo" trên slide: bài báo không đo lỗi X/Y.

Hướng dẫn đầy đủ: `demo/live/README.md`.

---

# Mục 5. Nhận xét và kết luận (slide 33–38)

## 5.1 Những điều kết quả chưa trả lời được (slide 34)

**Vì sao tự nêu hạn chế.** Thầy sẽ hỏi. Tự nói trước cho thấy nhóm hiểu giới hạn của mình, và giữ được thế chủ động. Mỗi hạn chế dưới đây có lý do và bằng chứng.

**Về phương pháp:**

1. **Bài X/Y chưa giải quyết xong.** MAE present vẫn là 6.84, trong khi mỗi present query trung bình chỉ có 12.4 vật (978 vật / 79 query). Tức là vẫn sai khoảng một nửa số vật. Shared box vẫn 59%.
2. **F dùng một ngưỡng chung cho mọi ảnh**, nên lọc quá tay ở ảnh đông vật (ví dụ "people" GT 31, P+F 13; FSC-147 ảnh > 40 vật).
3. **CLIP yếu với ô cắt nhỏ và class gần giống nhau** (cừu/dê–chó, chồng đĩa–bát). Bước A trên dev xác nhận: CLIP bỏ nhầm khoảng 30% box đúng class.
4. **Cơ chế lượt 2 mới hiểu một phần:** H2 chưa kiểm, T chưa chạy trên test, tỉ lệ T gỡ được không ổn định (21% và 67%).

**Về cách đánh giá:**

5. **Mẫu nhỏ:** 40 ảnh test, chỉ 13 ảnh cặp khác hẳn. Phân tích theo nhóm là post-hoc.
6. **Kết quả chính chỉ trên một bộ dữ liệu** (MUCCA). Khảo sát FSC-147 là bổ sung, chỉ có present query.
7. **Nhãn:** 15/120 query test có ghi chú cần xem lại (độ nhạy: MAE đổi dưới 0.06). Kiểm "điểm trong box" là xấp xỉ dễ dãi.
8. **Chưa đo riêng thời gian CLIP** của từng cấu hình.
9. **Số dev lạc quan**, thứ hạng dev không giữ được trên test.

**Câu chốt:** "Nhóm không gọi đây là SOTA. Cải thiện có phạm vi, có điều kiện, và kèm xu hướng đếm thiếu."

## 5.2 Kết luận theo từng câu hỏi nghiên cứu (slide 35)

| Vấn đề (RQ1) | Cải tiến (RQ2) | Kết quả (RQ3, test khóa trước) |
|---|---|---|
| VĐ1. Đổi query, box gần như không đổi (64% shared box) | **F**: CLIP kiểm từng box | ✓ P+F: 7.71 → **5.82** (−24%, CI không chứa 0); chủ yếu ở cặp dễ nhầm |
| VĐ2. Pseudo-exemplar sai class | **P**: CLIP kiểm pseudo-exemplar | ✗ Hầu như không đổi exemplar (108/120 query giống B2) |
| VĐ3. Lượt 2 làm lỗi nặng thêm | **T**: bỏ phép max (phép thử) | Một phần: gỡ 21% tác hại trên dev; B2 kém B0 trên test |
| Phạm vi | Khảo sát FSC-147, 300 ảnh | ✗ Kém CountGD++ gốc: P+F − B2 = +4.69 trên cả 300 ảnh, chủ yếu ở ảnh > 40 vật (35.28 so với 25.09) → mới kiểm chứng cho ảnh nhiều class, ít đến vừa vật |

**Nói gọn từng RQ:**

- **RQ1:** trên ảnh nhiều class, CountGD++ thường trả cùng một nhóm box dù đổi query; khoảng 1/3 box là vật class khác; lượt 2 làm nặng thêm. Phép max chỉ giải thích một phần.
- **RQ2:** giảm được lỗi mà không huấn luyện lại. Thành phần có ích là F. P với ngưỡng đã chọn gần như không đổi bộ mẫu.
- **RQ3:** trên test khóa trước, giảm 24% so với một lượt, CI không chứa 0.

## 5.3 Hướng phát triển (slide 36) — mỗi hướng xuất phát từ hạn chế nào

| Hướng | Vì sao (từ hạn chế nào) |
|---|---|
| Chỉ phân xử những box bị X và Y **tranh nhau**, giữ nguyên box khác; dùng verifier mạnh hơn (CLIP lớn hơn, crop có ngữ cảnh) | Bước A tách X/Y tốt nhưng bỏ nhầm vật đúng ở cả chỗ không có tranh chấp |
| Ngưỡng thích ứng theo mật độ vật | F lọc quá tay ở ảnh đông (FSC-147, "people" GT 31) |
| Kiểm C6 trên một tập mới, độc lập | C6 tốt nhất trên test nhưng chỉ là đối chứng; C6 kém nhất trên FSC-147 ảnh dày |
| Kiểm H2: so text score của cùng box ở lượt 1 và lượt 2 | Phép max chỉ giải thích một phần |
| Dùng negative prompt "không đếm Y" có sẵn trong CountGD++ | Một cách khác để tách X/Y, chưa thử |

**Lưu ý:** mọi hướng trên đều cần một **tập kiểm mới**, vì tập test hiện tại đã dùng một lần.

## 5.4 Phân công công việc (slide 37; nguồn: `reports/PHAN_CONG_TRI_TRIEU_BAO_CAO_SLIDE.md`)

| Hạng mục | Trí | Triệu |
|---|---|---|
| Môi trường, baseline | Dựng CountGD++ trên Kaggle T4, chạy lại FSCD-147 (8.34) | Kiểm chéo evaluator, tính tay, self-test |
| Pilot, v1 | Chạy pilot 5 ảnh, xem từng query; làm bộ lọc v1 | Tự kiểm lại kết quả v1 |
| Chẩn đoán | Phân tích điểm theo token; quyết định thêm phép thử T | **Blind review 117 box (N4)**; phát hiện cơ chế max khi rà soát N4 |
| Hướng v2 | Chốt D1–D10, chọn hướng P + T | **Đề xuất nhánh P** (theo slide và bảng phân công; một số tài liệu cũ ghi Trí đề xuất, nên hai bạn thống nhất trước buổi bảo vệ); chuẩn bị runner P, chạy pilot P trên T4 |
| Dữ liệu | Kiểm 20 ảnh dev | Rút dev/test bằng script; **kiểm 40 ảnh test**; khóa dữ liệu |
| Thực nghiệm | Chọn và **khóa cấu hình** (freeze v2) | **Chạy dev, chạy test một lần**, chạy khảo sát FSC-147 |
| Viết, trình bày | Bản báo cáo chi tiết, bản gửi thầy, báo cáo LaTeX, slide | Related Work, điểm yếu và hướng thử thêm, rà sửa slide |

---

# Mục 6. Slide đầy đủ, có đánh số trang

Slide `final/slides/main.pdf` (bản Trí sửa ngày 01/12) có **47 trang**: 38 trang trình bày (kể cả trang bìa, mục lục, trang chia mục và trang cảm ơn) + trang "Slide dự phòng" + 8 trang dự phòng. Mọi trang có số x/47. Kịch bản nói: `final/slides/notes.pdf` (37 trang). Bản cho web (đường dẫn `figures/`, `shared/`): `final/slides/web_upload/main.tex`.

| Trang | Nội dung | Mục trong cẩm nang |
|---|---|---|
| 1–2 | Bìa, mục lục | |
| 3 | **Phần 1. Lý do thực hiện đề tài** | Mục 1 |
| 4 | Bối cảnh: đếm vật chỉ bằng tên class; kiểm môi trường FSCD-147 (8.34 so với 8.39) | 1.1–1.2 |
| 5 | Gap: benchmark quen thuộc không kiểm việc đếm đúng class (FSC-147, PrACo, MUCCA) | 1.3 |
| 6 | Related work và vị trí của đồ án | 1.4 |
| 7 | **Phần 2. Phát biểu bài toán** | Mục 2 |
| 8 | Định nghĩa: bài toán X/Y, input, output, ba yêu cầu Y1–Y3 | 1.3, 2.1–2.2 |
| 9 | Câu hỏi nghiên cứu và đóng góp | 2.3 |
| 10 | Minh họa: mcac_12, ba query gần như cùng một tập box | 2.4 |
| 11 | **Phần 3. Phương pháp giải quyết** | Mục 3 |
| 12 | Baseline CountGD++: một lượt (B0) và hai lượt (B2) | 3.1–3.2 |
| 13 | Chẩn đoán: ba vấn đề và hướng xử lý | 3.3 |
| 14 | VĐ1: đổi query, vẫn khoanh vật cũ (mcac_88; 64% shared box) | 3.3 |
| 15 | VĐ2: pseudo-exemplar rơi vào vật khác class (N4, pilot) | 3.3 |
| 16 | VĐ3: phép max và phép thử T | 3.4 |
| 17 | Cải tiến P | 3.5 |
| 18 | Cải tiến F: công thức và bảng 4 box | 3.6 |
| 19 | F trên một ảnh thật: "blueberries" (mcac_25) | 3.6, 4.10 |
| 20 | Tổng thể: các biến thể được so sánh | 3.8 |
| 21 | Điểm khác biệt so với các phương pháp khác | 3.9 |
| 22 | **Phần 4. Thực nghiệm** | Mục 4 |
| 23 | Dữ liệu MUCCA, bốn tập không trùng ảnh, cách rút ảnh | 4.1 |
| 24 | Tổng hợp các bộ dữ liệu và lần đánh giá | 4.2 |
| 25 | Metric: MAE, RMSE, MAE present, FPR_absent, shared box; CI bootstrap | 4.3 |
| 26 | Giao thức "chọn trước, xem sau" | 4.4 |
| 27 | Kết quả test: giảm 24% so với B0 | 4.6 |
| 28 | Phân rã: cải thiện đến từ F, không đến từ P | 4.7 |
| 29 | F bỏ được box không chứa vật, nhưng chưa tách hẳn X với Y | 4.8 |
| 30 | Khảo sát 300 ảnh FSC-147 | 4.11 |
| 31 | Các hướng đã thử thêm (chỉ trên dev): bước A, bài học C6 | 4.12 |
| 32 | Demo chạy model thật | 4.14 |
| 33 | **Phần 5. Nhận xét và kết luận** | Mục 5 |
| 34 | Những điều kết quả chưa trả lời được | 5.1 |
| 35 | Kết luận: vấn đề, cải tiến và kết quả | 5.2 |
| 36 | Hướng phát triển | 5.3 |
| 37 | Phân công công việc | 5.4 |
| 38 | Cảm ơn, mời đặt câu hỏi | Mục 7 |
| 39 | Trang "Slide dự phòng" | |
| 40 | Dự phòng: kết quả test đầy đủ (có RMSE) | 4.6 |
| 41 | Dự phòng: cải tiến v1 trên 10 ảnh mới | 3.7 |
| 42 | Dự phòng: chi phí tính toán và tái lập | 4.13 |
| 43 | Dự phòng: thứ hạng dev theo họ phương pháp | 4.5, 4.12 |
| 44 | Dự phòng: kết quả dev, luật D9 chọn P(τ 0.20, M 5) + F | 4.5 |
| 45 | Dự phòng: ví dụ thất bại ("dogs", "people") | 4.10 |
| 46 | Dự phòng: ví dụ thành công và lỗi X/Y còn sót | 4.10 |
| 47 | Dự phòng: theo loại cặp | 4.9 |

**Đã sửa trên slide ngày 01/12** (theo lần rà số liệu 27/11): slide 35 ghi "kém CountGD++ gốc trên 300 ảnh (+4.69), chủ yếu ở ảnh dày" (trước ghi như thể +4.69 chỉ ở ảnh dày); slide 43–44 ghi 0.48 thay 0.49. Bảng đối chiếu phiếu chấm cũ (`reports/DOI_CHIEU_PHIEU_CHAM_SLIDE_20261125.md`) viết cho bản 48 trang, số trang trong đó không còn khớp.

---

# Mục 7. Hỏi đáp: câu thầy có thể hỏi và cách trả lời

Mỗi câu trả lời đi theo thứ tự: trả lời thẳng → lý do → bằng chứng (số, slide).

**1. "Sao không huấn luyện lại / fine-tune CountGD++?"**
Vì câu hỏi của đồ án là về chính mô hình công khai: nó sai ở đâu và sửa ở bước suy luận được không. MUCCA chỉ có 200 ảnh, dùng để huấn luyện thì không còn đủ ảnh độc lập để kiểm. Sửa ở bước suy luận cũng dễ tái lập trên Kaggle T4 miễn phí.

**2. "MAE 8.34 thấp hơn bài báo, vậy nhóm làm tốt hơn à?"**
Không. Cùng checkpoint, chênh lệch nhỏ do khác máy và thư viện. Con số chỉ chứng minh môi trường chạy đúng (slide 4, 24).

**3. "CI chứa 0 nghĩa là hai cách như nhau phải không?"**
Không. CI chứa 0 nghĩa là chưa đủ bằng chứng để nói cách nào hơn. Muốn nói "như nhau" phải làm kiểm định tương đương, nhóm không làm (slide 25, 27).

**4. "Sao không chọn C6 làm kết quả chính, nó tốt nhất mà?"**
Vì C6 chỉ tốt nhất **sau khi đã xem test**. Nếu đổi lúc này thì con số 4.63 là ước lượng thiên lệch, đúng loại lỗi giao thức muốn chặn. Thêm nữa C6 − P+F có CI [−3.32, +0.24], chứa 0, nên chưa chắc C6 hơn. Nhóm ghi C6 là giả thuyết cho lần kiểm sau (slide 31, dự phòng 40).

**5. "Bước P có tác dụng gì không?"**
Gần như không. P chọn y hệt bộ mẫu của B2 ở 108/120 query, vì τ = 0.20 quá dễ qua. B2+F so với P+F: −0.13, CI chứa 0. Thành phần có tác dụng là F (slide 28).

**6. "Sao giảm 24% mà vẫn nói chưa giải quyết xong?"**
Vì MAE present vẫn 6.84 trong khi trung bình mỗi query chỉ có 12.4 vật, và 59% box vẫn dùng chung giữa X và Y. Giảm được một phần chứ chưa hết (slide 29, 34).

**7. "Sao lấy mẫu bootstrap theo ảnh?"**
Vì ba query trên cùng ảnh không độc lập: ảnh khó thì cả ba cùng sai. Lấy mẫu theo query sẽ làm CI hẹp giả tạo (slide 25).

**8. "Sao không so với DAVE, PseCo, VA-Count?"**
Ba phương pháp đó là framework riêng, phải huấn luyện, và chưa có kết quả trên MUCCA với cùng giao thức. Nhóm không đủ thời gian chạy lại công bằng, nên chỉ so cách làm và ghi rõ "không khẳng định tốt hơn" (slide 21).

**9. "Ảnh một class thì sao, phương pháp có hại không?"**
Có, trên ảnh dày. Khảo sát 300 ảnh FSC-147: P+F kém B2 +4.69, chủ yếu do đếm thiếu ở ảnh > 40 vật. Vì vậy nhóm nói phạm vi là ảnh nhiều class, ít đến vừa vật (slide 30, 35).

**10. "Số dev 3.53 sao lên test thành 5.82?"**
Vì bounds, θ và cấu hình đều chọn ngay trên dev, nên số dev lạc quan. Test là ảnh mới, nên số test mới là ước lượng đúng. Cách thắng trên dev thường hụt nhiều nhất khi sang test ("lời nguyền người thắng") (slide 31, dự phòng 43).

**11. "Demo có chạy model thật không, hay chỉ chiếu ảnh?"**
Chạy thật. Dán ảnh mới, model CountGD++ chạy trên GPU với đúng cấu hình đã khóa. Nhóm đã kiểm wrapper: trên 3 query test, số đếm cả bốn cách trùng kết quả chính thức (slide 32).

**12. "CLIP có đếm không?"**
Không. CLIP chỉ trả lời "ô ảnh này có giống class được hỏi không". Mọi số đếm đến từ CountGD++.

**13. "Vì sao trọng số F là 0.5/0.5?"**
Đặt cố định từ bản v1, không chọn trên dữ liệu. Thêm một tham số trọng số là thêm một chỗ để khớp với ngẫu nhiên của dev.

**14. "1/21 exemplar đúng class, vậy CountGD++ tệ vậy sao?"**
Không suy ra được thế. 21 mẫu đó thuộc 7 query được **chọn vì bị lỗi**, để phân tích lỗi. Ở pilot, tỉ lệ là 23/42. Con số N4 chỉ cho thấy khi mô hình sai thì lỗi bắt đầu từ mẫu (slide 15).

**15. "Sao loại query t37_1?"**
Vì MUCCA gán nhầm class: 3 vật thật ra là bút chì gỗ, không phải bút. Không có đáp án đúng rõ ràng. Quyết định chốt trước khi chạy test (D12).

Bộ 20 câu phản biện khác: `reports/KE_HOACH_SLIDE_THUYET_TRINH.md`.

---

# Phụ lục A. Thuật ngữ

| Thuật ngữ | Nghĩa trong đồ án |
|---|---|
| Class | Loại vật, ví dụ bowls, plates, people |
| Query | Một cặp (ảnh, tên class) |
| Present / absent query | Class được hỏi có / không có trong ảnh. Absent có đáp án đúng là 0 |
| Box | Khung chữ nhật mô hình khoanh quanh một vật. Số đếm = số box được giữ |
| Exemplar | Khung mẫu đưa thêm vào để nói "vật trông như thế này" |
| Pseudo-exemplar | Khung mẫu do **chính mô hình** tự chọn từ lượt 1 |
| Lượt 1 / lượt 2 | Lượt 1: chỉ chữ. Lượt 2: chữ + tối đa 3 pseudo-exemplar |
| Token | Mảnh nhỏ của câu chữ sau khi mã hóa; mỗi exemplar cũng chiếm một token |
| CLIP | Mô hình chấm độ giống giữa ô ảnh và câu "a photo of X". Không đếm |
| Cosine | Độ giống giữa hai vector, càng gần 1 càng giống |
| GT | Đáp án đúng: số điểm người gán cho class đó trong ảnh |
| IoU | Diện tích giao / diện tích hợp của hai box; ≥ 0.5 coi là cùng một vật |
| Shared box X/Y | Tỉ lệ box của X và của Y trùng nhau (IoU ≥ 0.5) |
| dev / test | dev để chọn cách làm; test chỉ dùng **một lần** để đo kết quả cuối |
| Post-hoc | Phân tích làm sau khi có kết quả test, chỉ để giải thích |
| Freeze | File khóa cấu hình (tham số, bounds, θ), có hash |
| Hash (SHA-256) | Dấu vân tay của file; đổi một byte là đổi |
| Bootstrap theo ảnh | Lấy mẫu lại các ảnh 5000 lần để xem chênh lệch có chắc không |
| CI 95% | Khoảng tin cậy; không chứa 0 thì chênh lệch đáng tin ở mức 95% |
| Pre-registered (khai báo trước) | Ghi câu hỏi, so sánh và cách đọc kết quả trước khi chạy |

# Phụ lục B. Bảng tra: con số → nguồn → cách tính

| Con số | Ý nghĩa | File nguồn | Tính thế nào |
|---|---|---|---|
| 8.34 / 24.64 | MAE / RMSE FSCD-147 | `reports/BENCHMARK_FSCD147.md` | Từ số đếm từng ảnh trong `console.log`, 1.190 ảnh |
| 19.4 / 22.0 | MAE pilot B0 / B2 | `results/countgdpp/pilot_eval_20261020/metrics.json` | 15 present query |
| 23/42 | Pseudo-exemplar đúng class ở pilot | `reports/PILOT_SUMMARY.md` | Người xem bằng mắt |
| 6.77 / 13.00 / 5.53 | v1 trên p4_unseen_v1: B0 / B2 / Fusion | `reports/P4_6_UNSEEN_RESULTS_20261027.md` | 30 query |
| 1/21, 1/12 | Pseudo-exemplar đúng class ở N4 | `reports/N4_KET_QUA_TANG_A_20261029.md` | Blind review 117 box, 7 query lỗi |
| 21/21 | Box "people" trùng "cars" ở mcac_88 | như trên | IoU ≥ 0.8 |
| 21%, 67% | Phần tác hại T gỡ được (dev, p4_unseen_v1) | dev: `results/countgdpp/p1_dev_kaggle_t4_20261111_1203_posthoc_20261115/summary.json`; p4: `reports/ASSISTANT_CHAN_DOAN_T_C6_20261111.md` | (B2 − T) / (B2 − B0) |
| 3.53 | MAE dev P+F | `results/countgdpp/freeze_v2_20261111.json` | 60 query dev |
| 0.604 / 0.427 | θ của P+F / C6 | như trên | Ngưỡng làm tổng sai số dev nhỏ nhất |
| 7.71 / 5.82 | MAE test B0 / P+F | `results/countgdpp/p1_test_kaggle_t4_20261111_1430_eval/result.json` | 917 / 119 và 693 / 119 |
| −1.88 [−3.66, −0.44] | Δ P+F − B0 | như trên | Bootstrap theo ảnh, 5000 lần, seed 331 |
| −24% / −39% | Mức giảm so với B0 / B2 | tính từ bảng | 1.882 / 7.706; 3.782 / 9.605 (39% chỉ mô tả) |
| 0.25 / 0.225 / 0.10 | FPR_absent B0 / P+F / C6 | `result.json` | 10/40, 9/40, 4/40 |
| 108/120 | P chọn y hệt mẫu B2 | `evaluation/test_pseudo_exemplar_check.py` | So từng bộ mẫu |
| +580/−77 → +243/−297 | Đếm thừa/thiếu B0 → P+F | `reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md` | Cộng sai số dương / âm trên 79 present query |
| 64% / 59% / 24% | Shared box B0 / P+F / C6 | `results/countgdpp/p1_test_kaggle_t4_20261111_1430_posthoc_20261111/summary.json` | IoU ≥ 0.5, 39 ảnh |
| 34.6% / 32.7% / 21.3% | Box chỉ class khác B0 / P+F / C6 | như trên | Kiểm điểm nhãn trong box |
| −3.05 [−5.43, −0.96] | P+F − B0 ở cặp dễ nhầm | `evaluation/test_stratified_posthoc.py` | 27 ảnh |
| 13.88 / 13.32 / 18.01 | FSC-147 B0 / B2 / P+F | `reports/TRIEU_FSC147_KHAO_SAT_20261122.md` | 300 ảnh |
| +4.69 [+2.25, +7.50] | FSC-147 P+F − B2 | như trên | Bootstrap ghép cặp theo ảnh |
| 61.6% → 2.9% | Shared box dev với bước A | `reports/XY_CLIP_ASSIGN_DEV_KET_QUA_20261122.md` | Chỉ dev |
| 0.89 / 1.52 s | Thời gian B0 / B2 mỗi query trên T4 | `reports/PHAN_TICH_HAU_KIEM_TEST_20261111.md` | Trung bình, bỏ query đầu |
| 12.4 | Số vật trung bình mỗi present query test | `experiments/countgdpp/dev_test_v2/test/manifest.csv` | 978 vật / 79 query |

# Phụ lục C. Các quyết định D1–D12 và lý do

| # | Quyết định | Vì sao |
|---|---|---|
| D1 | Máy chuẩn T4 (lúc chốt là Colab T4; các lần chạy thật dùng Kaggle T4); tiêu chí tái lập = Kiểm A + Kiểm C; chỉ so trong cùng một lần chạy | T4 tự lặp lại được; khác GPU thì số lệch nhẹ |
| D2 | Mỗi nguồn box (kể cả C6) chọn lại ngưỡng S/F riêng trên dev | Ngưỡng cũ khớp trên điểm lượt 2 (cao hơn hẳn), dùng cho B0 thì C6 thiệt oan |
| D3 | dev 20 + test 40 ảnh | Vừa sức kiểm nhãn bằng người (khoảng 2,5–3 giờ) |
| D4 | Mỗi class 3–40 vật | Người kiểm đếm tay được |
| D5 | Cặp dễ nhầm xoay vòng qua siêu nhóm | Tập đa dạng, không bị một kiểu cặp chiếm hết |
| D6 | Không thêm absent loại dễ | 7/10 absent dễ đã trả 0 ở lượt 1, tốn công mà ít thông tin |
| D7 | Seed 331 | Cố định để ai chạy lại cũng ra cùng tập |
| D8 | Biến thể trên dev: B0, B2, P (lưới τ, M), T, P+T, F/S riêng từng nguồn, C6 | Đủ đối chứng để tách đóng góp từng bước |
| D9 | MAE dev nhỏ nhất, với MAE present ≤ B0 và FPR_absent ≤ B0 | Chặn kiểu thắng bằng cách hy sinh một loại query |
| D10 | Đưa vào repo file nhỏ (predictions, run_config); bỏ `.npz` và ảnh | Để kiểm độc lập được mà repo không quá nặng |
| D11 | GT giữ số điểm MUCCA; chỗ khác thì ghi chú và làm bảng độ nhạy | Không tự sửa GT theo ý người kiểm |
| D12 | Loại t37_1 khỏi chấm | MUCCA gán nhầm class (bút chì, không phải bút) |

Nguồn: `reports/KE_HOACH_TIEP_THEO_20261105.md` (D1–D10 chốt 05/11; D11, D12 chốt 11/11).
