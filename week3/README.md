# FHIR874 — Week 3 (25/12/2026)

Lê Quang Thắng — 24110134 — cá nhân. Chủ đề: tích hợp, bảo mật, giám sát và IaC.

## Milestone 1 — thiết kế và thử nghiệm cục bộ
- Mở rộng bộ Synthea từ 3 lên 7 Patient và từ 9 lên 21 Encounter (3 lượt/người), dùng lệnh `java -jar synthea.jar -p 6 -s 874 -r 20260101 --exporter.fhir.transaction_bundle true`. Synthea sinh 6 sống và 1 đã mất; trích xuất chỉ dữ liệu tổng hợp.
- Bảo vệ giao diện/API bằng HTTP Basic Auth, mật khẩu ngẫu nhiên lưu Secrets Manager; HTTPS ở ALB với ACM nhập chứng chỉ thử nghiệm, HTTP chuyển hướng HTTPS. Health check không yêu cầu auth.
- Audit JSON: thời gian UTC, request ID, actor, action, route, status, latency; không ghi mật khẩu, nội dung hoặc query bệnh nhân. CloudTrail quản trị AWS lưu S3; CloudWatch Logs ghi ứng dụng.
- Dashboard ECS/RDS/ALB/401; alarms CPU, lỗi 5xx, unhealthy target, từ chối truy cập. Không tạo IAM role/user; LabRole có sẵn.
- Kết quả local: 7 Patient, 21 Encounter đúng liên kết; 6 HTTP 401; 3 HTTP 400; 2 truy vấn rỗng. Đây là local, chưa phải bằng chứng AWS.

## Triển khai
Vào AWS Learner Lab 197937, us-east-1, CloudShell, giải nén deploy3.zip. Chạy `bash deploy3.sh`, sau đó `bash verify3.sh` và `bash cleanup3.sh` sau khi lưu minh chứng. Dùng đúng tài khoản lab; quyền truy cập IP /32 từ CloudShell. Chứng chỉ tự ký phải được xác minh bằng cert.pem; không dùng cho hồ sơ thật. Không commit bí mật hay private key.

AI: ChatGPT/Codex hỗ trợ mã, IaC, kiểm thử và tài liệu; cần tự giải thích cấu hình khi vấn đáp. Các kết quả AWS sẽ được ghi ở milestone thực nghiệm tiếp theo.
