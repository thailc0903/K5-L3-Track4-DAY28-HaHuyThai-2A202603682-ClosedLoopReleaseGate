# Phản tư và khai báo sử dụng AI · Lab Day 28 (Buổi 13)

## 1. Khai báo sử dụng công cụ AI

- **Công cụ** — OpenAI Codex.
- **Mục đích** — Tra cứu, giải thích yêu cầu, thiết lập môi trường, gợi ý 5 dự đoán, hỗ trợ viết và sửa mã CP1–CP5 (kể cả thử thách mở), ST1 và ST2, chạy kiểm thử, tổng hợp số liệu và soạn báo cáo.

## 2. Kiểm chứng độc lập

- Từ số đếm 42 khung trễ trên 300 khung, tôi tự tính 42/300 × 100 = 14%. Kết quả khớp với `v2_frame_drop_rate = 0.14` trong [CP1](../results/cp1_replay.json). Tỷ lệ này vượt ngưỡng R2 là 2%, dù độ trễ trung bình chỉ 27,126 ms.
- AI gợi ý ADE có thể tăng sau DAgger. [Kết quả CP2](../results/cp2_open_vs_closed.json) cho thấy ADE giảm từ 0,7941 xuống 0,5613 m. Dự đoán ban đầu được giữ nguyên để đối chiếu.
