# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202603682
- **Họ và tên:** Hà Huy Thái
- **Lớp (L3/L4):** L4

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Không. Một số khung đông người có thể vượt 33,3 ms dù trung bình thấp hơn. |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Hạng cao ở vòng hở do vận tốc ngắn hạn dễ ngoại suy. Hạng thấp ở vòng kín vì không thấy vật cản để phanh. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Xe sau vẫn đi theo log nên có thể đâm đuôi giả khi robot phanh sớm. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Chưa đủ. Cận trên 95% xấp xỉ 3/30 = 10%, cao hơn 1%. |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | ADE có thể tăng vì DAgger học cả thao tác phục hồi khi lệch khỏi quỹ đạo mẫu. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Trường còn thiếu trong thẻ kê khai lỗi (`incomplete_manifest`): `code_commit` — hậu quả nếu thiếu trường này: Không xác định được phiên bản mã nguồn để tái lập lần chạy.
- Độ trễ trung bình của `det-v2` = 27,126 ms, nhưng tỷ lệ rớt khung thời gian thực `v2_frame_drop_rate` = 14% (42/300 khung vượt 33,3 ms).
- Lát cắt bị suy giảm trên `det-v2`: `day_occluded` (mức thay đổi Recall = −7,9 điểm phần trăm, từ 75,9% xuống 68,0%).

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

| Hạng | Vòng hở | ADE (m) | Vòng kín | Điểm |
|---:|---|---:|---|---:|
| 1 | EgoMLP | 0,0321 | PercMLP_plus | 0,9720 |
| 2 | ConstVel | 0,2604 | SafeRule | 0,9000 |
| 3 | SafeRule | 0,4169 | PercMLP | 0,1800 |
| 4 | PercMLP_plus | 0,5613 | EgoMLP | 0,0247 |
| 5 | PercMLP | 0,7941 | ConstVel | 0,0000 |

- Spearman = −0,60. `EgoMLP` ngoại suy từ vận tốc gần đây nên bám sát log ngắn hạn nhưng bỏ qua vật cản. Khi tự lái, `PercMLP` gặp nhiều ca cắt ngang sát hiếm trong dữ liệu học bắt chước (lệch phân phối trạng thái). Xem [biểu đồ CP2](../results/fig_cp2_open_vs_closed.png).

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Số va chạm đuôi giả được loại bỏ khi chuyển từ `replay` sang `reactive`: 60 lượt.
- Độ bao phủ miền vận hành của 90 đoạn log tự nhiên: 9 / 20 ô (`coverage_ratio` = 0,45).
- Tỷ lệ ô va chạm trên lưới cắt ngang 30 biến thể: `PercMLP` = 100% (30/30) so với `PercMLP_plus` = 0% (0/30) (`results/fig_cp3_cutin_grid.png`).

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95 % trên 60 kịch bản ghép cặp: `v1` = [73,89%, 91,90%], `v2_monolith` = [6,91%, 24,17%], `v2_staged_patch` = [91,14%, 99,71%]. Khoảng **Scene-Cluster Bootstrap 95 %** của `v2_staged_patch` = [95%, 100%]. Số cặp bất đồng (`discordant_pairs`) = 10 (9 chỉ bản vá đạt, 1 chỉ v1 đạt).
- Cận trên xác suất va chạm khi 0/30 lượt lỗi (`rule_of_three_upper_bound`) = 9,50% ở mức tin cậy 95%.
- Kết quả **Oracle Substitution** trên dữ liệu MSHV của bạn: nút thắt số 1 là khối `planner` (mức tăng thành công +81,67 điểm phần trăm, từ 13,33% lên 95%).
- Tham số **lá chắn an toàn (`tune_safety_shield`)** bọc `PercMLP`: `shield_ttc_s` = 1,1 s, `shield_brake` = 1,6 m/s² → tỷ lệ va chạm trên 36 kịch bản kiểm tra tách riêng (*held-out*) giảm xuống 0% (0/36) (điểm vòng kín = 0,9944).
- **Quyết định cuối cùng của Cổng phát hành 6 quy tắc (`results/release_sheet.json`):**
  - `v2_monolith`: quyết định = `ROLLBACK`, các quy tắc bị chặn = R2, R3, R4, R5, R6 (va chạm 100% ô, vượt ngưỡng khẩn cấp 40%).
  - `v2_dagger_only`: quyết định = `HOLD`, các quy tắc bị chặn = R2, R3 (rớt 14% khung, Recall giảm 7,9 điểm phần trăm).
  - `v2_staged_patch`: quyết định = `PROMOTE`, các quy tắc bị chặn = không có.
  - Phương án được chọn triển khai `selected_candidate` = `v2_staged_patch` (`action` = `PROMOTE`).
