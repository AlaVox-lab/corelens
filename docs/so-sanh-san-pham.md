# So sánh với các sản phẩm cùng loại

Tài liệu đặt Corelens cạnh các sản phẩm đang dùng để tiếp nhận và xử lý yêu cầu nội bộ, trong
nước và quốc tế, để chỉ ra dự án khác ở đâu và còn kém ở đâu (#277, góp ý buổi báo cáo 29/10/2026).

**Cách làm.** Thông tin lấy từ trang chính thức và tài liệu hướng dẫn của từng sản phẩm, mở ngày
01/11/2026; giấy phép của sản phẩm nguồn mở đọc từ tệp `LICENSE` trong kho mã của họ. Ô ghi
"không thấy" nghĩa là tài liệu đã đọc không nhắc tới — không có nghĩa là sản phẩm chắc chắn không
có; ô ghi "chưa kiểm" là chưa tìm được trang nguồn để xác nhận. Đường dẫn nguồn ở cuối tài liệu.

**Cập nhật 18/12/2026 theo `v2.0.1`:** phần nói về Corelens (cột Corelens của bảng ở mục 2, mục 3 và mục 4) được đối chiếu lại với bản `v2.0.1`, còn phần về các sản phẩm khác giữ nguyên như đã mở ngày 01/11/2026.

---

## 1. Ba nhóm sản phẩm

| Nhóm | Sản phẩm | Mô hình xử lý |
|---|---|---|
| **Bàn dịch vụ thương mại** (quốc tế) | Jira Service Management (Atlassian), ServiceNow | Phiếu yêu cầu đi qua nhóm hỗ trợ, đo hạn theo cam kết dịch vụ |
| **Bàn dịch vụ nguồn mở** (quốc tế) | Zammad, GLPI, osTicket | Như trên, tự cài được trên máy chủ riêng |
| **Phần mềm phê duyệt văn phòng** (Việt Nam) | Base Request (Base.vn), 1Office, MISA AMIS Quy trình | Đề xuất đi qua chuỗi người duyệt dựng sẵn cho từng loại đề xuất: tuần tự, song song, hay rẽ nhánh theo điều kiện |

Corelens đứng giữa hai mô hình: hồ sơ không đi theo một chuỗi người duyệt cố định, mà **điều
phối viên chọn phòng ban phù hợp cho từng hồ sơ** (gợi ý theo loại, chọn khác được); phòng sai
chuyên môn thì từ chối kèm lý do và hồ sơ được chuyển lại. Trong phòng, trưởng phòng xác duyệt
rồi giao người xử lý.

## 2. Bảng so sánh

| Tiêu chí | Jira Service Management | ServiceNow | Zammad | GLPI | osTicket | Base Request | 1Office | MISA AMIS Quy trình | **Corelens** |
|---|---|---|---|---|---|---|---|---|---|
| Giấy phép | Thương mại | Thương mại | AGPL-3.0 | GPL-3.0 | GPL-2.0 | Thương mại | Thương mại | Thương mại | **MIT**; riêng dịch vụ khai phá quy trình: **AGPL-3.0-or-later** |
| Tự cài trên máy chủ riêng | Có bản tự quản (Server, Data Center) | Không thấy | Có | Có | Có | Không thấy | Không thấy | Không thấy | **Có**, một lệnh Docker Compose |
| Hạn xử lý theo lịch làm việc | Có (lịch SLA) | Có | Có (lịch, ngày lễ) | Có (lịch gắn SLA) | Không thấy | Có hạn cho từng người duyệt | Không thấy | Có cảnh báo chậm tiến độ | **Có**: lịch, ngày lễ Việt Nam, hệ số theo mức ưu tiên |
| Tự leo thang khi quá hạn | Chưa kiểm | Báo người được giao và quản lý ở 75% hạn và khi quá hạn | Qua trigger | Có mức leo thang | Không thấy | Không thấy | Không thấy | Không thấy | **Có**, cạnh hệ thống trong quy trình |
| Định tuyến | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chuỗi người duyệt của nhóm đề xuất | Chuỗi duyệt của từng đối tượng | Chuỗi duyệt, rẽ nhánh theo điều kiện | **Điều phối viên chọn phòng cho từng hồ sơ**, phòng được từ chối |
| Quy trình nằm ở đâu | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Giao diện cấu hình nhóm đề xuất | Giao diện nút (node) | Trình thiết kế quy trình, hơn 500 mẫu | **Bảng dữ liệu** (trạng thái, cạnh, vai trò, ràng buộc), đọc được và kiểm thử được |
| Nhật ký phục vụ khai phá quy trình | Không thấy | Có sản phẩm Process Mining riêng | Không thấy | Không thấy | Không thấy | Không thấy | Không thấy | Có lịch sử hoạt động | **Có**: nhật ký chỉ ghi thêm theo dạng `case_id, activity, timestamp`, và khai phá đã chạy trong một dịch vụ riêng — dựng lại quy trình thực tế từ nhật ký, chỉ ra điểm nghẽn và nhánh lệch |
| Tiếng Việt | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Chưa kiểm | Gốc tiếng Việt | Gốc tiếng Việt | Gốc tiếng Việt | **Gốc tiếng Việt** |

## 3. Điểm khác của Corelens

1. **Điều phối theo từng hồ sơ, không theo chuỗi duyệt cố định.** Phần mềm phê duyệt trong nước
   giỏi ở việc "đề xuất này đi qua những ai" — chuỗi người duyệt dựng trước cho mỗi loại. Yêu cầu
   nội bộ thì nhiều khi người gửi không biết thuộc phòng nào: điều phối viên đọc, phân loại, đặt
   ưu tiên, chọn phòng; phòng sai thì trả lại kèm lý do. Đây là chỗ bị hiểu nhầm ở buổi báo cáo
   — Corelens không phải luồng cố định qua các phòng như cổng dịch vụ công.
2. **Quy trình là dữ liệu đọc được.** Trạng thái, cạnh, vai trò, ràng buộc và mọi con số nằm trong
   bảng, có tệp kiểm tính nhất quán chặn khởi động khi khai sai, có bộ kiểm thử chạy trên cơ sở
   dữ liệu thật. Đổi quy trình là sửa dữ liệu khởi tạo, xem lại được trong lịch sử mã nguồn —
   không phải bấm lại trên giao diện của một hệ thống đóng.
3. **Nhật ký sinh ra để khai phá quy trình.** Mọi lần chuyển trạng thái ghi một dòng, chỉ ghi thêm,
   trong cùng giao dịch với việc đổi hồ sơ, phân biệt người bấm với hệ thống tự đi, đánh dấu cạnh
   làm lại. Trong các sản phẩm đã xem, chỉ ServiceNow có khai phá quy trình, và là sản phẩm
   thương mại bán riêng.
4. **Phần lớn mã theo giấy phép MIT, tự cài bằng một lệnh.** Không phụ thuộc nhà cung cấp; doanh
   nghiệp giữ dữ liệu trên máy chủ của mình. Kho theo mô hình nhiều giấy phép (`LICENSES.md`): các
   nền tảng lõi lắp ghép (Keycloak, Apache APISIX, SeaweedFS, Superset) theo Apache-2.0 và chạy như dịch
   vụ độc lập; dịch vụ khai phá quy trình theo AGPL-3.0-or-later vì dùng thư viện PM4Py, nên được tách
   thành một dịch vụ riêng, nói chuyện với phần còn lại qua HTTP; kho tri thức Wiki.js (AGPL-3.0) là
   thành phần tùy chọn, cũng chạy nguyên bản như dịch vụ độc lập.
5. **Thiết kế cho Việt Nam từ đầu.** Lịch làm việc và ngày lễ theo Bộ luật Lao động 2019, từ ngữ
   giao diện thống nhất bằng tiếng Việt.

## 4. Chỗ Corelens còn kém

Nói thẳng để người đọc cân nhắc đúng:

- **Độ trưởng thành.** Các sản phẩm trên có nhiều năm vận hành và nhiều khách hàng; Corelens là
  dự án dự thi, chưa triển khai thật ở doanh nghiệp nào.
- **Chưa có ứng dụng di động.** Cổng người dùng là ứng dụng web.
- **Ít mẫu quy trình.** Phần mềm phê duyệt trong nước có hàng trăm mẫu quy trình; Corelens có hai:
  cổng yêu cầu nội bộ (bốn loại yêu cầu) và đề xuất mua sắm duyệt hai cấp.
- **Động cơ quy trình chưa tách thành dịch vụ riêng.** Động cơ máy trạng thái chạy chung một dịch vụ
  với các màn của ứng dụng. API của lõi dưới `/core/v1` đã có phiên bản và không giao diện, nhưng ranh
  giới đó mới là tiền tố đường dẫn trong cùng một dịch vụ, chưa tách thành tiến trình riêng.
- **Chưa có màn hay API tạo quy trình mới.** Màn quản trị cấu hình sửa được tham số (hạn xử lý, tên, bật
  hay tắt) nhưng không thêm dòng, không sửa đồ thị quy trình; thêm một quy trình là khai dữ liệu khởi
  tạo, hoặc viết một bản sửa dữ liệu (migration) cho cụm đã chạy.
- **Màn khai phá và bảng điều khiển chỉ phục vụ quy trình mặc định.** Quy trình mua sắm chạy trọn qua
  API của lõi, nhưng không hiện trong cổng người gửi, không được tính vào biểu đồ của bảng điều khiển và
  không có trong màn Quy trình thực tế; màn cấu hình cũng chỉ sửa quy trình mặc định.
- **Điều kiện rẽ nhánh còn hẹp.** Điều kiện trên cạnh chỉ nối bằng "và", và mỗi điều kiện chỉ so một
  trường riêng của hồ sơ với một hằng số; chưa có "hoặc", chưa so trường quyết định như phòng hay mức
  ưu tiên.
- **Chưa tối ưu cho quy mô lớn.** Hệ thống chỉ cần chạy tốt ở quy mô trình diễn. Kho có kịch bản đo tải và số
  đo trên một máy (mục *Sức chứa đã đo* của trang
  [Cài đặt](../docs-site/src/content/docs/cai-dat/cai-dat.md)): với một tiến trình, 10 tới 50 người thao tác cùng lúc
  không lỗi, ở 100 người thời gian phản hồi vượt 2 giây; từ #602 số tiến trình đặt được (`BACKEND_WORKERS`) và ngày
  20/12 bốn tiến trình chưa vượt ngưỡng ở 100 người (mỗi cấu hình một lượt, máy dùng chung). Chưa đo cấu hình tối thiểu,
  bậc trên 100 người và nhiều bản container dịch vụ ứng dụng.
- **Chưa có kho kết nối dựng sẵn.** Hệ thống khác nối với Corelens qua API `/core/v1` và webhook ký
  HMAC (có ví dụ trong `examples/goi-loi/`), nhưng không có bộ kết nối dựng sẵn tới từng công cụ cụ thể
  như các sản phẩm thương mại.
- **Phần triển khai thật nằm ngoài phạm vi.** Chưa có cấu hình mẫu TLS, chưa có két bí mật (bí mật nằm
  trong `infra/.env`), sao lưu chỉ có bản tay (`scripts/sao_luu.py`) và chưa có sao lưu tự động theo lịch.

## 5. Nguồn

Mở ngày 01/11/2026.

- Jira Service Management — tự đóng yêu cầu đã giải quyết: https://support.atlassian.com/jira-service-management-cloud/docs/auto-close-resolved-service-requests/
- Jira Service Management Data Center — lịch SLA: https://confluence.atlassian.com/display/SERVICEMANAGEMENTSERVER0416/Create+and+edit+SLA+calendars
- ServiceNow — thông báo SLA: https://www.servicenow.com/docs/r/QykF2iRSIs6VXztArCSo3w/51ukburjOhboUBChIEhkYQ
- ServiceNow — Process Mining: https://www.servicenow.com/docs/r/now-intelligence/process-mining/key-features.html
- Zammad — giấy phép (dòng đầu: GNU AFFERO GENERAL PUBLIC LICENSE, Version 3): https://github.com/zammad/zammad/blob/develop/LICENSE
- Zammad — SLA và lịch làm việc: https://admin-docs.zammad.org/en/latest/manage/slas.html
- GLPI — giấy phép (dòng đầu: GNU GENERAL PUBLIC LICENSE, Version 3): https://github.com/glpi-project/glpi/blob/main/LICENSE
- GLPI — mức dịch vụ, lịch, leo thang: https://help.glpi-project.org/tutorials/helpdesk/service_levels
- osTicket — giấy phép (dòng đầu: GNU GENERAL PUBLIC LICENSE, Version 2): https://github.com/osTicket/osTicket/blob/develop/LICENSE.txt
- Base Request — kiểu luồng phê duyệt (song song, tuần tự, một người duyệt): https://help.base.vn/support/solutions/articles/63000284885-base-request-change-the-approval-flow-in-the-request-group
- Base Request — giới thiệu: https://help.base.vn/support/solutions/articles/63000284976-base-request-introduce-base-request-and-table-of-contents
- 1Office — quy trình phê duyệt phiên bản mới: https://1office.vn/?p=61060
- MISA AMIS Quy trình — giới thiệu phần mềm phê duyệt: https://amis.misa.vn/157571/phan-mem-phe-duyet-online/
