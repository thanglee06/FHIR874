# Week 3 — Minh chứng theo milestone

Mục lục đối chiếu các ảnh gốc đã có trong repository với từng mốc công việc. Hai ảnh được chụp trong cùng phiên kiểm thử AWS ngày 25/12/2026. Bản mục lục được bổ sung sau để dễ kiểm tra; không phải minh chứng chụp ở các ngày khác nhau.

| Milestone | Minh chứng thực tế | Mã nguồn / kiểm thử |
| --- | --- | --- |
| 1. Integration | [Kiểm thử AWS](verify.jpg): Patient, Encounter, liên kết dữ liệu | [test3.py](../../week3/test3.py), [data.json](../../week3/data.json), [local test](../../week3/local-test.txt) |
| 2. Auth / HTTPS | [Kiểm thử AWS](verify.jpg): chuyển hướng HTTPS và xác thực | [viewer.py](../../week3/viewer.py), [test3.py](../../week3/test3.py) |
| 3. Audit Log | [Audit ứng dụng](verify.jpg); [CloudTrail và S3](monitor.jpg) | [viewer.py](../../week3/viewer.py), [full3.json](../../week3/full3.json) |
| 4. CloudWatch | [Trạng thái dịch vụ và alarms](monitor.jpg); [dashboard và audit](verify.jpg) | [week3.py](../../week3/week3.py), [verify3.sh](../../week3/verify3.sh) |
| 5. Automation / IaC | [Kiểm thử sau triển khai](verify.jpg), [trạng thái tài nguyên](monitor.jpg) | [base3.json](../../week3/base3.json), [full3.json](../../week3/full3.json), [deploy3.sh](../../week3/deploy3.sh), [cleanup3.sh](../../week3/cleanup3.sh) |

## Commit thực tế (giờ Việt Nam)

- 25/12/2026 13:37:34 — [7f604ca: mã nguồn và IaC](https://github.com/thanglee06/FHIR874/commit/7f604ca7e34f0b2b629d1a797f5ac42b73f2af7b).
- 25/12/2026 13:54:38 — [6657f94: minh chứng tổng hợp](https://github.com/thanglee06/FHIR874/commit/6657f94fcceec1e857dbece05244afd9ff3f98ee).
- 25/12/2026 13:56:46 — [3410e033: hai ảnh JPEG gốc](https://github.com/thanglee06/FHIR874/commit/3410e03372f91bc11396020c946479db26baeddf).

Lịch sử commit được giữ nguyên. Các commit trước chưa phân bổ qua nhiều ngày. Các alarm đã được quan sát, chưa kiểm thử chủ động chuyển ALARM. Tuần 4 cần commit và lưu ảnh ngay sau mỗi milestone thực tế.
