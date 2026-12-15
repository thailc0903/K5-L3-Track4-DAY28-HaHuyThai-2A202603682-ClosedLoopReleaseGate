# Lab Day 28 · Phần mở rộng

Hà Huy Thái · 2A202603682 · L4

## ST1 · Bootstrap theo lượt và theo cảnh

Trên 60 kịch bản CP4, mỗi lần lấy mẫu có hoàn lại 60 lượt riêng lẻ hoặc 15 cảnh, giữ cả 4 lượt của mỗi cảnh được chọn. Mỗi phương pháp lặp 5.000 lần (seed 13). Khoảng 95% lấy từ phân vị 2,5% và 97,5% của tỷ lệ thành công.

| Cấu hình | Đạt | Theo lượt | Theo cảnh | Độ rộng theo lượt → theo cảnh (điểm %) |
|---|---:|---|---|---:|
| v1 | 51/60 | 75,00–93,33% | 71,67–95,00% | 18,33 → 23,33 |
| v2_monolith | 8/60 | 5,00–21,67% | 5,00–25,00% | 16,67 → 20,00 |
| v2_staged_patch | 59/60 | 95,00–100% | 95,00–100% | 5,00 → 5,00 |

Giữ nguyên các lượt cùng cảnh làm khoảng của v1 rộng thêm 5 điểm phần trăm và của v2_monolith rộng thêm 3,33 điểm. Lấy mẫu riêng lẻ có thể đánh giá thấp bất định khi các lượt tương quan. Bản vá chỉ trượt một lượt nên hai cách cho cùng hai phân vị.

## ST2 · Tìm biên va chạm của PercMLP_plus

Miền thử gồm vận tốc 1,55–1,95 m/s, khoảng hở 1,85–3,35 m và trễ thêm 0–0,8 s. Xe sau phản ứng, vật cản cắt ngang lúc 2 s với vận tốc 0,05 m/s. Một lượt nguy hiểm nếu va chạm hoặc TTC nhỏ nhất dưới 0,4 s.

**Tiêu chí tốc độ.** Đếm số lần gọi `run_episode` đến cặp đầu tiên cùng vận tốc và trễ, khoảng hở nhỏ gây va chạm, khoảng hở lớn tránh được. Hai đầu cách nhau tối đa một bước lưới (1,5/14 ≈ 0,107143 m). Mỗi phương pháp được tìm biên cục bộ ở bất kỳ lát nào trong miền. Không dùng thời gian chạy hay số lượt đến lỗi đầu tiên để tính tốc độ tìm biên.

**Thiết kế.** Seed 28, tổng 120 lượt. Chuyển từ ba nhóm 40 lượt sang 15 lượt CEM, 15 lượt Monte Carlo đều và 90 lượt lưới đều 2 × 15 × 3 để tăng độ phân giải khoảng hở. CEM chọn 2 trong 4 mẫu đầu theo va chạm, TTC thấp và tốc độ áp sát. Từ phân phối cập nhật, lấy chung vận tốc và trễ cho hai phép thử quanh nghiệm dự báo của khoảng hở nhỏ nhất bằng 0. Khi kẹp được biên, dùng số lượt còn lại để chia đôi.

| Phương pháp | Nguy hiểm | Va chạm | Lượt nguy hiểm đầu | Lượt kẹp biên đầu |
|---|---:|---:|---:|---:|
| CEM + dự báo biên | 13/15 | 5/15 | 2 | 6 |
| Monte Carlo đều | 2/15 | 0/15 | 8 | Chưa tìm thấy |
| Lưới đều xáo thứ tự | 24/90 | 11/90 | 3 | 32 |

- **Tốc độ tìm biên đạt 32/6 = 5,33 lần ở seed 28.** CEM kẹp biên tại 1,93243 m/s và trễ 0,66709 s, lưới tại 1,95 m/s và 0,8 s. Cả hai dùng cùng tiêu chí dừng sớm. Khi xáo lại 90 kết quả lưới 1.000 lần, trung vị là 47 lượt, 776 lần đạt tỷ số ≥ 5. Chỉ thay thứ tự lưới, chưa kiểm tra độ ổn định trên nhiều seed CEM.
- **Biên CEM.** Cặp đầu là 1,86011–1,96725 m. Sau 9 lần chia đôi, robot va chạm tại 1,905308 m và tránh được tại 1,905517 m. TTC ở đầu sau chỉ 0,001 s nên vẫn nguy hiểm.
- **Trễ và mức nguy hiểm.** Lưới có 0/30, 0/30 và 11/30 va chạm ở 0, 0,4 và 0,8 s. Mẫu có tốc độ áp sát lúc va chạm cao nhất (1,238 m/s) thuộc lưới tại (1,55 m/s, 1,85 m, 0,8 s). Tỷ lệ tìm ca nguy hiểm của CEM gấp 6,5 lần Monte Carlo. Các mẫu tập trung sát biên nên tỷ lệ này không ước lượng rủi ro vận hành.

## Chạy lại từ thư mục gốc

```powershell
.venv\Scripts\python -m stretch.cluster_bootstrap
.venv\Scripts\python -m stretch.cem_hunter
```
