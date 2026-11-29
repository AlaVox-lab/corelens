# Luồng nghiệp vụ — Cổng vận hành yêu cầu nội bộ

Sơ đồ trạng thái mô tả vòng đời một yêu cầu nội bộ, từ lúc người tạo gửi yêu cầu tới khi
đóng. Đây là bản thiết kế tham chiếu cho máy trạng thái của không gian `P`.

**Toàn bộ trạng thái, quy tắc chuyển, vai trò, phòng ban và ngưỡng SLA phải nằm trong bảng
dữ liệu, không mã cứng trong mã nguồn.** Xem `ARCHITECTURE.md` mục 5.

> **Cập nhật 10/09/2026** theo buổi trao đổi với giảng viên hướng dẫn: năm vai trò thay cho
> bốn, thêm chặng định tuyến phòng ban, và bỏ cổng phê duyệt chi phí. Xem mục 8.
>
> **Cập nhật 24/09/2026** theo ADR-0005, giảng viên đã duyệt: người tạo sửa được nội dung
> trước khi hồ sơ tới phòng ban, người xử lý tự nhận được hồ sơ chưa giao ai. Hai thao tác
> này là cạnh — hai trong số đó tự trỏ — nên luồng có hai mươi bốn cạnh. Xem mục 3.
>
> **Cập nhật 12/10/2026** theo quyết định của giảng viên ngày 08/10 (#142): hồ sơ nằm im ở *Chờ
> phòng ban xác duyệt* thì điều phối viên rút về được, và hết 24 giờ làm việc thì hệ thống tự
> trả về. Cùng ngày (#144): hồ sơ *Hoàn tất* mà người gửi không xác nhận thì tự đóng sau 3 ngày
> làm việc.
>
> **Cập nhật 15/10/2026** (#143): hồ sơ ở *Chờ bổ sung thông tin* mà người gửi không trả lời
> thì tự đóng sau 5 ngày làm việc, nhắc từ ngày thứ ba. Cùng ngày (#101): hạn đi theo mức ưu
> tiên, và điều phối viên, trưởng phòng gia hạn được từng hồ sơ bằng ba cạnh tự trỏ *Gia hạn
> xử lý*. Luồng có ba mươi mốt cạnh.
>
> **Cập nhật 26/10/2026** (#102): nhánh điều phối viên đóng khi không phòng nào nhận đổi sang
> trạng thái kết thúc riêng *Không tiếp nhận*; người gửi mở lại được cả sau khi hồ sơ đã
> *Đã đóng* — trong 7 ngày làm việc, tối đa 2 lần, mỗi lần có lý do và có hạn mới; quá giới
> hạn thì tạo hồ sơ mới liên kết hồ sơ cũ. Luồng có mười một trạng thái, ba mươi hai cạnh.
>
> **Cập nhật 01/11/2026** (#276): mục 9 ghi cơ sở và nguồn cho từng con số của bộ quy tắc mẫu.

---

## 1. Sơ đồ trạng thái

```mermaid
stateDiagram-v2
    direction TB

    [*] --> DaGui: Người tạo gửi yêu cầu

    DaGui: Đã gửi
    DaPhanLoai: Đã phân loại
    ChoXacDuyet: Chờ phòng ban xác duyệt
    DangXuLy: Đang xử lý
    HoanTat: Hoàn tất
    Dong: Đã đóng
    KhongTiepNhan: Không tiếp nhận
    ChoBoSung: Chờ bổ sung thông tin
    BiTuChoi: Bị phòng ban từ chối
    LeoThang: Đã leo thang
    Huy: Đã hủy

    DaGui --> DaPhanLoai: Người phân loại phân loại
    DaGui --> ChoBoSung: Người phân loại hỏi thêm
    DaGui --> DaGui: Người tạo sửa nội dung
    DaGui --> Huy: Người tạo hủy

    DaPhanLoai --> ChoXacDuyet: Chuyển về phòng ban
    DaPhanLoai --> DaGui: Người tạo sửa nội dung
    DaPhanLoai --> Huy: Người tạo hủy
    DaPhanLoai --> KhongTiepNhan: Không phòng nào nhận, ghi lý do
    DaPhanLoai --> DaPhanLoai: Điều phối gia hạn lần đầu

    ChoXacDuyet --> DangXuLy: Phòng ban XÁC DUYỆT và giao xử lý
    ChoXacDuyet --> ChoBoSung: Trưởng phòng hỏi thêm
    ChoXacDuyet --> BiTuChoi: Phòng ban từ chối, sai chuyên môn
    ChoXacDuyet --> Huy: Người tạo hủy
    ChoXacDuyet --> DaPhanLoai: Điều phối rút về, hay tự trả về sau 24 giờ làm việc
    ChoXacDuyet --> ChoXacDuyet: Điều phối gia hạn lần đầu

    BiTuChoi --> DaPhanLoai: Người phân loại chuyển lại sang phòng khác

    DangXuLy --> DangXuLy: Người xử lý nhận việc về mình
    DangXuLy --> ChoBoSung: Người xử lý hỏi thêm
    DangXuLy --> LeoThang: Quá hạn SLA — tự động
    DangXuLy --> HoanTat: Người xử lý hoàn thành

    LeoThang --> DangXuLy: Phân công lại trong cùng phòng
    LeoThang --> LeoThang: Trưởng phòng gia hạn

    ChoBoSung --> DaGui: Bổ sung (người phân loại đã hỏi)
    ChoBoSung --> ChoXacDuyet: Bổ sung (trưởng phòng đã hỏi)
    ChoBoSung --> DangXuLy: Bổ sung (người xử lý đã hỏi)
    ChoBoSung --> Huy: Người tạo hủy
    ChoBoSung --> Dong: Tự đóng sau 5 ngày làm việc không bổ sung

    HoanTat --> Dong: Người tạo xác nhận đạt, hay tự đóng sau 3 ngày làm việc
    HoanTat --> DangXuLy: Người tạo mở lại, chưa đạt

    Dong --> DangXuLy: Người tạo mở lại sau khi đóng (7 ngày làm việc, tối đa 2 lần)

    Dong --> [*]: Quá cửa sổ mở lại hay hết lượt
    KhongTiepNhan --> [*]
    Huy --> [*]

    note right of ChoXacDuyet
        CỔNG DUYỆT DUY NHẤT của cả luồng.
        Chỉ trả lời "nhận" hay "không nhận",
        không duyệt nội dung, không duyệt chi phí.
    end note

    note right of DangXuLy
        CÁNH CỬA MỘT CHIỀU: đã nhận thì không trả về.
        Không tồn tại cạnh nào từ đây ngược lại
        Chờ xác duyệt hay Đã phân loại.
        Vấn đề phát sinh do chính phòng ban đó xử lý.
    end note

    note left of BiTuChoi
        Vòng lặp định tuyến sai CHỈ sống trước khi nhận việc.
        Đây là nhánh lệch chuẩn đáng giá nhất cho khai phá
        quy trình: yêu cầu bị đá qua lại giữa các phòng ban.
    end note

    note left of Huy
        Poka-yoke: chỉ hủy được TRƯỚC khi vào Đang xử lý.
        Sau đó nút hủy bị khóa.
    end note

    note left of DaGui
        Sửa nội dung chỉ TRƯỚC khi tới phòng ban.
        Sửa ở Đã phân loại thì về Đã gửi, vì phân loại
        cũ dựa trên nội dung cũ. Sau đó: lời nhắn.
    end note

    note left of ChoBoSung
        Ba đường vào, ba đường về. Hỏi ở đâu thì
        trả lời xong về đúng chỗ đó — người gửi chỉ
        thấy MỘT nút, không phải đoán ai đã hỏi.
    end note
```

---

## 2. Mười một trạng thái

Cột **Định danh** là giá trị thật lưu trong bảng `states` và trong hai trường `from_state`,
`to_state` của nhật ký sự kiện. Dùng tiếng Anh vì mã nguồn so sánh với chúng; cột **Nhãn**
là chuỗi hiển thị cho người dùng. Theo quy ước ở `ARCHITECTURE.md` mục 8.3.

| # | Định danh | Nhãn hiển thị | Ý nghĩa | Kết thúc |
|---|---|---|---|---|
| 1 | `submitted` | Đã gửi | Người tạo vừa gửi, chờ phân loại | |
| 2 | `classified` | Đã phân loại | Đã xác định loại yêu cầu và phòng ban phụ trách | |
| 3 | `awaiting-acceptance` | Chờ phòng ban xác duyệt | Đã chuyển về phòng, chờ họ nhận hoặc từ chối | |
| 4 | `in-progress` | Đang xử lý | Phòng ban **đã nhận** và giao người xử lý | |
| 5 | `completed` | Hoàn tất | Người xử lý báo xong, chờ người tạo xác nhận | |
| 6 | `closed` | Đã đóng | Hồ sơ hết chu kỳ xử lý. Người gửi còn **mở lại** được trong 7 ngày làm việc, tối đa 2 lần (#102) | ✅ |
| 7 | `awaiting-info` | Chờ bổ sung thông tin | Hỏi ngược **người tạo**, không phải trả về phòng ban | |
| 8 | `rejected-by-department` | Bị phòng ban từ chối | Sai chuyên môn, cần chuyển lại sang phòng khác | |
| 9 | `escalated` | Đã leo thang | Quá hạn SLA, đẩy lên cấp trên **trong cùng phòng ban** | |
| 10 | `cancelled` | Đã hủy | Người tạo rút yêu cầu | ✅ |
| 11 | `rejected-unrouted` | Không tiếp nhận | Điều phối viên ghi lý do vì không phòng nào nhận. Không mang nghĩa đã xử lý xong; không mở lại — người gửi tạo hồ sơ mới (#102) | ✅ |

---

## 3. Ba mươi hai cạnh chuyển trạng thái

Đây là nội dung của bảng `transitions`. Mỗi dòng là một cạnh hợp lệ; **không có dòng nghĩa
là không đi được**.

| Từ | Sang | Hoạt động | Vai trò được phép |
|---|---|---|---|
| `submitted` | `classified` | Phân loại yêu cầu | `classifier` |
| `submitted` | `awaiting-info` | Yêu cầu bổ sung thông tin | `classifier` |
| `submitted` | `submitted` | Sửa nội dung | `requester` |
| `submitted` | `cancelled` | Hủy yêu cầu | `requester` |
| `classified` | `awaiting-acceptance` | Chuyển về phòng ban | `classifier` |
| `classified` | `submitted` | Sửa nội dung | `requester` |
| `classified` | `cancelled` | Hủy yêu cầu | `requester` |
| `classified` | `rejected-unrouted` | Không tiếp nhận, không phòng nào nhận — bắt buộc lý do | `classifier` |
| `classified` | `classified` | Gia hạn xử lý — lần đầu, bắt buộc lý do | `classifier` |
| `awaiting-acceptance` | `in-progress` | **Xác duyệt và giao xử lý** | `approver` |
| `awaiting-acceptance` | `awaiting-info` | Yêu cầu bổ sung thông tin | `approver` |
| `awaiting-acceptance` | `rejected-by-department` | Từ chối vì sai chuyên môn | `approver` |
| `awaiting-acceptance` | `cancelled` | Hủy yêu cầu | `requester` |
| `awaiting-acceptance` | `classified` | Rút hồ sơ về điều phối — bắt buộc lý do | `classifier` |
| `awaiting-acceptance` | `classified` | Tự trả về điều phối — hết 24 giờ làm việc chờ, báo trước 4 giờ | **hệ thống** |
| `awaiting-acceptance` | `awaiting-acceptance` | Gia hạn xử lý — lần đầu, bắt buộc lý do | `classifier` |
| `rejected-by-department` | `classified` | Chuyển lại sang phòng khác | `classifier` |
| `in-progress` | `in-progress` | Nhận việc về mình | `handler` |
| `in-progress` | `awaiting-info` | Yêu cầu bổ sung thông tin | `handler` |
| `in-progress` | `escalated` | Leo thang do quá hạn | **hệ thống** |
| `in-progress` | `completed` | Hoàn thành xử lý | `handler` |
| `escalated` | `in-progress` | Phân công lại trong cùng phòng | `approver` |
| `escalated` | `escalated` | Gia hạn xử lý — tới khi hết lượt, bắt buộc lý do | `approver` |
| `awaiting-info` | `submitted` | Bổ sung thông tin | `requester` |
| `awaiting-info` | `awaiting-acceptance` | Bổ sung thông tin | `requester` |
| `awaiting-info` | `in-progress` | Bổ sung thông tin | `requester` |
| `awaiting-info` | `cancelled` | Hủy yêu cầu | `requester` |
| `awaiting-info` | `closed` | Tự đóng vì chưa bổ sung thông tin — hết 40 giờ làm việc (5 ngày theo lịch mẫu), nhắc từ giờ thứ 16 | **hệ thống** |
| `completed` | `closed` | Xác nhận đạt | `requester` |
| `completed` | `closed` | Tự đóng hồ sơ — hết 24 giờ làm việc (3 ngày theo lịch mẫu) chờ xác nhận, báo trước 8 giờ | **hệ thống** |
| `completed` | `in-progress` | Mở lại, chưa đạt — bắt buộc lý do, tối đa 2 lần | `requester` |
| `closed` | `in-progress` | Mở lại sau khi đóng — trong 56 giờ làm việc (7 ngày theo lịch mẫu), bắt buộc lý do, chung 2 lần với cạnh trên | `requester` |

**Chờ bổ sung thông tin quay về đúng chỗ đã hỏi** (#79, navigator chốt ngày 23/09). Ba nơi
hỏi thêm được — điều phối ở *Đã gửi*, trưởng phòng ở *Chờ phòng ban xác duyệt*, người xử lý ở
*Đang xử lý* — và ba cạnh trả lời quay về đúng ba nơi đó. Ràng buộc `return-to-previous-state`
đọc nhật ký sự kiện để biết hồ sơ vào *Chờ bổ sung thông tin* từ đâu, và chỉ cho đi cạnh về
đúng chỗ đó. Người gửi thấy **một** nút *Bổ sung thông tin*, gõ câu trả lời vào ô bắt buộc,
và hồ sơ tự về tay người đã hỏi.

Hệ quả đáng chú ý: hỏi ở *Đã gửi* thì trả lời xong hồ sơ về lại *Đã gửi*, chứ không nhảy sang
*Đã phân loại* như trước. Hồ sơ vì thế phải đi qua đúng cạnh phân loại cùng ràng buộc mức ưu
tiên của nó — lối vòng phát hiện ở #78, nơi hồ sơ vào tận phòng ban mà chưa có mức ưu tiên,
đã đóng.

**Cạnh tự trỏ: đổi hồ sơ mà giữ nguyên trạng thái** (ADR-0005, #127). *Sửa nội dung* ở *Đã
gửi*, *Nhận việc về mình* ở *Đang xử lý* và *Gia hạn xử lý* (#101) đi từ một trạng thái về
chính nó. Chúng vẫn là
cạnh, vì chúng đổi hồ sơ — nội dung, người xử lý — và mọi thay đổi trên hồ sơ phải để lại
một dòng nhật ký kèm giá trị cũ. Thao tác **không** đổi gì trên hồ sơ, như nhắn điều phối
viên hay hỏi tiến độ, không phải cạnh: chúng vào bảng lời nhắn riêng (#128). Ba điều giữ cho
cạnh tự trỏ không làm rối đồ thị:

- Mỗi trạng thái **tối đa một** cạnh tự trỏ của người — lược đồ giữ `UNIQUE (bộ quy tắc, từ,
  sang, is_system)`
- **Không có** cạnh tự trỏ ở trạng thái chờ người khác, như *Chờ bổ sung thông tin* — phép
  kiểm đồ thị số 7 trong hàm `kiem_tra_cau_hinh()` (bản sửa `0018`, #254) từ chối dữ liệu như vậy
- Dòng nhật ký tự trỏ không đưa hồ sơ vào trạng thái nào, nên ràng buộc
  `return-to-previous-state` bỏ qua nó khi tìm chỗ cũ, và dòng thời gian không gọi nó là
  quay lui

**Sửa nội dung ở *Đã phân loại* thì hồ sơ về *Đã gửi***, không tự trỏ: phân loại, mức ưu
tiên, phòng ban dự kiến đều dựa trên nội dung cũ, nên người phân loại phải xem lại.

**Hạn chờ: hồ sơ không nằm im mãi** (#142, giảng viên chốt ngày 08/10). Trạng thái chờ một
người bấm có thể mang một cạnh hệ thống **tự đi** khi hồ sơ nằm đó đủ một số giờ làm việc
(`transitions.auto_after_hours`), và màn hình báo trước khi còn `warn_before_hours`. Hiện có
ba. *Chờ phòng ban xác duyệt* tự trả về *Đã phân loại* sau 24 giờ làm việc, báo trước 4 giờ
trên hàng đợi phòng ban, hàng đợi điều phối và thẻ hạn của trang hồ sơ. *Hoàn tất* tự đóng sau
24 giờ làm việc — "3 ngày làm việc" của giảng viên với lịch mẫu 8 giờ một ngày — nếu người gửi
không xác nhận, báo trước một ngày làm việc trên trang hồ sơ và danh sách *Hồ sơ của tôi* của
người gửi (#144). *Hoàn tất* vẫn là đã xử lý xong nghiệp vụ; *Đã đóng* mới hết chu kỳ hồ sơ.
Nhật ký tách hai cách đóng bằng mã hoạt động `confirm` và `auto-close`. Trước hạn, điều phối
viên rút về bằng tay được, có lý do — vì cạnh này mà *Chờ phòng ban xác duyệt* có mặt trong
hàng đợi điều phối. Hai cạnh cùng cặp trạng thái, một của người, một của hệ thống: lược đồ giữ
`UNIQUE (bộ quy tắc, từ, sang, is_system)`. Phòng cũ giữ lại tới khi điều phối chọn phòng mới,
như hồ sơ bị phòng ban từ chối. Tự trả về và rút về **không** là cạnh làm lại — phòng ban
không chê nội dung (navigator chốt 12/10). Nhật ký ghi tác nhân `wait-watcher` cho lần tự đi,
tách khỏi `sla-watcher` của leo thang.

*Chờ bổ sung thông tin* tự đóng sau 40 giờ làm việc nếu người gửi không trả lời (#143) — giảng
viên chốt "nhắc sau 2 ngày", navigator chốt đóng sau 5 ngày làm việc ngày 15/10 — nên dấu nhắc
hiện từ giờ thứ 16, tức báo trước 24 giờ, trên trang hồ sơ và *Hồ sơ của tôi* của người gửi,
trên hàng đợi và trang hồ sơ của phòng ban. Đích là *Đã đóng* chứ không phải *Đã hủy*: người
gửi không chủ động bỏ yêu cầu; mã hoạt động `auto-close-no-info` tách lần đóng này khỏi hai
cách đóng kia. Đồng hồ SLA của phòng ban vẫn dừng suốt thời gian chờ — đúng ý giảng viên, phòng
ban không xử lý được khi thiếu thông tin. Hồ sơ tự đóng vì chưa bổ sung thông tin không mở lại được — xem luật mở lại bên dưới.

**Mở lại có giới hạn và Không tiếp nhận** (#102, giảng viên chốt 08/10, thay quyết định 23/09
"mở lại không giới hạn, không cấp hạn mới"; navigator chốt chi tiết 26/10):

- *Mở lại, chưa đạt* (từ *Hoàn tất*) và *Mở lại sau khi đóng* (từ *Đã đóng*) dùng chung một bộ
  đếm: tối đa `request_types.reopen_max_count` lần, mẫu 2, ràng buộc `reopen-limit`. Mỗi lần
  bắt buộc có lý do, và nhật ký ghi `reopen_count` cũ và mới
- Mở lại sau khi đóng chỉ trong **56 giờ làm việc** kể từ lúc hồ sơ vào *Đã đóng* — 7 ngày
  làm việc với lịch mẫu 8 giờ một ngày. Con số nằm ở `transitions.reopen_window_hours` của cạnh,
  đo bằng lịch làm việc (#199), ràng buộc `reopen-window`. Đây là cạnh **duy nhất** rời khỏi một
  trạng thái kết thúc: lược đồ cho phép cạnh như vậy chỉ khi nó khai cửa sổ thời gian
- Chỉ hồ sơ **từng làm xong** mới mở lại từ *Đã đóng* (`reopen-from-rework`): trạng thái hồ sơ
  đứng ngay trước khi đóng phải có một cạnh làm lại về cùng đích. Hồ sơ *Hoàn tất* rồi đóng —
  xác nhận đạt hay tự đóng — thì mở lại được; hồ sơ tự đóng vì chưa bổ sung thông tin thì không,
  vì chưa có gì "chưa đạt"
- **Hạn mới**: mở lại là chu kỳ xử lý mới. Cờ `transitions.restarts_sla` đưa số giây đã chạy về
  0, `reopen-limit` đưa gia hạn (#101) về 0 — không kế thừa hạn đã hết. Thời gian dừng chờ bổ
  sung vẫn giữ. Hồ sơ ở lại đúng phòng đã nhận. Đây là chỗ #94 từng ghi "mở lại không cấp hạn
  mới, người nhận có ân hạn": nay hồ sơ mở lại không còn quá hạn
- Hồ sơ **hết lượt, quá cửa sổ, Không tiếp nhận, hay tự đóng vì chưa bổ sung** không còn nút
  mở lại: người gửi bấm *Tạo hồ sơ mới từ hồ sơ này* — biểu mẫu Gửi yêu cầu chép sẵn nội dung,
  hồ sơ mới mang `parent_request_id`, và trang hai hồ sơ liệt kê nhau ở khối *Hồ sơ liên quan*.
  Dịch vụ chỉ nhận hồ sơ gốc là của chính người gửi và đã kết thúc
- *Không tiếp nhận* thay cho *Đã đóng* ở nhánh C: giảng viên không muốn việc "không phòng nào
  nhận" đọc như một yêu cầu đã xử lý xong. Lý do bắt buộc, mã hoạt động `decline-unrouted`; tầng
  `D` đếm riêng khỏi hồ sơ đã xử lý

**Tệp đính kèm** (#80, navigator chốt 26/10). Không phải cạnh — đính kèm không đổi hồ sơ, như
lời nhắn (ADR-0005). Người gửi đính kèm được khi họ đang có một cạnh mang cờ
`transitions.accepts_attachments`: *Sửa nội dung* ở *Đã gửi* và *Đã phân loại*, và ba cạnh
*Bổ sung thông tin*. Tức là lúc vừa gửi, lúc sửa nội dung, và lúc trả lời câu hỏi của người nhận;
tới phòng ban thì khóa. Ai mở được hồ sơ thì xem và tải được tệp, người khác nhận 404. Hồ sơ hủy
hay đóng vẫn giữ tệp. Đuôi cho phép, dung lượng và số tệp là cấu hình trong `.env`, không phải
dữ liệu của bộ quy tắc.

**Cạnh làm lại** (#153, navigator chốt ngày 02/10). Ba cạnh mang cờ `is_rework` trong dữ
liệu: *Từ chối vì sai chuyên môn*, *Mở lại, chưa đạt*, và *Sửa nội dung* từ *Đã phân loại*
về *Đã gửi*. Dòng thời gian đếm "quay lui" là số lần hồ sơ đi qua các cạnh này — hồ sơ bị
đẩy ngược để làm lại. Hỏi đáp bổ sung thông tin hay phân công lại sau leo thang thì không
tính: hồ sơ đi vòng rồi về đúng chỗ cũ, không ai phải làm lại gì. Đổi cạnh nào là làm lại
thì sửa dữ liệu khởi tạo.

---

## 4. Năm vai trò

| Định danh | Nhãn hiển thị | Trách nhiệm |
|---|---|---|
| `requester` | Người gửi | Gửi yêu cầu, sửa nội dung trước khi hồ sơ tới phòng ban, bổ sung thông tin, hủy khi được phép, xác nhận hoặc mở lại |
| `classifier` | Điều phối viên | Phân loại, chọn phòng ban phụ trách, **đặt mức ưu tiên**, hỏi thêm thông tin, chuyển lại phòng khác khi bị từ chối |
| `handler` | Người xử lý | Tự nhận hồ sơ chưa giao ai trong phòng, thực hiện công việc, hỏi thêm thông tin khi cần, báo hoàn thành |
| `approver` | Trưởng phòng | Quyết định phòng ban **nhận hay không nhận**, hỏi thêm thông tin trước khi nhận, phân công lại khi leo thang |
| `administrator` | Quản trị viên | **Không đi cạnh nào.** Quản lý phòng ban, loại yêu cầu, ngưỡng SLA, bảng ánh xạ loại → phòng |

Vai trò `classifier` về sau sẽ được tầng `I` hỗ trợ bằng phân loại tự động. Nhưng theo
nguyên tắc bất di dịch ở `ARCHITECTURE.md` mục 2.2, **AI chỉ ghi vào trường gợi ý**, con
người vẫn bấm nút quyết định.

---

## 5. Bốn ràng buộc Poka-yoke

| Ràng buộc | Cách thực thi |
|---|---|
| **Đã nhận là không trả về** | Không tồn tại cạnh nào từ `in-progress` ngược về `awaiting-acceptance` hay `classified`. Không phải *không nên đi*, mà là **không có đường mà đi** |
| **Chỉ hủy trước khi vào xử lý** | Cạnh `cancelled` chỉ xuất phát từ `submitted`, `classified`, `awaiting-acceptance`, `awaiting-info` |
| **Người tạo không tự đặt mức ưu tiên** | Ưu tiên do `classifier` đặt ở cạnh `submitted → classified`, và **chỉ ở cạnh đó** — engine từ chối `priority_code` gửi kèm bất kỳ cạnh nào khác |
| **Leo thang không đổi phòng ban** | Cạnh `escalated → in-progress` giữ nguyên phòng, chỉ đổi người phụ trách |

Mọi ràng buộc cài đặt ở **cả hai phía**: giao diện chặn để trải nghiệm tốt, dịch vụ chặn để
bảo đảm toàn vẹn. Chỉ chặn ở giao diện là không đủ.

**Leo thang lại sau khi phân công lại hay bổ sung thông tin** (quyết định ngày 23/09, #94). Hồ
sơ đã quá hạn mà được phân công lại, hay vừa bổ sung thông tin xong thì người nhận có một
**khoảng ân hạn** trước khi bị leo thang lần nữa. Đồng hồ tổng **không** đặt lại và **không**
cấp hạn mới: hồ sơ vẫn được ghi nhận là quá hạn. Hết ân hạn mà vẫn chưa xong thì leo thang lại.
Không có ân hạn thì bộ quét leo thang lại ngay lượt kế tiếp, và người được giao không có một
phút nào để làm. **Mở lại thì khác** (#102, giảng viên chốt 08/10): mở lại là chu kỳ xử lý mới,
đồng hồ đếm lại từ 0 và gia hạn cũ bị xóa — xem luật mở lại ở trên.

**Hạn theo mức ưu tiên và gia hạn từng hồ sơ** (#101, giảng viên chốt ngày 08/10, navigator
chốt chi tiết ngày 15/10). Hạn gốc của hồ sơ là hạn chuẩn của loại yêu cầu nhân hệ số của mức
ưu tiên: Khẩn 50%, Cao 75%, Bình thường 100%, Thấp 150% (`priorities.sla_factor_percent`).
Sự cố thiết bị 8 giờ thì Khẩn 4 giờ, Thấp 12 giờ. Ân hạn nhân cùng hệ số. Gia hạn là cạnh tự
trỏ *Gia hạn xử lý*: nhập số giờ làm việc cộng thêm, lý do bắt buộc, nhật ký giữ tổng giờ
và số lần trước và sau. Luật, đều khai trong dữ liệu:

- Mỗi lần tối đa `request_types.sla_extension_max_percent` phần trăm **hạn gốc** — mẫu 50%,
  tức 4 giờ với hồ sơ 8 giờ. Tính trên hạn gốc chứ không trên hạn đã gia hạn, để hai lần liền
  nhau không tự nới trần cho nhau
- Tổng tối đa `request_types.sla_extension_max_count` lần — mẫu 2
- Điều phối viên chỉ gia hạn **lần đầu**, ở *Đã phân loại* hay *Chờ phòng ban xác duyệt*
  (ràng buộc `first-extension`), và không gia hạn hồ sơ mình gửi
- Trưởng phòng gia hạn ở *Đã leo thang*, tới khi hết lượt (`extension-limit`) — nên lần thứ
  hai luôn là của trưởng phòng. *Đang xử lý* đã có cạnh tự trỏ *Nhận việc về mình*, mà mỗi
  trạng thái chỉ được một cạnh tự trỏ của người
- Không gia hạn sau khi đóng: trạng thái kết thúc chỉ có cạnh mở lại đi ra (#102), không cạnh
  gia hạn

**Một ràng buộc bổ trợ, thêm ở #78 — cần giảng viên xác nhận:** hồ sơ rời khỏi tay người
phân loại phải có loại yêu cầu. Giữ loại người gửi đã chọn trên biểu mẫu, hoặc người phân
loại đặt mới nếu người gửi bỏ trống. Lý do: loại yêu cầu quyết định ngưỡng SLA, và hồ sơ
không có loại sẽ không bao giờ bị bộ quét đánh dấu quá hạn.

**Hai ràng buộc thêm ở #127** (ADR-0005, giảng viên duyệt ngày 24/09):

- **Chỉ sửa nội dung trước khi tới phòng ban.** Cạnh *Sửa nội dung* chỉ xuất phát từ
  `submitted` và `classified` — khóa bằng sự vắng mặt của cạnh, như ràng buộc chỉ hủy trước
  khi vào xử lý. Phòng ban đã cầm hồ sơ thì người tạo muốn nói thêm phải dùng lời nhắn.
  Sửa là thay giá trị trên hồ sơ, còn bản gốc nằm lại trong nhật ký, nên tầng `I` vẫn dựng
  lại được văn bản lúc người phân loại quyết định. Người tạo vẫn không đặt được mức ưu tiên
- **Không giành việc đã giao.** *Nhận việc về mình* chỉ đi được khi hồ sơ chưa giao ai, và
  người nhận luôn là chính người bấm — không gửi kèm được người khác. Muốn đổi người thì
  trưởng phòng phân công lại

**Không tự điều phối hồ sơ của mình** (#154, navigator chốt ngày 02/10). Ràng buộc
`actor-not-requester` gắn vào **mọi cạnh của vai điều phối** — phân loại, hỏi thêm ở *Đã
gửi*, chuyển phòng ban, chuyển lại phòng khác, ghi Không tiếp nhận khi không phòng nào nhận. Một người vừa gửi
yêu cầu vừa là điều phối viên thì không tự phân loại, tự đặt mức ưu tiên cho yêu cầu của
mình: ràng buộc *người tạo không tự đặt mức ưu tiên* ở trên sẽ bị vòng qua nếu thiếu nó.
Trên hồ sơ của chính mình các nút đó không hiện, hàng đợi ghi *Bạn gửi — người khác điều
phối*, và dịch vụ từ chối nếu gửi thẳng. **Chỉ ở bước điều phối**: cạnh của phòng ban không
gắn — nhân viên CNTT gửi yêu cầu sửa máy mình rồi tự sửa là bình thường.

---

## 6. Nhật ký sự kiện

Mọi lần chuyển trạng thái đều ghi một bản ghi với lược đồ `case_id`, `activity`,
`timestamp` (UTC), `actor`, `from_state`, `to_state`. Đây là nguồn dữ liệu cho khai phá
quy trình ở không gian `I`.

Cơ chế bảo đảm nhật ký không bao giờ thiếu bản ghi: **một cửa duy nhất** — mọi lần đổi
trạng thái đi qua đúng một điểm trong mã. Xem `ARCHITECTURE.md` mục 6.1.

Dòng của cạnh tự trỏ có `from_state` bằng `to_state`. Với khai phá quy trình, đó vẫn là một
hoạt động có thật: khoảng từ lúc hồ sơ vào *Đang xử lý* tới lúc có người *Nhận việc về
mình* đo đúng thời gian hồ sơ nằm chờ không ai cầm.

**Lời nhắn không vào nhật ký sự kiện** (#128, ADR-0005). Lời nhắn không đổi hồ sơ nên không
phải cạnh, và nằm ở bảng riêng `case_messages`, cũng chỉ ghi thêm. Luật chốt với navigator
ngày 24/09/2026:

- **Hai chiều.** Người gửi và nhân viên đều nhắn được; ai mở được hồ sơ thì nhắn được
- **Hồ sơ kết thúc thì chỉ đọc**
- **Hỏi tiến độ** là loại riêng của người gửi, chỉ khi hồ sơ nằm ở phòng ban — hiện là *Chờ
  phòng ban xác duyệt*, *Đang xử lý*, *Đã leo thang*, suy từ bộ quy tắc. Hỏi lại chỉ được
  khi phòng ban đã trả lời, hoặc đã quá bốn giờ mà chưa ai trả lời
- Hàng đợi hiện dấu *Người gửi đang chờ trả lời* khi lời nhắn sau cùng là của người gửi

**Trò chuyện nội bộ** (#156) là loại lời nhắn *Nhắn nội bộ* mang cờ `hidden_from_requester`
trong `message_kinds`: chỉ nhân viên đang mở được hồ sơ — điều phối, phòng đang giữ — đọc và
nhắn được. Ví dụ điều phối viên hỏi trưởng phòng "phòng chị nhận vụ này không?" khi hồ sơ đang
chờ phòng xác duyệt, trước khi trả qua trả lại (nhánh B). Chốt với navigator ngày 04/10 và
06/10/2026:

- **Người gửi của hồ sơ không thấy**, kể cả khi họ cũng là nhân viên — ràng buộc theo hồ sơ,
  không theo vai trò. Dịch vụ lọc ở mọi điểm cuối, giao diện chỉ là lớp thứ hai
- **Không làm lệch luật lời nhắn thường**: không tính vào *Người gửi đang chờ trả lời*, không
  phải là "đã trả lời" trong luật hỏi lại của *Hỏi tiến độ*
- **Hồ sơ kết thúc thì chỉ đọc**, như mọi lời nhắn
- Cũng không đổi hồ sơ và không vào nhật ký sự kiện

**Hộp thư chung** (#155) gom lời nhắn của mọi hồ sơ một người đang giữ — không phải kho tin
nhắn thứ hai, mỗi cuộc trò chuyện là lời nhắn của một hồ sơ. Phạm vi theo việc đang giữ,
chốt với navigator ngày 05/10/2026: người gửi thấy hồ sơ của mình, phòng ban thấy mọi hồ sơ
của phòng có lời nhắn — người mới được giao lại đọc được trao đổi cũ —, điều phối viên thấy
hồ sơ đang ở hàng đợi điều phối và hồ sơ mình đã từng nhắn. Từ #156 một hồ sơ có thể có hai
cuộc: với người gửi, và nội bộ — cuộc nội bộ vào nhóm *Nội bộ nhân viên* có ổ khóa, không có
dấu *Đang chờ bạn*. Đánh dấu *đã đọc* nằm ở bảng `case_message_reads`, mỗi cuộc một mốc, cũng
**không vào nhật ký sự kiện** và không chạm dòng hồ sơ: đọc không phải là một hoạt động của
quy trình.

Khác *Yêu cầu bổ sung thông tin*: cạnh đó đổi trạng thái, dừng đồng hồ và bắt người gửi phải
trả lời thì hồ sơ mới đi tiếp. Lời nhắn thì không đổi gì và không bắt ai làm gì. Với khai
phá quy trình, bảng lời nhắn là nguồn thứ hai: số lần hỏi tiến độ và thời gian chờ trả lời
chỉ ra điểm nghẽn mà nhật ký trạng thái không thấy — trước đây là những cuộc gọi không để lại
dấu vết.

**Hai mẫu lệch chuẩn đáng theo dõi nhất**, đều lộ ra từ nhật ký:

- **Vòng lặp định tuyến sai**: `classified → awaiting-acceptance → rejected-by-department →
  classified` lặp nhiều lần. Cho thấy bảng ánh xạ loại yêu cầu sang phòng ban đang sai, hoặc
  ranh giới trách nhiệm giữa các phòng chưa rõ
- **Cạnh đi ngược sau khi đã nhận**: nếu nhật ký xuất hiện cạnh nào từ `in-progress` về phía
  trước, đó là bằng chứng có người lách quy trình bằng đường khác

---

## 7. Chiều dữ liệu cấu hình được

Ngoài trạng thái và quy tắc chuyển, ba nhóm sau cũng là **dữ liệu**, không mã cứng:

| Nhóm | Ví dụ | Ai sửa |
|---|---|---|
| **Phòng ban** | Công nghệ thông tin, Nhân sự, Hành chính, Tài chính kế toán | `administrator` |
| **Loại yêu cầu** | Sự cố thiết bị, cấp quyền phần mềm, giấy xác nhận nhân sự, đề xuất mua vật tư | `administrator` |
| **Ánh xạ loại → phòng ban** | Sự cố thiết bị → Công nghệ thông tin | `administrator` |
| **Ngưỡng SLA** | Theo từng loại yêu cầu, tính bằng **giờ làm việc** | `administrator` |
| **Ân hạn sau khi vào lại xử lý** | Theo từng loại yêu cầu, mẫu là một phần tư ngưỡng SLA, cũng là giờ làm việc | `administrator` |
| **Lịch làm việc** | Khung giờ làm theo thứ, ngày nghỉ, múi giờ — mẫu: thứ Hai–thứ Sáu 08:00–12:00 và 13:00–17:00, giờ Việt Nam, ngày nghỉ lễ 2026 (#199) | `administrator` |

Yêu cầu này không chỉ để thích ứng đề thi tháng 11. Mục tiêu sản phẩm là **doanh nghiệp
khác tải về rồi tự tùy biến phòng ban và loại yêu cầu theo đặc thù của mình** — đó là lý do
tồn tại của vai trò `administrator`.

---

## 8. Những thay đổi so với bản trước

Bản đầu tiên (20/08/2026) dựng theo mô hình bốn vai trò và không có chặng phòng ban. Buổi
trao đổi với giảng viên ngày 10/09/2026 đổi ba điểm:

| Thay đổi | Chi tiết |
|---|---|
| **Bốn → năm vai trò** | Thêm `administrator`. Điều phối viên đổi trọng tâm thành **người phân loại** |
| **Thêm chặng định tuyến phòng ban** | `classified → awaiting-acceptance → in-progress`, kèm vòng lặp trả về khi sai chuyên môn |
| **Bỏ cổng phê duyệt chi phí** | Trạng thái `Chờ phê duyệt` cũ **không còn**. Khi phát sinh chi phí, người phụ trách phòng lập **một phiếu yêu cầu mới** theo luồng riêng — đó là hồ sơ khác, không phải trạng thái của hồ sơ này |

**Hai cạnh nhóm tự thêm ngày 10/09, giảng viên đã đồng ý ngày 08/10 với điều kiện** (#102):

1. **Cạnh `classified → rejected-unrouted`** (từ #102; trước đó là `classified → closed`) cho
   trường hợp không phòng nào nhận. Không có cạnh này thì hồ sơ có thể luẩn quẩn vô hạn giữa
   định tuyến và từ chối. Giảng viên đã đồng ý 08/10, đổi tên trạng thái
2. **Cạnh `completed → in-progress`** cho người tạo mở lại khi chưa đạt — giảng viên đã đồng ý
   08/10, thêm giới hạn 2 lần, hạn mới, và mở lại cả sau khi đóng (#102). Không mâu thuẫn
   nguyên tắc *đã nhận là không trả về*, vì hồ sơ ở lại đúng phòng ban đã nhận

---

## 9. Cơ sở các con số trong bộ quy tắc mẫu

Buổi báo cáo ngày 29/10/2026, các thầy hỏi vì sao chọn các con số của quy trình mẫu (#276). Bảng
dưới ghi từng con số: giá trị mẫu, cơ sở chọn, và chỗ đổi trong dữ liệu. **Mọi con số là dữ liệu**
— doanh nghiệp dùng thật đặt lại theo quy chế của mình, không sửa mã. Không có chuẩn quốc tế nào
quy định một con số chung cho mọi nơi: các bộ chuẩn quản lý dịch vụ chỉ yêu cầu hạn đi theo mức ưu
tiên và được thỏa thuận trong cam kết dịch vụ. Cơ sở dưới đây là quy định pháp luật Việt Nam và giá
trị mặc định trong tài liệu chính thức của các nền tảng bàn dịch vụ phổ biến; nguồn ghi ở cuối mục.

**Thời gian — đo bằng giờ làm việc**

| Con số | Giá trị mẫu | Cơ sở | Đổi ở |
|---|---|---|---|
| Lịch làm việc | Thứ Hai–Sáu, 08:00–12:00 và 13:00–17:00 | Bộ luật Lao động 2019, Điều 105 khoản 1: không quá 8 giờ một ngày, 48 giờ một tuần. Mẫu lấy 8 giờ × 5 ngày, nghỉ trưa một giờ | `work_hours` (`infra/seed/03-lich-lam-viec.sql`) |
| Ngày nghỉ lễ 2026 | 11 ngày theo luật + Ngày Văn hóa Việt Nam 24/11 | Điều 112 khoản 1 Bộ luật Lao động 2019; ngày 24/11 theo Nghị quyết 28/2026/QH16 (theo tin báo chí, chưa đối chiếu văn bản gốc) | `holidays` |
| "Một ngày làm việc" | 8 giờ làm việc | Suy từ lịch trên. Đổi lịch thì phải xem lại các con số đổi từ ngày sang giờ ở bảng này | — |

**Hạn xử lý**

| Con số | Giá trị mẫu | Cơ sở | Đổi ở |
|---|---|---|---|
| Hạn chuẩn theo loại | Sự cố thiết bị 8 giờ, Cấp quyền phần mềm 24, Giấy xác nhận nhân sự 48, Đề xuất mua vật tư 72 | Giá trị mẫu: một, ba, sáu, chín ngày làm việc theo độ gấp của loại việc — sự cố làm ngừng việc của người gửi nên xong trong ngày; mua sắm cần báo giá, duyệt chi. Doanh nghiệp tự đặt | `request_types.sla_hours` |
| Hệ số theo mức ưu tiên | Khẩn 50%, Cao 75%, Bình thường 100%, Thấp 150% | Hạn đi theo mức ưu tiên là thông lệ của ma trận ưu tiên trong quản lý sự cố. Ví dụ mẫu trong tài liệu học của Atlassian: Cao 4 giờ, Trung bình 8 giờ, Thấp 12 giờ — với Sự cố thiết bị 8 giờ, hệ số của dự án cho Khẩn 4, Cao 6, Bình thường 8, Thấp 12 giờ | `priorities.sla_factor_percent` |
| Ngưỡng "sắp hết hạn" | 75% hạn | ServiceNow mặc định gửi cảnh báo hạn ở 50% và 75% thời hạn, và khi quá hạn; dự án lấy mốc 75% cho trạng thái "sắp hết hạn" (cảnh báo cuối trước khi quá) | `request_types.sla_warn_percent` |
| Ân hạn khi phân công lại hay mở lại hồ sơ đã quá hạn | Một phần tư hạn chuẩn (Sự cố thiết bị 2 giờ) | Giá trị mẫu, giảng viên hướng dẫn xác nhận giữ: đủ để người mới đọc hồ sơ và bắt tay vào, không đủ dài để che việc trễ. Doanh nghiệp tự đặt | `request_types.sla_grace_hours` |
| Gia hạn | Mỗi lần tối đa 50% hạn gốc, tối đa 2 lần | Giảng viên hướng dẫn chốt giới hạn số lần (08/10), nhóm chốt 50% (15/10), giảng viên xác nhận giữ cả hai. Hai lần × 50% nghĩa là hạn tối đa gấp đôi hạn gốc — vượt nữa thì nên là hồ sơ khác | `request_types.sla_extension_max_percent`, `sla_extension_max_count` |

**Hạn chờ để hệ thống tự đi**

| Con số | Giá trị mẫu | Cơ sở | Đổi ở |
|---|---|---|---|
| Tự đóng hồ sơ *Hoàn tất* khi người gửi không xác nhận | 24 giờ làm việc (3 ngày), báo trước 8 giờ | Mẫu dịch vụ CNTT của Jira Service Management tự đóng yêu cầu ba ngày làm việc sau khi nhân viên giải quyết. Zendesk mặc định đóng sau bốn ngày; ServiceNow cho đặt số ngày | `transitions.auto_after_hours`, `warn_before_hours` (cạnh `auto-close`) |
| Tự đóng khi người gửi không bổ sung thông tin | 40 giờ làm việc (5 ngày), nhắc từ giờ thứ 16 | Mẫu tự động hóa của Atlassian khép yêu cầu ở trạng thái chờ khách hàng khi khách không cập nhật trong 5 ngày; Zendesk gợi ý nhắc lần đầu sau khoảng 4 ngày chờ | cạnh `auto-close-no-info` |
| Tự trả về điều phối khi phòng ban không xác duyệt | 24 giờ làm việc (3 ngày), báo trước 4 giờ | Giảng viên hướng dẫn chốt "3 ngày làm việc" (08/10) và xác nhận giữ; cùng độ dài với hạn tự đóng *Hoàn tất* ở trên | cạnh `auto-return` |

**Giới hạn lặp lại**

| Con số | Giá trị mẫu | Cơ sở | Đổi ở |
|---|---|---|---|
| Số lần mở lại | Tối đa 2 lần một hồ sơ | Giảng viên hướng dẫn chốt (08/10) và xác nhận giữ. Các tổng hợp chỉ số bàn dịch vụ thường lấy tỉ lệ hồ sơ bị mở lại khoảng 5% làm mục tiêu — mở lại là ngoại lệ, mở lại lần thứ ba thường là việc khác, nên tạo hồ sơ mới liên kết hồ sơ cũ. Số liệu này đến từ nguồn thứ cấp, chưa đối chiếu được báo cáo gốc | `request_types.reopen_max_count` |
| Cửa sổ mở lại sau khi đóng | 56 giờ làm việc (7 ngày) | Giảng viên hướng dẫn chốt (08/10) và xác nhận giữ | `transitions.reopen_window_hours` (cạnh `reopen-after-close`) |
| Hỏi lại tiến độ | Sau khi phòng ban đã trả lời, hoặc quá 4 giờ | Giá trị mẫu (24/09): nửa ngày làm việc, để số lần phòng ban bị hối mà tầng I đếm không bị thổi phồng | `message_kinds.reask_after_hours` |

**Quy trình mẫu thứ hai — đề xuất mua sắm duyệt hai cấp** (#376, #397)

| Con số | Giá trị mẫu | Cơ sở | Đổi ở |
|---|---|---|---|
| Hạn mỗi cấp duyệt | 16 giờ làm việc (2 ngày) | Giá trị mẫu, giảng viên hướng dẫn xác nhận giữ. Mỗi cấp chỉ xem đề xuất và quyết định, không phải làm việc như phòng xử lý, nên hạn ngắn hơn các loại của quy trình đầu; hai cấp cộng lại 4 ngày làm việc | `request_types.sla_hours` (loại `purchase-request`, `infra/seed/06-quy-trinh-mua-sam.sql`) |
| Ngưỡng sang cấp duyệt thứ hai | 5.000.000 đồng | Giá trị mẫu, giảng viên hướng dẫn xác nhận giữ: dưới ngưỡng trưởng phòng duyệt là xong, từ ngưỡng trở lên mới sang cấp hai. Doanh nghiệp đặt theo quy chế chi tiêu nội bộ của mình | `transition_conditions.value` (trường `so-tien`, `infra/seed/07-dieu-kien-mua-sam.sql`) |
| Ân hạn | 4 giờ làm việc | Cùng quy tắc một phần tư hạn như quy trình đầu | `request_types.sla_grace_hours` |
| Gia hạn, mở lại | Không cho | Đề xuất đã kết thúc thì người đề xuất tạo đề xuất mới | `request_types.sla_extension_max_count`, `reopen_max_count` |

**Nguồn** (mở ngày 01/11/2026)

- Bộ luật Lao động số 45/2019/QH14, Điều 105 và Điều 112 — https://dulieuphapluat.vn/van-ban/lao-dong/bo-luat-lao-dong-2019-45716
- Ngày Văn hóa Việt Nam 24/11 — https://ngoisao.vn/theo-dong-su-kien/tin-nong-trong-ngay/tu-01-7-2026-nguoi-lao-dong-chinh-thuc-co-them-1-ngay-nghi-huong-nguyen-luong-ai-cung-can-phai-biet-d487508.html
- Jira Service Management, *Auto-close resolved service requests* — https://support.atlassian.com/jira-service-management-cloud/docs/auto-close-resolved-service-requests/
- Atlassian, mẫu tự động hóa *Auto-close Jira issues* — https://www.atlassian.com/software/jira/automation-template-library/auto-close-jira-issues
- Atlassian Community, bài học *Configure SLAs to manage service quality goals* — https://community.atlassian.com/learning/lesson/configure-slas-to-manage-service-quality-goals
- ServiceNow, *SLA notifications* (bản Australia) — https://www.servicenow.com/docs/r/QykF2iRSIs6VXztArCSo3w/51ukburjOhboUBChIEhkYQ
- ServiceNow, *Configure incidents to close automatically* (bản Yokohama) — https://www.servicenow.com/docs/r/Mr7qUatbFXax1_h~z60rmA/PmIulm8Zy6AxrGNFq0hVuw
- Zendesk, *What is the difference between a solved ticket and a closed ticket?* — https://support.zendesk.com/hc/en-us/articles/4408887712154-What-is-the-difference-between-a-solved-ticket-and-a-closed-ticket
- Zendesk, *Workflow recipe: Sending automated ticket reminders to customers* — https://support.zendesk.com/hc/en-us/articles/4408832749210-Workflow-recipe-Sending-automated-ticket-reminders-to-customers
- Tỉ lệ mở lại: tổng hợp chỉ số bàn dịch vụ — https://www.givainc.com/blog/ticket-reopen-rate-causes/

Con số không có nguồn ngành là giá trị mẫu giảng viên hướng dẫn đã xác nhận giữ. Doanh nghiệp dùng thật
đặt lại theo quy chế của mình, bắt đầu từ biểu đồ "Thời gian xử lý trung vị theo loại yêu cầu" — biểu đồ đặt
thời gian thực tế cạnh hạn chuẩn của từng loại.
