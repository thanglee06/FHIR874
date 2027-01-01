# FHIR874 • Kiểm thử tuần 4

Lê Quang Thắng · 24110134 · 11 giờ theo nhật ký cá nhân.

Phiên 01/01/2027 dùng mã week3 tại 201393c, AWS Learner Lab us-east-1, tài khoản 641224299746. Stack ehr874-w3 được tạo lại sau khi xác nhận DELETE_COMPLETE. Chỉ sử dụng dữ liệu giả lập Synthea.

1. Đối chiếu 7 Patient và 21 Encounter, xác thực, các lỗi API và audit log.
2. Thử Denied bằng HTTP 401. Kiểm tra chuyển trạng thái bốn cảnh báo còn lại bằng SetAlarmState, không tạo sự cố thật. Đọc lịch sử từng cảnh báo và đợi CloudWatch tự đánh giá lại.
3. Thu hồi stack, chứng chỉ thử nghiệm và kiểm tra chi phí.

ChatGPT-Codex hỗ trợ trực tiếp viết mã, thao tác CloudShell, kiểm thử, quản lý minh chứng và soạn tài liệu. Mỗi kết quả AWS cần đi kèm minh chứng của phiên này.
