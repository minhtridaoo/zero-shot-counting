# Rà soát kết luận O1 và ưu tiên cho buổi báo cáo CS331

*Codex (AI) soạn ngày 13/12/2026 để Trí và Triệu rà. Bản nhận xét riêng, chưa sửa báo cáo hoặc slide. Nguồn GitHub tại [main b05918a](https://github.com/minhtridaoo/zero-shot-counting/tree/b05918aafaca2dfb1a0a69949ca9baa98f4b3206). Chỉ đối chiếu kết quả đã lưu, không chạy mô hình, evaluator, bootstrap hoặc test.*

## 1. Quyết định đề xuất

**Chốt phần thực nghiệm bản 3 cho đợt báo cáo này.** Thầy yêu cầu rút gọn phần trình bày. Lý do khoa học để tạm dừng là phép thử tiếp theo cần trả lời được câu hỏi mà dữ liệu hiện tại còn thiếu sức phân biệt.

- Nếu muốn **thay pipeline**, N± đã trượt cả tiêu chí chính và tiêu chí thực dụng. Chọn biến thể mới sau nhiều lượt xem cùng 20 ảnh dev sẽ cần dữ liệu độc lập để xác nhận. Không dùng lại test.
- Nếu muốn **biết sửa mẫu có giúp hay không**, chỉ 3 câu trong thiết kế O1 thực sự đổi mẫu. Đổi ngưỡng hay chạy thêm seed trên ba ảnh không tạo ra quan sát độc lập mới. Việc thử k khác có thể đáng nghiên cứu, nhưng sẽ trả lời câu hỏi khác.
- Nếu muốn **giải thích cơ chế lượt hai**, O1 chưa đo trực tiếp tác động lên điểm chữ, điểm mẫu hoặc chất lượng định vị. Đây vẫn là câu hỏi nghiên cứu hợp lệ. Có thể tiếp tục khi có giả thuyết phân biệt được các nguyên nhân, đối chứng, dữ liệu phù hợp và tiêu chí chốt trước. Nếu lịch lùi, ưu tiên chuẩn bị thiết kế đó trước khi dùng GPU.

## 2. Đối chiếu kết luận của Trí

Mốc dòng theo [báo cáo O1](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/reports/O1_KET_QUA_VA_KET_LUAN_O_N_20261213.md), đối chiếu [bản 3, đặc biệt §5.2, §7 và §10](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/reports/HUONG_THU_N_NEGATIVE_V3_20261205.md) và [báo cáo O0/N](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/reports/O0_N_V3_KET_QUA_20261209.md).

| Vị trí | Đánh giá và đề nghị |
|---|---|
| Dòng 17, 21–25 và 37–38 | Ba phép so sánh và CI khớp kết quả đã lưu. Chỉ O-top1 và O-true dùng k=1. B0 không dùng mẫu. Ở 30 câu cùng mẫu, runner tái sử dụng đầu ra nên 30 lần bằng nhau là hệ quả thiết kế. |
| Dòng 37 | Giữ cách đọc thận trọng. Δ_select đạt ngưỡng điểm −0,30 nhưng CI chứa 0. Trường `reading` đã có câu cảnh báo “tín hiệu chưa chắc” ở cuối. Bỏ nhận xét rằng evaluator nói quá nếu chỉ trích nửa đầu. |
| Dòng 39–43 và 61 | Sửa “hai quan sát độc lập” thành “hai phân tích nhất quán trên cùng dev”. Gỡ kết luận đã xác định nguyên nhân chính. O1 thử top-5, k=1, không tên âm. P có thể dùng đến ba mẫu. So sánh O-true với B0 đồng thời thay điều kiện đầu vào và lượt xử lý, nên không tách riêng cơ chế gây lỗi. |
| Dòng 49 | Nêu cả độ phủ và chất lượng. P đạt 90/111 mẫu nhưng phủ 32/40 câu, B2 đạt 88/111 và phủ 33/40. 81% chỉ tính mẫu được P chọn ở câu có mặt, không đo độ chính xác của CLIP hay tỷ lệ câu P đếm đúng. Nguồn đạt 33/40, hoặc 33/37 nếu đã có ứng viên. |
| Dòng 52–57 | Giữ kết luận N± trượt mục tiêu chính và thực dụng. Bổ sung N+ − N0-img = +1,95 [0,40 đến 3,75]. Mẫu âm giảm 0,93 MAE so với N+, bù được một phần mức tăng này. N0-img − N0-rand = −1,15 [−2,93 đến +0,60], chưa xác nhận lợi thế tên cùng ảnh. N0-img còn nhận tên các câu khác cùng ảnh. |
| Dòng 57 | Giới hạn “P+F tốt nhất” ở bảng dev 60 câu. Trên test đóng băng, C6 đạt 4,63 và P+F 5,82. CI của C6 − P+F chứa 0. Giữ P+F là cấu hình chính đã chốt. Không so trực tiếp MAE của O1 trên 33 câu có mặt với MAE N trên cả 60 câu. |
| Dòng 10 | Sửa số VRAM. 1.515,6 MiB là số cuối trong run_config. Mỗi lần predict đặt lại bộ đo đỉnh. Đỉnh lớn nhất được ghi trong prediction là 1.623,8 MiB ở d04_2. Có thể bỏ chi tiết này khỏi phần trình bày. |

### Vì sao mức +2,88 không đo tác dụng của việc đổi mẫu

Đây là phép cộng kiểm tra sau khi có kết quả, không phải tiêu chí mới. Từ [số đếm O1](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/results/countgdpp/n_negative_o1_dev_kaggle_t4_20261213_2300_eval/result.json) và [manifest oracle](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/experiments/n_negative/oracle_manifest_v3.json), mỗi ô dưới đây là **tổng sai số tuyệt đối**.

| Tập | B0 | O-top1 | O-true |
|---|---:|---:|---:|
| 3 câu đổi mẫu | 33 | 37 | 33 |
| 30 câu giữ mẫu | 157 | 252 | 252 |
| 33 câu đủ điều kiện | 190 | 289 | 285 |

- **Thay mẫu** làm tổng lỗi giảm 4 trên 3 câu, tức −1,33 MAE, CI 95% [−9 đến +5]. Lỗi của people giảm 9, rulers không đổi, forks tăng 5. Trên 33 câu, mức chênh chỉ còn −0,12.
- **Dùng lượt hai với mẫu người xác nhận** làm tổng lỗi tăng 95 trên 33 câu, tức +2,88 MAE, CI 95% [+0,66 đến +5,58]. Cả 95 đơn vị tăng ròng nằm ở 30 câu có top-1 vốn đã đạt nhãn. Ba câu đổi mẫu có chênh lệch ròng bằng 0 so với B0, dù từng câu có thể khác.
- O0 cũng ghi nhận P so với B0 tăng lỗi trung bình 2,64 ở 28 câu toàn mẫu đạt nhãn, và 7,11 ở 9 câu có mẫu không đạt. Hai nhóm khác nhau về độ khó. Có thể đồng thời tồn tại vấn đề chọn mẫu và vấn đề sử dụng mẫu. Kết luận vững nhất là mẫu đạt tiêu chí một vật đúng lớp **chưa đủ** để lượt hai vượt B0 trong thiết lập này.

## 3. Rút gọn theo bản PDF 50 trang ngày 02/12

Đề xuất **10 trang chính kể cả bìa** nếu chưa biết thời lượng. Đây là đề xuất của người rà, không phải số trang giảng viên quy định. Bản PDF có 38 trang đến hỏi đáp, trang 39 dành cho demo và 40–50 là phần dự phòng. Giữ bản đầy đủ riêng để tra cứu.

| Trang rút gọn | Trang PDF nguồn | Một ý cần giữ |
|---|---|---|
| 1 | 1 | Tên đề tài và nhóm. |
| 2 | 8, 10 | Mở bằng cùng ảnh đĩa–bát. B2 đếm 36 ở cả hai câu trong khi nhãn là 16 và 3. Nêu luôn yêu cầu vật vắng mặt. |
| 3 | 12, 15–17 | Phân biệt một lượt và hai lượt. Dùng một hình minh họa rủi ro chọn nhầm mẫu. |
| 4 | 19, 20, 22–23 | Một sơ đồ chỉ vị trí P kiểm mẫu và F lọc khung. Tách nhánh C6 bỏ lượt hai. Nêu điểm khác biệt trong một câu. |
| 5 | 25, 28 | MUCCA, dev 20 ảnh, test 40 ảnh/119 câu. Khóa cấu hình trước khi chấm test một lần. |
| 6 | 27, 29 | Giải thích MAE và báo nhầm vật vắng, trình bày bảng test. P+F 5,82 so với B0 7,71, chênh −1,88 [−3,66 đến −0,44]. Giữ B2 9,61 và C6 4,63. |
| 7 | 30, 31 | F giảm thừa nhưng tăng thiếu. B2+F 5,70 so với P+F 5,82 chưa cho thấy P giúp thêm. Tỷ lệ khung dùng chung B0 64%, P+F 59% cho thấy X/Y còn khó. |
| 8 | 32, 50 | Phạm vi hiệu quả. Cặp dễ nhầm có lợi hơn, 13 ảnh cặp khác hẳn chưa rõ. Trên FSC-147, P+F kém B2 4,69 MAE. |
| 9 | 21 hoặc 39, 49 | Chọn một minh họa trước/sau hoặc demo ngắn, không lặp cả hai. |
| 10 | 35–38 | Kết luận và hỏi đáp. Có thể nói một câu về O1 nếu cần trả lời vì sao P chưa giúp thêm. |

**Phần dự phòng** chỉ cần sẵn hai trang về kết quả mới nếu được hỏi, một trang O0/O1 tách hai phép so sánh và một trang N so N0-img/N+. PΔ có thể nói kèm O0. Không thêm cả quá trình vào bài chính.

**Hai chỗ cũ cần cập nhật nếu còn dùng.** Trang 30 nên đổi “mẫu nào cũng qua” thành quan sát rằng P và B2 có cùng bộ mẫu ở 108/120 câu, chưa chứng minh ngưỡng là nguyên nhân chính. Trang 37 đang liệt kê negative prompting và phân xử khung tranh chấp như việc tương lai, trong khi cả hai đã có kết quả dev. Không cần giữ riêng trang này. Bản nháp O1 dùng “sau buổi bảo vệ” nên đổi thành “trong phân tích bổ sung trên dev” nếu nhóm chưa bảo vệ.

Nguồn đối chiếu bổ sung gồm [kết quả test đã khóa](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/reports/KET_QUA_TEST_CUOI_20261111.md), [phân xử khung tranh chấp](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/reports/XY_TRANH_CHAP_DEV_KET_QUA_20261203.md), [runner O1](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/experiments/n_negative/run_oracle_o1.py#L73-L93) và [cách ghi bộ nhớ](https://github.com/minhtridaoo/zero-shot-counting/blob/b05918a/experiments/n_negative/model_io.py#L67-L77).