- Ở 0 / 100 / 200 ms, tỷ lệ thành công lần lượt là `v1` 85% / 85% / 85%, `v2_unpatched_det` 95% / 95% / 95%, `v2_patched` 98,33% / 98,33% / 98,33%. Cả ba đường đều phẳng trong dải thử. Với cùng `PercMLP_plus`, thay cấu hình trễ nhận diện và bỏ sót làm tỷ lệ thành công tăng 3,33 điểm phần trăm. R6 chỉ kiểm tra ở 200 ms.
- **Bốn lỗi đã sửa**
  - B1 – `replay.realtime_drop_rate` xét từng khung. So ngưỡng trên trung bình sẽ bỏ sót 42 khung trễ.
  - B2 – `open_vs_closed.closed_loop_score` cho 0 điểm khi va chạm. Chỉ trừ 0,25 sẽ nâng sai điểm lái.
  - B3 – `diagnosis.rule_of_three_upper_bound` tính cận trên 9,50%. Trả về 0 sẽ đánh giá thấp rủi ro.
  - B4 – `release_gate.stress_degradation_drop` lấy tỷ lệ tại 0 ms trừ tỷ lệ tại 200 ms. Đảo thứ tự sẽ đổi dấu mức suy giảm.

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

**Đối chiếu 5 dự đoán**

| # | Kết luận | Bằng chứng và giải thích |
|---|---|---|
| 1 | Đúng | Trung bình 27,126 ms vẫn có 42/300 khung vượt 33,3 ms. |
| 2 | Đúng | `EgoMLP` từ hạng 1 xuống hạng 4, va chạm 58/60 lượt vì chỉ dựa vào vận tốc. |
| 3 | Đúng | Khi xe sau biết giảm tốc, số va chạm đuôi của `SafeRule` giảm từ 60 xuống 0. |
| 4 | Đúng | Với 0/30 lượt lỗi độc lập, cận trên 95% là 9,50% (xấp xỉ 3/30), vẫn cao hơn 1%. |
| 5 | Lệch | ADE giảm từ 0,7941 xuống 0,5613 m. Học thêm cách phục hồi vẫn có thể giúp bám log tốt hơn. Sai số giảm ở cả ba mốc, nhiều nhất tại 3 s (1,2194 xuống 0,8593 m). |

- **Phản ứng và giới hạn phanh.** Khi robot phanh sớm, xe sau trong replay vẫn giữ tốc độ cũ nên có thể đâm đuôi và khiến `SafeRule` bị loại nhầm. `PercMLP` học từ log ít phanh gấp nên chỉ giảm tốc tối đa 0,68 m/s². Quãng dừng dài khiến robot va chạm 47/60 lượt.
- **Độ phủ và cặp bất đồng.** 90 đoạn log tập trung vào 9 ô, bỏ trống hai dải khoảng hở nhỏ nhất và dải tốc độ cao nhất. Trong 10 cặp đổi kết quả, bản vá cứu 9 ca nhưng mất 1 ca v1 từng đạt. Mức tăng ròng 8/60 (13,33 điểm phần trăm) che khuất ca suy giảm cần xem lại.
- **Lần phát hành tới.** Thu thêm `day_occluded`, kiểm tra lại `night_rain` và mô phỏng 11 ô trống. Chạy bản vá song song với v1 ở chế độ bóng, chỉ v1 điều khiển robot. Ghi lệnh phanh, TTC, độ trễ và khung rớt theo cùng dấu thời gian, ưu tiên xem ca chỉ v1 đạt. Thử trễ trên 200 ms khi thời gian phản ứng và phanh tiến gần TTC, rồi đánh giá lại R1–R6.
