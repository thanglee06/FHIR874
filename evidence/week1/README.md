# Tuần 1 – Đối chiếu tiến độ và minh chứng

Bổ sung hồi cứu ngày 26/12/2026; không phải nhật ký Git được tạo trong tuần 1.

- Mốc báo cáo: 11/12/2026; số giờ theo worklog: 10.
- Commit công khai: [0f633c0](https://github.com/thanglee06/FHIR874/commit/0f633c06ab7bda0081168a113a9a4bad46698854), 18/12/2026 08:04:30 (UTC+7).

| Milestone | Nội dung | Mã nguồn/tài liệu | Minh chứng AWS |
|---|---|---|---|
| Thiết kế | FHIR R4, HAPI FHIR, ECS, RDS, ALB | [Sơ đồ](../../KienTruc.png), [README](../../README.md) | Sơ đồ kiến trúc |
| Hạ tầng nền | VPC, public/private subnets, route tables, security groups, LabRole | [base.py](../../base.py), [base.json](../../base.json) | [network.png](network.png) (17/12, 16:00) |
| Lưu trữ và quản lý | S3, Block Public Access, tags Project/Owner | [base.json](../../base.json) | [s3.png](s3.png), [tags.png](tags.png) (17/12, 16:01–16:02) |

Bổ sung ảnh gốc chụp ngày 17/12/2026. Hai ảnh s3.png và tags.png lần lượt khớp hình 2 và 3 trang 4 báo cáo tuần 1. network.png ghi lại lúc stack còn đang tạo. Ngày ảnh và commit đều sau mốc báo cáo tuần 1. Không dùng bản bổ sung này để khẳng định commit đã được phân bố đều trong tuần 1.

AI hỗ trợ tổng hợp và đối chiếu nhật ký, mã nguồn và minh chứng; không chạy lại AWS trong lần bổ sung này.

