# FHIR 874 | Cloud Computing | Tuần 1 và 2

Lê Quang Thắng · 24110134 · GVHD Huỳnh Xuân Phụng

## Xem nhanh trên Windows

Giải nén rồi mở run.cmd bằng Python 3.12. Nếu trình duyệt mở trước khi máy chủ sẵn sàng, nhấn F5. Có thể chạy python viewer.py và mở http://127.0.0.1:8000. Nhập Xenia rồi chọn Xenia801 để xem 3 lượt khám. Xóa tên và tìm lại để xem cả 3 người. Dừng bằng Ctrl+C. Bản này đọc JSON cục bộ để ôn tập. Không dùng nó làm minh chứng AWS.

Mở cửa sổ lệnh thứ hai trong thư mục và chạy python test.py. Mỗi dòng PASS là kết quả một nhóm kiểm tra. Không dùng chế độ Python -O vì bộ kiểm tra sử dụng assert.

## Tái triển khai vào Learner Lab

1. Vào AWS Academy Learner Lab 197937, Start Lab, chờ đèn xanh, chọn AWS. Kiểm tra tài khoản 641224299746, vùng us-east-1, ngân sách còn đủ. Mở CloudShell. Terminal Vocareum có thể dùng vai trò runserver nên cần kiểm tra aws sts get-caller-identity.
2. Trên máy cá nhân, truy cập https://checkip.amazonaws.com để lấy IPv4 công khai của trình duyệt. Không lấy IP của CloudShell. Không thay bằng 0.0.0.0/0.
3. CloudShell → Actions → Upload file. Chọn deploy874.zip bên trong gói nộp. Chạy unzip -o deploy874.zip -d lab874 rồi cd lab874. Chỉ dùng deploy.sh từ đầu khi chưa có stack ehr874. Chạy bash deploy.sh DIA_CHI_IPV4 với địa chỉ quan sát được, không thêm /32. Tài nguyên tiêu hao ngân sách đến khi dọn xong.
4. Script tạo base.json rồi cập nhật full.json. base.json có cả nhóm tài nguyên nền và RDS, ALB dành cho tuần 2. full.json thêm định nghĩa task và dịch vụ. Không chạy lại riêng base.json khi ứng dụng đang hoạt động vì bước đó sẽ bỏ Service và Task. Xem Events trong CloudFormation nếu lệnh báo lỗi.
5. Sau khi cập nhật hoàn tất, đọc Host trong Outputs. Mở http://HOST/ trên máy có IP đã cấp quyền, thay HOST bằng tên DNS. Chạy python test.py http://HOST trong thư mục dự án trên máy cá nhân. Kiểm tra /health trả backend HAPI, /fhir/metadata báo FHIR R4, các kết quả Patient và Encounter đúng data.json.
6. Lấy ảnh CLI có ngày giờ, tài khoản và vùng bằng date -u, aws sts get-caller-identity --query Account và echo $AWS_REGION. Kiểm tra ECS → Services → Tasks và Logs, EC2 → Target Groups → Targets, RDS → Connectivity & security, S3 → Permissions. Không chụp mật khẩu hoặc mã truy cập.
7. Kết thúc thử nghiệm, chạy bash cleanup.sh trong thư mục lab874 của CloudShell. Script xóa bản sao week2/full.json và stack của đề tài, bao gồm RDS không tạo bản sao cuối. Chỉ dùng với dữ liệu mẫu có thể tái tạo. Chờ stack-delete-complete, kiểm tra không còn DB, ALB, dịch vụ, bucket rồi mới End Lab. Chi phí có thể cập nhật trễ.

## Cấu trúc

- base.py và build.py sinh hai mẫu CloudFormation bằng Python 3. Chạy python base.py > base.json và python build.py > full.json trong Bash hoặc PowerShell 7. Dùng lại full.json sau mọi thay đổi web. Chỉ đưa mã và dữ liệu tổng hợp vào mẫu. Không thêm khóa AWS hay mật khẩu.
- viewer.py dùng thư viện chuẩn. Trên ECS, FHIR_URL trỏ tới http://127.0.0.1:8080/fhir trong cùng task. Sau khi xác nhận phiên bản R4, ứng dụng PUT từng tài nguyên theo ID. Tác vụ mới sẽ ghi lại đúng bộ mẫu. Khi cả 12 lần ghi thành công, /health chuyển sang 200. HTTP 503 ban đầu có thể do ALB chưa có target hoặc web đang chờ HAPI. Xem log server và viewer nếu tình trạng này kéo dài.
- GET /fhir/Patient?name=Xenia tìm theo tiền tố. GET /fhir/Encounter?patient=Patient/effb6e6b-65f0-c8b1-3347-b3ac1282a07a trả ba lượt. Các đường dẫn chưa hỗ trợ bị chặn. Kết quả tối đa 30 dòng mỗi truy vấn, đủ cho tập thử.
- Synthea từ https://github.com/synthetichealth/synthea/releases/tag/master-branch-latest . Lệnh đã dùng với JDK 26 là java -jar synthea.jar -p 3 -s 874 -r 20260101 --exporter.fhir.transaction_bundle true. Tiếp đến python extract.py output/fhir. Bộ trích xuất chỉ giữ Patient và 3 Encounter cuối trong từng bundle, đặt lại tham chiếu nội bộ. Dùng data.json đi kèm để giữ nguyên dữ liệu vì bản Synthea mới có thể sinh kết quả khác.
- Cấu hình đối chiếu https://github.com/hapifhir/hapi-fhir-jpaserver-starter/blob/master/docker-compose.yml và https://hl7.org/fhir/R4/encounter.html .
- Ảnh đã chạy trong phiên lab có digest HAPI sha256:08afec00897a5813b165ff2e8b03ca075986493518bd7a279b9f7c0b89de152f và Python sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016. Tag có thể thay đổi ở phiên khác.

## Giới hạn

Môi trường demo HTTP theo IP /32, chưa có đăng nhập, chưa có TLS phía trình duyệt. Chỉ dùng dữ liệu giả lập. Không dùng cho bệnh án thật. CloudTrail ghi sự kiện quản trị AWS. Nhật ký ứng dụng hiện chỉ lưu đường dẫn, giờ và mã HTTP. Chưa có audit theo danh tính người dùng. Gói có ảnh chứa Account ID theo yêu cầu môn học, giữ trong phạm vi lớp. AI hỗ trợ mã, tài liệu, triển khai và kiểm thử.
