# Tuần 2 – Đối chiếu tiến độ và minh chứng

Bổ sung hồi cứu ngày 26/12/2026; không phải nhật ký Git được tạo trong tuần 2.

- Mốc báo cáo: 18/12/2026; số giờ theo worklog: 10.
- Commit công khai: [f3f40dc](https://github.com/thanglee06/FHIR874/commit/f3f40dc385432c3b9cedc7e5ab34f779ac268672), 18/12/2026 08:09:51 (UTC+7).
- Môi trường triển khai ghi nhận trong báo cáo: AWS Learner Lab, us-east-1, ngày 17/12/2026.

| Milestone | Nội dung | Mã nguồn | Minh chứng gốc lưu trên máy |
|---|---|---|---|
| RDS và triển khai | RDS private, KMS, JDBC, ECS Fargate, ALB | [full.json](../../full.json), [build.py](../../build.py), [deploy.sh](../../deploy.sh) | rdssetup.png, rds.png, jdbc.png, ecs.png |
| Dữ liệu giả lập | 3 Patient, 9 Encounter từ Synthea | [extract.py](../../extract.py), [data.json](../../data.json) | aws.txt |
| Web và API | Tìm bệnh nhân, hiển thị lịch sử khám | [viewer.py](../../viewer.py), [index.html](../../index.html) | viewer.png, search.png, api.png |
| Kiểm thử tích hợp | Đối chiếu dữ liệu, kiểm tra đầu vào sai | [test.py](../../test.py) | aws.txt, stack.png |
| Thu hồi | Dọn tài nguyên thử nghiệm | [cleanup.sh](../../cleanup.sh) | cleanup.png |

## Kết quả được ghi nhận trong báo cáo tuần 2

- HAPI FHIR 9.0.0, FHIR 4.0.1; ECS 1/1 task; ALB Target Group healthy.
- 3 bệnh nhân, 9 lượt khám, 2 trường hợp tìm kiếm rỗng, 3 trường hợp đầu vào sai trả HTTP 400.
- Đây là bản tóm tắt minh chứng lịch sử, không phải lượt kiểm thử mới.

Ảnh và nhật ký AWS gốc lưu trong hồ sơ cục bộ ngày 17/12/2026; chưa đưa ảnh gốc lên GitHub trong bản bổ sung này. Commit tuần 2 tập trung vào ngày 18/12, do đó tiêu chí phân bổ commit đều chưa được đáp ứng trong lịch sử GitHub.

AI hỗ trợ tổng hợp và đối chiếu nhật ký, mã nguồn và minh chứng; không chạy lại AWS trong lần bổ sung này.
