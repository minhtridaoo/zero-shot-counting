# Gửi Trí — O0 và N đã chấm, 09/12/2026

**AI:** Codex soạn cho Triệu chuyển tiếp; chưa gửi tin hoặc push Git thay người dùng.

Đã chạy O0 một lần, khóa oracle từ 198 nhãn Triệu, chấm ZIP N đã có. Đọc [báo cáo đầy đủ](../reports/O0_N_V3_KET_QUA_20261209.md).

- P: 90/111 mẫu single_target, coverage 32/40; B2: 88/111, 33/40. PΔ và P-gate cùng 60/63, 24/40. P chưa cải thiện rõ việc chọn mẫu theo các thước đo mô tả này.
- N±−N0-img +1.02 [−0.12; +2.27]: FAIL chính. N±−N+ −0.93 [−1.97; −0.08]: PASS ablation âm. MAE N± 5.57, N0-img 4.55, C6 4.02, P+F 3.53. Không thay pipeline, không gọi cả họ N thành công.
- Oracle Q_ok 33/19 ảnh, Q_change chỉ 3/3 ảnh; hai file `experiments/n_negative/oracle_manifest_v3.json` và `ORACLE_LOCK.json` đã có. O1 chưa chạy, không mở rộng tập vì mẫu nhỏ.
- Đồng thuận 38/40, κ=0.8611; 40 nhãn Trí có tiếp xúc trước gán theo lời khai qua chat. Giữ nguyên nhãn và lời khai, không gọi phép này là mù.

Việc tiếp: rà báo cáo → Triệu tự commit/push gói → Trí ghim commit chứa oracle và chạy O1 theo runbook. Không chạy lại N; artifact GPU nguyên gốc vẫn nằm trong `results/countgdpp/n_negative_dev_kaggle_2xt4_20261207_0514_artifacts/private_n_artifacts.zip`.

Kết quả đánh giá, audit và lệnh thực tế nằm ở thư mục `_eval`. Hai thư mục shard được giải nén từ ZIP để chấm ở local, không cần commit trùng 247 file raw đã có trong ZIP. Trường `runs` của result.json dùng đường dẫn các shard sau giải nén, giữ nguyên theo evaluator.

Mọi số là dev tái sử dụng; chưa có kết quả O1 hoặc kiểm chứng dữ liệu mới. Báo cáo/slide chính không sửa.
