# FHIR874 · Đối chiếu tuần 4

Lê Quang Thắng · 24110134 · 11 giờ · AWS Learner Lab us-east-1

## Chi phí sau thu hồi

Ngày 02/01/2027, [Learner Lab](07-budget.html) hiển thị **0,10 USD / 50 USD** cho toàn tài khoản, bằng mức trước khi chạy. Chênh lệch hiển thị là 0,00 USD. [Cost Explorer](cost.jpg) trả về 0 USD theo thẻ Project=FHIR874 ở lần đo trước, còn đánh dấu Estimated. Chưa có đủ dữ liệu để xác định riêng chi phí cuối của tuần 4 hoặc kết luận phiên chạy miễn phí. Mức 3 USD là giới hạn được duyệt cho tuần 4.

Từ lúc bắt đầu tạo stack lúc 19:27:57 đến khi xóa xong lúc 19:52:12 ngày 01/01 là **24 phút 15 giây**. Đây là khoảng tồn tại của stack. Từng dịch vụ có thời gian hoạt động và cách tính phí riêng. Dùng một task Fargate (1 vCPU, 4 GB), RDS db.t3.micro Single-AZ 20 GB, thu hồi ngay sau kiểm thử. Cấu hình này hạn chế dự phòng và chỉ dùng cho lab. [Xác nhận DELETE_COMPLETE](cleanup.jpg).

## Nhật ký GitHub đến bản báo cáo c074945

Giờ Việt Nam (UTC+7). Có 9 commit ngày 01/01 và 3 commit ngày 02/01 trước các phụ lục bổ sung. Công việc tập trung vào hai ngày liên tiếp, chưa trải đều cả tuần. Ngày bổ sung ảnh cũ khác ngày thu thập ảnh.

|Ngày|Giờ|Commit|Kết quả|
|---|---|---|---|
|01/01|19:29:20|[6daeb7a](https://github.com/thanglee06/FHIR874/commit/6daeb7a)|Bổ sung [ảnh tuần 1](../week1/)|
|01/01|19:31:16|[30702a7](https://github.com/thanglee06/FHIR874/commit/30702a7)|Bổ sung [ảnh tuần 2](../week2/)|
|01/01|19:35:33|[77ae8b7](https://github.com/thanglee06/FHIR874/commit/77ae8b7)|Hướng dẫn tuần 4|
|01/01|19:36:19|[7959e3a](https://github.com/thanglee06/FHIR874/commit/7959e3a)|Mã kiểm thử và kết quả cục bộ|
|01/01|19:39:16|[f94e449](https://github.com/thanglee06/FHIR874/commit/f94e449)|[Hạ tầng](foundation.jpg) và [trạng thái ban đầu](baseline.jpg)|
|01/01|19:40:43|[aeb7528](https://github.com/thanglee06/FHIR874/commit/aeb7528)|[Kiểm thử E2E](e2e.jpg) và [dịch vụ](services.jpg)|
|01/01|19:42:42|[c2acc1e](https://github.com/thanglee06/FHIR874/commit/c2acc1e)|[Audit](audit.jpg) và [metric 401](metric.jpg)|
|01/01|19:44:23|[6e25033](https://github.com/thanglee06/FHIR874/commit/6e25033)|[ALARM](alarm.jpg) và [lịch sử](state.jpg)|
|01/01|19:45:56|[8b94b18](https://github.com/thanglee06/FHIR874/commit/8b94b18)|[Phục hồi](recovery.jpg) và [chi phí ước tính](cost.jpg)|
|02/01|00:37:07|[c5dd9b0](https://github.com/thanglee06/FHIR874/commit/c5dd9b0)|[Xác minh thu hồi](cleanup.jpg)|
|02/01|00:40:50|[7d716b2](https://github.com/thanglee06/FHIR874/commit/7d716b2)|Bổ sung 11 ảnh JPEG gốc|
|02/01|01:06:03|[c074945](https://github.com/thanglee06/FHIR874/commit/c074945)|[Báo cáo](../../week4/24110134_BaoCao_Tuan4.pdf) và [video](../../week4/24110134_Demo_FHIR874_Tuan4.mp4)|

Ảnh ngân sách bổ sung ngày 02/01 tại [4cc5355](https://github.com/thanglee06/FHIR874/commit/4cc5355). Tải tệp HTML về để xem ảnh nhúng. ChatGPT-Codex hỗ trợ trực tiếp kiểm tra ngân sách, đối chiếu giờ commit, soạn và đăng phụ lục này.
