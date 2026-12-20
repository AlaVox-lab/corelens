# Nhật ký thay đổi

Toàn bộ thay đổi đáng chú ý của dự án được ghi trong tệp này.

Định dạng dựa trên Keep a Changelog, số phiên bản tuân thủ Semantic Versioning.
Nội dung được sinh tự động từ lịch sử commit theo chuẩn Conventional Commits.

## [2.1.0] - 2026-12-20

### Kiểm thử

- **infra:** Đo tải cụm mặc định và ghi sức chứa đã đo ([#597](https://github.com/AlaVox-lab/corelens/issues/597)) ([d029ebe](https://github.com/AlaVox-lab/corelens/commit/d029ebed410ab66ef34132f3ac2fa05e174fdf99))

### Sửa lỗi

- **i-mining:** Khuyến nghị thôi sinh lại mãi khi có hồ sơ mở ([#596](https://github.com/AlaVox-lab/corelens/issues/596)) ([d65c36a](https://github.com/AlaVox-lab/corelens/commit/d65c36a3659e3e75cf4c5388ff8c9b61d021ce14))

### Tích hợp liên tục

- **ci:** Quét lỗ hổng và sinh SBOM cho bốn ảnh tự dựng ([#599](https://github.com/AlaVox-lab/corelens/issues/599)) ([a04536d](https://github.com/AlaVox-lab/corelens/commit/a04536dd59507c54a85e16de22b7c71254a6245a))

### Tính năng mới

- **p-workflow:** Khóa lạc quan theo phiên bản hồ sơ ([#601](https://github.com/AlaVox-lab/corelens/issues/601)) ([acece1d](https://github.com/AlaVox-lab/corelens/commit/acece1dd2d11f06d67c5d59d05bae97a8f86094e))
- **infra:** Cấu hình số tiến trình và bể kết nối của dịch vụ ([#603](https://github.com/AlaVox-lab/corelens/issues/603)) ([d4b7818](https://github.com/AlaVox-lab/corelens/commit/d4b781894c69d55ec434a5aac7b07ca6779ae470))

## [2.0.1] - 2026-12-04

### Sửa lỗi

- **i-mining:** Gọi rõ hồ sơ chưa chuyển về phòng nào ([#578](https://github.com/AlaVox-lab/corelens/issues/578)) ([5632a79](https://github.com/AlaVox-lab/corelens/commit/5632a7993fd364a4e31c3b4894ac1ed6c7836a47))
- **h-portal:** Sửa liên kết đỏ ở kho tri thức và lỗi hiển thị ([#580](https://github.com/AlaVox-lab/corelens/issues/580)) ([91c6052](https://github.com/AlaVox-lab/corelens/commit/91c605229a5e8f48bedf71c15367d6706064ba4c))
- **h-auth:** Phép kiểm HTTPS của OIDC bám theo cấu hình ([#584](https://github.com/AlaVox-lab/corelens/issues/584)) ([77e86ad](https://github.com/AlaVox-lab/corelens/commit/77e86ad57bb11068e6826dc973f87d74bef8e7e5))
- **p-workflow:** Chép bộ quy tắc giữ cả điều kiện trên cạnh ([#586](https://github.com/AlaVox-lab/corelens/issues/586)) ([2a06ad4](https://github.com/AlaVox-lab/corelens/commit/2a06ad44c904f3327261b71ab3fab11d06560148))

### Tài liệu

- **docs:** Cấu hình máy tối thiểu và xác nhận của giảng viên ([#575](https://github.com/AlaVox-lab/corelens/issues/575)) ([75d01db](https://github.com/AlaVox-lab/corelens/commit/75d01db2f4a86cc5347325138553e9525e4ca7db))
- **docs:** Tên đội và trường dự thi trong README ([#576](https://github.com/AlaVox-lab/corelens/issues/576)) ([dd13cc9](https://github.com/AlaVox-lab/corelens/commit/dd13cc9621334a53d070e6dc38442ade8a582277))
- **docs:** Cập nhật bảng đối chiếu đề thi và số nhóm API lõi ([#582](https://github.com/AlaVox-lab/corelens/issues/582)) ([c8d4ce2](https://github.com/AlaVox-lab/corelens/commit/c8d4ce2e28a39c1300422d367f93aa0c4c8c5662))
- **docs:** Lệnh soát một cửa đổi trạng thái bỏ dòng chú thích ([#588](https://github.com/AlaVox-lab/corelens/issues/588)) ([16e8092](https://github.com/AlaVox-lab/corelens/commit/16e809210b7ade989df7db910cb76eb5e01e946c))
- **docs:** Trang giới thiệu và trang Tải về cho trang tài liệu ([#590](https://github.com/AlaVox-lab/corelens/issues/590)) ([cdc2af5](https://github.com/AlaVox-lab/corelens/commit/cdc2af5cfef66a44ceb22b036e09a52c45687421))

## [2.0.0] - 2026-11-27

### Tài liệu

- **docs:** Sơ đồ kiến trúc và phần đầu căn giữa trong README ([#570](https://github.com/AlaVox-lab/corelens/issues/570)) ([bcd7d04](https://github.com/AlaVox-lab/corelens/commit/bcd7d04a2036de3e482a14ee487cced209ab60e3))

### Tính năng mới

- **h-portal:** Bố cục trang hồ sơ, ngăn xem nhanh và tên vai ([#567](https://github.com/AlaVox-lab/corelens/issues/567)) ([8bb4b25](https://github.com/AlaVox-lab/corelens/commit/8bb4b25f7687cd0d7295a90d2f815a8ad68ecf46))
- **h-portal:** Bảng Kanban cho hàng đợi điều phối ([#569](https://github.com/AlaVox-lab/corelens/issues/569)) ([c9e9ec2](https://github.com/AlaVox-lab/corelens/commit/c9e9ec2f6922aa0e2f3a7fcaad4f717646ca0bbe))
- **h-portal:** Màn Hệ thống hai cột và tầng nền chế độ tối ([#571](https://github.com/AlaVox-lab/corelens/issues/571)) ([7a829bf](https://github.com/AlaVox-lab/corelens/commit/7a829bfe58b3dddf9c420a2913fb12fc3bb1f94b))

## [1.8.1] - 2026-11-26

### Sửa lỗi

- **infra:** Bảng Xem lại, số phiên bản, khóa Wiki và tóm tắt API ([#554](https://github.com/AlaVox-lab/corelens/issues/554)) ([c261083](https://github.com/AlaVox-lab/corelens/commit/c2610835d2ae68131c3c8d0d040ce6ed467bcfd5))
- **h-portal:** Biểu mẫu gửi, gợi ý tương tự và câu chữ hồ sơ ([#558](https://github.com/AlaVox-lab/corelens/issues/558)) ([bfbbf13](https://github.com/AlaVox-lab/corelens/commit/bfbbf13aef6a56ebc261afca97905accbb1039d4))
- **h-portal:** Khuyến nghị dự phòng, gợi ý tương tự và nút chính ([#562](https://github.com/AlaVox-lab/corelens/issues/562)) ([af10260](https://github.com/AlaVox-lab/corelens/commit/af1026061be797616dec3a363e48469567030f0d))

### Tính năng mới

- **h-portal:** Logo Corelens cho cổng, tài liệu và đăng nhập ([#553](https://github.com/AlaVox-lab/corelens/issues/553)) ([9352048](https://github.com/AlaVox-lab/corelens/commit/9352048d11fb422047d8ee051ebf0d552818283c))

## [1.8.0] - 2026-11-24

### Công việc phụ trợ

- **d-analytics:** Dữ liệu trình diễn đọc như doanh nghiệp thật ([#543](https://github.com/AlaVox-lab/corelens/issues/543)) ([fa8841f](https://github.com/AlaVox-lab/corelens/commit/fa8841f9f36281e44cfec348bed2056ff600687f))

### Kiểm thử

- **ci:** Bài Hồ sơ của tôi tìm hồ sơ thay vì dò trang đầu ([#548](https://github.com/AlaVox-lab/corelens/issues/548)) ([464650e](https://github.com/AlaVox-lab/corelens/commit/464650e4ea520596a47105f18edd97536844a977))

### Sửa lỗi

- **h-portal:** Khởi tạo kho tri thức chịu được gói ngôn ngữ hỏng ([#537](https://github.com/AlaVox-lab/corelens/issues/537)) ([e3da2cf](https://github.com/AlaVox-lab/corelens/commit/e3da2cf3bccc33032fbecdf5bcf20062af0d4f8c))
- **h-portal:** Ngăn xem nhanh không che bảng, gom mã nguồn AGPL ([#542](https://github.com/AlaVox-lab/corelens/issues/542)) ([8c91c29](https://github.com/AlaVox-lab/corelens/commit/8c91c296b954ac5fcd88de5f37e4b81c85b390aa))
- **infra:** Tên hiển thị Corelens ở thư, đăng nhập và tài liệu ([#544](https://github.com/AlaVox-lab/corelens/issues/544)) ([cd92d16](https://github.com/AlaVox-lab/corelens/commit/cd92d162a4fd02267ba8fe75a001ed812227d3b7))

### Tài liệu

- README gọn, chuyển hướng dẫn cài sang trang tài liệu ([#536](https://github.com/AlaVox-lab/corelens/issues/536)) ([8b89fb3](https://github.com/AlaVox-lab/corelens/commit/8b89fb39bf26aff007af9e21cf98aad37495b6cd))
- **state:** Ghi đợt tám Giai đoạn 6 trước v1.8.0 ([#545](https://github.com/AlaVox-lab/corelens/issues/545)) ([a5112c1](https://github.com/AlaVox-lab/corelens/commit/a5112c19181471e018d9b1db4f4bff512c033b2c))

### Tính năng mới

- **p-workflow:** Khóa trùng lặp Idempotency-Key cho lệnh lõi ([#532](https://github.com/AlaVox-lab/corelens/issues/532)) ([53f7b46](https://github.com/AlaVox-lab/corelens/commit/53f7b4686116117b8483837f16fdd00977d91f7a))
- **h-auth:** Nhật ký kiểm toán truy cập dữ liệu cá nhân ([#533](https://github.com/AlaVox-lab/corelens/issues/533)) ([6b1e869](https://github.com/AlaVox-lab/corelens/commit/6b1e8691ac97656cbe09f20404a2923c556c3663))

## [1.7.0] - 2026-11-23

### Sửa lỗi

- **p-workflow:** Nhãn mốc dòng thời gian theo đúng cạnh đã đi ([#527](https://github.com/AlaVox-lab/corelens/issues/527)) ([7b7b038](https://github.com/AlaVox-lab/corelens/commit/7b7b038a2a39e9f66248b3e75063c098d5c07956))

### Tài liệu

- **state:** Ghi đợt bảy Giai đoạn 6 trước v1.7.0 ([#528](https://github.com/AlaVox-lab/corelens/issues/528)) ([e798379](https://github.com/AlaVox-lab/corelens/commit/e7983796404b428d42465a19c35f736a94199012))

### Tính năng mới

- **p-workflow:** Thao tác hàng loạt trên hàng đợi điều phối ([#524](https://github.com/AlaVox-lab/corelens/issues/524)) ([bf1dc5c](https://github.com/AlaVox-lab/corelens/commit/bf1dc5c2842997c3da9537f0c7d2a01a7e1f7bc9))
- **h-portal:** Đánh giá mức hài lòng khi người gửi xác nhận đạt ([#525](https://github.com/AlaVox-lab/corelens/issues/525)) ([17ed8ce](https://github.com/AlaVox-lab/corelens/commit/17ed8ce47af6543b0a010c38c6b27ed0d2e2caae))

## [1.6.0] - 2026-11-23

### Công việc phụ trợ

- **docs:** Cập nhật danh sách thành viên nhóm ([#513](https://github.com/AlaVox-lab/corelens/issues/513)) ([37076dd](https://github.com/AlaVox-lab/corelens/commit/37076dd5259d9c423fecc7cf299144a2c1a3ffae))

### Kiểm thử

- **p-workflow:** Kiểm thử dựa trên tính chất cho máy trạng thái ([#519](https://github.com/AlaVox-lab/corelens/issues/519)) ([bb69ab3](https://github.com/AlaVox-lab/corelens/commit/bb69ab3cc7a41c925c71d1b7642509cc253011b8))

### Sửa lỗi

- **h-portal:** Sửa lỗi tiếp cận WCAG 2.1 AA trên các màn chính ([#517](https://github.com/AlaVox-lab/corelens/issues/517)) ([cab8f35](https://github.com/AlaVox-lab/corelens/commit/cab8f352b541aca10ca6efa2a61c00f01cd31f61))

### Tài liệu

- **state:** Ghi đợt sáu Giai đoạn 6 trước v1.6.0 ([#520](https://github.com/AlaVox-lab/corelens/issues/520)) ([210f4e6](https://github.com/AlaVox-lab/corelens/commit/210f4e6e0c13f76fd1ea9191c86f0e803cb14158))

### Tính năng mới

- **i-mining:** Hiện bước lệch quy trình trên trang hồ sơ ([#515](https://github.com/AlaVox-lab/corelens/issues/515)) ([5ae5933](https://github.com/AlaVox-lab/corelens/commit/5ae59338dfc8296b2f466e0d971bf7e88ced1973))
- **p-workflow:** API lõi trả lý do cạnh không đi được ([#518](https://github.com/AlaVox-lab/corelens/issues/518)) ([fd3806b](https://github.com/AlaVox-lab/corelens/commit/fd3806b8bec37840ba4dd4d698dc0a0f1f364137))

## [1.5.1] - 2026-11-19

### Công việc phụ trợ

- **docs:** Đổi tên hiển thị dự án thành Corelens ([#509](https://github.com/AlaVox-lab/corelens/issues/509)) ([e16a392](https://github.com/AlaVox-lab/corelens/commit/e16a392875abb7565d9183cb27258b017178d887))

## [1.5.0] - 2026-11-19

### Công việc phụ trợ

- **ci:** Dọn cấu hình CI, ghim action và ngoại lệ giấy phép ([#503](https://github.com/AlaVox-lab/corelens/issues/503)) ([79d69f3](https://github.com/AlaVox-lab/corelens/commit/79d69f3b6ae9c19feaf0c67542d4678969fae9a8))

### Kiểm thử

- **h-portal:** E2e cho Kanban, webhook và thời gian thực ([#499](https://github.com/AlaVox-lab/corelens/issues/499)) ([710049b](https://github.com/AlaVox-lab/corelens/commit/710049b8213523f63ab1896c23f1e3a2f78d5f5c))

### Sửa lỗi

- **d-analytics:** Webhook theo trigger, gửi ngoài giao dịch ([#500](https://github.com/AlaVox-lab/corelens/issues/500)) ([d4d0f2f](https://github.com/AlaVox-lab/corelens/commit/d4d0f2fb11b4fb03afc0fb6a2f5a73be77b7aa3e))

### Tài liệu

- **d-schema:** Sinh từ điển dữ liệu tự động từ mô hình ([#501](https://github.com/AlaVox-lab/corelens/issues/501)) ([c2dfe8b](https://github.com/AlaVox-lab/corelens/commit/c2dfe8b29ff1e576cf9154279358500ef0221afb))
- **state:** Ghi đợt năm Giai đoạn 6 trước v1.5.0 ([#505](https://github.com/AlaVox-lab/corelens/issues/505)) ([aa7c724](https://github.com/AlaVox-lab/corelens/commit/aa7c724dc89af51670c9508a94c5536bbb4fbaa5))

### Tính năng mới

- **h-portal:** Mở biểu mẫu gửi với loại chọn sẵn qua ?loai= ([#495](https://github.com/AlaVox-lab/corelens/issues/495)) ([d2151e2](https://github.com/AlaVox-lab/corelens/commit/d2151e2bdfc7724a5f992720c4068e515e57ac53))
- **d-analytics:** Tìm hồ sơ cả trong nội dung mô tả, không dấu ([#496](https://github.com/AlaVox-lab/corelens/issues/496)) ([503c5f9](https://github.com/AlaVox-lab/corelens/commit/503c5f92d68d56fde5440f07b9411221a7df9650))
- **d-analytics:** Biểu đồ vi phạm theo loại, ghi đè theo tuần ([#497](https://github.com/AlaVox-lab/corelens/issues/497)) ([15b77e9](https://github.com/AlaVox-lab/corelens/commit/15b77e948876fedd0b80ba7230cdcbd0c5acdecd))
- **d-analytics:** Thời gian chờ theo trạng thái trên Superset ([#498](https://github.com/AlaVox-lab/corelens/issues/498)) ([392b937](https://github.com/AlaVox-lab/corelens/commit/392b93778fc54e77e02dfdeb51b8949daa2716b5))
- **d-analytics:** Xuất nhật ký sự kiện chuẩn XES ([#502](https://github.com/AlaVox-lab/corelens/issues/502)) ([98cb94a](https://github.com/AlaVox-lab/corelens/commit/98cb94ad3d23d860e79126617a4e8cace78b0099))
- **i-rag:** Thẻ gợi ý điều phối kèm hồ sơ tương tự ([#504](https://github.com/AlaVox-lab/corelens/issues/504)) ([c800a29](https://github.com/AlaVox-lab/corelens/commit/c800a292a493539536d6e5726af84da415fb5e9d))

## [1.4.0] - 2026-11-18

### Công việc phụ trợ

- **ci:** Cấu hình pre-commit chạy kiểm tra của CI trên máy ([#485](https://github.com/AlaVox-lab/corelens/issues/485)) ([a48eb0f](https://github.com/AlaVox-lab/corelens/commit/a48eb0f5389f4dbb2b14387688086530c02fdb19))

### Sửa lỗi

- **d-analytics:** In tiếng Việt trên Windows ở hai kịch bản ([#474](https://github.com/AlaVox-lab/corelens/issues/474)) ([616822e](https://github.com/AlaVox-lab/corelens/commit/616822e92cf6a80c0eee07f1777c46ce89d9346e))
- **infra:** Kiem_nang_cap báo lỗi dễ hiểu và nhận cờ cụm thử ([#476](https://github.com/AlaVox-lab/corelens/issues/476)) ([e7ad345](https://github.com/AlaVox-lab/corelens/commit/e7ad345412341db43b7be7904920c34f970004c1))

### Tài liệu

- **docs:** Nêu yêu cầu Python cho các kịch bản tiện ích ([#475](https://github.com/AlaVox-lab/corelens/issues/475)) ([9fd99d4](https://github.com/AlaVox-lab/corelens/commit/9fd99d406b815f324b54e875419f8a9e08a05902))
- **docs:** Thêm CITATION.cff và .editorconfig ([#487](https://github.com/AlaVox-lab/corelens/issues/487)) ([3ba60a7](https://github.com/AlaVox-lab/corelens/commit/3ba60a7a804292950eeae910f481064c2e915b40))
- **docs:** Đối soát dependencies.md với tệp khai báo ([#469](https://github.com/AlaVox-lab/corelens/issues/469)) ([5960d8c](https://github.com/AlaVox-lab/corelens/commit/5960d8cecf16427c1da6b8b2fdba4c28cfc001d4))
- **docs:** Đưa đặc tả OpenAPI của lõi vào kho ([#482](https://github.com/AlaVox-lab/corelens/issues/482)) ([c27ea38](https://github.com/AlaVox-lab/corelens/commit/c27ea38030d5f6b8b6ac656261b2ac44396645b8))
- **state:** Ghi đợt bốn Giai đoạn 6 trước v1.4.0 ([#488](https://github.com/AlaVox-lab/corelens/issues/488)) ([3b7cc86](https://github.com/AlaVox-lab/corelens/commit/3b7cc863e8f58fac3a2858d302f9d694ebb35bf5))

### Tích hợp liên tục

- **ci:** Nâng checkout và setup-node lên v5 (Node 24) ([#478](https://github.com/AlaVox-lab/corelens/issues/478)) ([4a2950a](https://github.com/AlaVox-lab/corelens/commit/4a2950a2ea9598337a2dfd0b49563c8971fee044))
- **ci:** Kiểm tệp Compose cho từng hồ sơ tùy chọn ([#467](https://github.com/AlaVox-lab/corelens/issues/467)) ([96086c5](https://github.com/AlaVox-lab/corelens/commit/96086c583a923dee0be8be36019cb770f4aca996))
- **ci:** Kiểm liên kết nội bộ hỏng trong tài liệu ([#468](https://github.com/AlaVox-lab/corelens/issues/468)) ([f25d6b5](https://github.com/AlaVox-lab/corelens/commit/f25d6b5037e4a4077090a4ac63e947fe035b57cd))
- **ci:** Quét giấy phép phụ thuộc bắc cầu ([#470](https://github.com/AlaVox-lab/corelens/issues/470)) ([30150c5](https://github.com/AlaVox-lab/corelens/commit/30150c5a5a7b672c112626f62ae3a42aa7a64000))

## [1.3.0] - 2026-11-18

### Kiểm thử

- **ci:** Bỏ đỏ giả khi cụm có sẵn hồ sơ trình diễn ([#461](https://github.com/AlaVox-lab/corelens/issues/461)) ([bdbd35e](https://github.com/AlaVox-lab/corelens/commit/bdbd35e00337e08731b604a9c5b37decf5095ffc))

### Tài liệu

- **docs:** Giải thích mọi biến cấu hình của .env.example ([#455](https://github.com/AlaVox-lab/corelens/issues/455)) ([998957e](https://github.com/AlaVox-lab/corelens/commit/998957eb8dc235b3f2660525e76191a5e6eb4923))
- **docs:** Cập nhật CLAUDE.md theo trạng thái kho hiện tại ([#456](https://github.com/AlaVox-lab/corelens/issues/456)) ([0fc8884](https://github.com/AlaVox-lab/corelens/commit/0fc88849422824d77dc3dadfd7d61b0dafbbc31f))
- **docs:** Dẫn thẳng tới LICENSE và NOTICE ở đầu hai README ([#458](https://github.com/AlaVox-lab/corelens/issues/458)) ([87ab890](https://github.com/AlaVox-lab/corelens/commit/87ab8902e1e5c64767f5716e0ceca51fc45af066))
- **docs:** Đổi mẫu báo lỗi và đề xuất sang dạng biểu mẫu ([#459](https://github.com/AlaVox-lab/corelens/issues/459)) ([1104dac](https://github.com/AlaVox-lab/corelens/commit/1104dac60ad57e611d3131f96a3aaa91c27157e6))
- **docs:** Ghi rõ bước nâng cấp từ v1.0.0 theo đúng thứ tự ([#462](https://github.com/AlaVox-lab/corelens/issues/462)) ([3dfb420](https://github.com/AlaVox-lab/corelens/commit/3dfb4208c716b4d7d993c22b7a77e4776b3515ca))
- **state:** Ghi đợt ba Giai đoạn 6 trước v1.3.0 ([#463](https://github.com/AlaVox-lab/corelens/issues/463)) ([5ebdd86](https://github.com/AlaVox-lab/corelens/commit/5ebdd86d9a7e96063671fe658f2cfc0689fa7842))

### Tích hợp liên tục

- **ci:** Kiểm header giấy phép cả trên tệp cấu hình ([#454](https://github.com/AlaVox-lab/corelens/issues/454)) ([724f1df](https://github.com/AlaVox-lab/corelens/commit/724f1dfe0065ecb76d1ce75f126a8f2d78fab7fe))
- **ci:** Kiểm chuẩn tiêu đề pull request và lịch sử commit ([#457](https://github.com/AlaVox-lab/corelens/issues/457)) ([7dd1ff0](https://github.com/AlaVox-lab/corelens/commit/7dd1ff073d40e07109faf6caa65aff641386db78))

### Tính năng mới

- **p-rules:** Thêm ngày nghỉ lễ năm 2027 vào lịch làm việc mẫu ([#460](https://github.com/AlaVox-lab/corelens/issues/460)) ([14fb0c2](https://github.com/AlaVox-lab/corelens/commit/14fb0c2fcf3012f2358e78b71bc09c80bc4b85e4))

## [1.2.0] - 2026-11-17

### Tài liệu

- **docs:** Thêm kịch bản trình diễn chung kết ([#400](https://github.com/AlaVox-lab/corelens/issues/400)) ([85c4ead](https://github.com/AlaVox-lab/corelens/commit/85c4ead976df13fe0b272826b0f19cdbb6dd1894))
- **state:** Ghi đợt hai Giai đoạn 6 trước v1.2.0 ([#407](https://github.com/AlaVox-lab/corelens/issues/407)) ([3389623](https://github.com/AlaVox-lab/corelens/commit/3389623b81201471872e9355c82d107b760ca0cd))

### Tính năng mới

- **p-workflow:** Điều kiện trên cạnh cho động cơ luồng công việc ([#398](https://github.com/AlaVox-lab/corelens/issues/398)) ([87b693b](https://github.com/AlaVox-lab/corelens/commit/87b693bf3be5d49e0e61f0c2d36aa82565053efa))
- **p-workflow:** Xuất quy trình ra BPMN 2.0 ([#406](https://github.com/AlaVox-lab/corelens/issues/406)) ([819ed19](https://github.com/AlaVox-lab/corelens/commit/819ed19309f267d9dabf6304f9303f873b1c01d4))
- **h-portal:** Quản lý webhook trên màn Hệ thống ([#402](https://github.com/AlaVox-lab/corelens/issues/402)) ([c9eddef](https://github.com/AlaVox-lab/corelens/commit/c9eddefaa658b7c38610e95b2867204c2e90853f))
- **h-portal:** Bảng Kanban cho buồng lái phòng ban ([#404](https://github.com/AlaVox-lab/corelens/issues/404)) ([9ff4d1d](https://github.com/AlaVox-lab/corelens/commit/9ff4d1d45b227d8438718c043e2259acb3433489))

## [1.1.0] - 2026-11-17

### Tài liệu

- **state:** Cập nhật trạng thái tới v1.0.0 ([#375](https://github.com/AlaVox-lab/corelens/issues/375)) ([7ea976f](https://github.com/AlaVox-lab/corelens/commit/7ea976f23794a0192f439e1823247974d24b6390))
- Bổ sung cách xử lý container tạo dở sau lỗi trùng cổng ([#386](https://github.com/AlaVox-lab/corelens/issues/386)) ([4032a74](https://github.com/AlaVox-lab/corelens/commit/4032a7456b702572b0b45df480ddeb0c1d649015))
- **state:** Cập nhật trạng thái Giai đoạn 6 trước v1.1.0 ([#393](https://github.com/AlaVox-lab/corelens/issues/393)) ([8f5ece7](https://github.com/AlaVox-lab/corelens/commit/8f5ece71ca98e4158a260dddc2b3502cabf974d3))

### Tích hợp liên tục

- **ci:** Linter, e2e, trang tài liệu Pages và README tiếng Anh ([#392](https://github.com/AlaVox-lab/corelens/issues/392)) ([1975212](https://github.com/AlaVox-lab/corelens/commit/19752128433e95c7cefdfc6da7a8ab88487921fd))

### Tính năng mới

- **p-workflow:** Engine chạy nhiều quy trình, siết realm mẫu ([#384](https://github.com/AlaVox-lab/corelens/issues/384)) ([476b8e3](https://github.com/AlaVox-lab/corelens/commit/476b8e3a7f9994637292986b0140023b1da82328))
- **d-analytics:** Lưu trữ lạnh theo tháng và phả hệ dữ liệu ([#389](https://github.com/AlaVox-lab/corelens/issues/389)) ([dca4560](https://github.com/AlaVox-lab/corelens/commit/dca45600700fba3e4222360c80669da966b5050e))
- **h-portal:** Cập nhật thời gian thực bằng Server-Sent Events ([#388](https://github.com/AlaVox-lab/corelens/issues/388)) ([b9b4bf8](https://github.com/AlaVox-lab/corelens/commit/b9b4bf80fdc45fbe469cc49cc0fd41c39a4c8476))
- **d-analytics:** Truyền phát sự kiện ra ngoài bằng webhook ([#391](https://github.com/AlaVox-lab/corelens/issues/391)) ([a70abb6](https://github.com/AlaVox-lab/corelens/commit/a70abb6c77e8c3d66f6201ae19f31394b31588d1))

## [1.0.0] - 2026-11-15

### Tính năng mới

- **infra:** Thêm cổng API và xác thực hai lớp theo đề thi ([#370](https://github.com/AlaVox-lab/corelens/issues/370)) ([d5fe524](https://github.com/AlaVox-lab/corelens/commit/d5fe524aba3a4b2a72c5a8739ec9d0b8f68500c7))
- **p-workflow:** Tách nền tảng lõi khỏi ứng dụng minh họa ([#371](https://github.com/AlaVox-lab/corelens/issues/371)) ([dc7e683](https://github.com/AlaVox-lab/corelens/commit/dc7e6836959325ba95a14d5269e2c03ccc9913e6))

## [0.16.0] - 2026-11-14

### Tính năng mới

- **h-portal:** Kho tri thức đăng nhập một lần, gợi ý bài viết ([#359](https://github.com/AlaVox-lab/corelens/issues/359)) ([bf1675f](https://github.com/AlaVox-lab/corelens/commit/bf1675f53ab2bda145edce3dbd52cfb19dcdbddf))

## [0.15.0] - 2026-11-13

### Tính năng mới

- **p-rules:** Quản trị cấu hình, ủy quyền, sao lưu tay ([#355](https://github.com/AlaVox-lab/corelens/issues/355)) ([1487310](https://github.com/AlaVox-lab/corelens/commit/14873104213ee757c84940640c461df6d5066026))

## [0.14.0] - 2026-11-12

### Tài liệu

- **state:** Cập nhật trạng thái tới v0.13.0 và khép Giai đoạn 4 ([#350](https://github.com/AlaVox-lab/corelens/issues/350)) ([97659ec](https://github.com/AlaVox-lab/corelens/commit/97659ecd22df7c794b04201bdf3c043039777544))

### Tính năng mới

- **infra:** Thông báo thư, kiểm tệp đính kèm, quan sát vận hành ([#351](https://github.com/AlaVox-lab/corelens/issues/351)) ([abf2ce8](https://github.com/AlaVox-lab/corelens/commit/abf2ce8d98a7e7bc8fd0f044b2c9490eb6d5ee42))

## [0.13.0] - 2026-11-11

### Tính năng mới

- **i-rag:** Gợi ý người xử lý, hồ sơ tương tự và khuyến nghị ([#346](https://github.com/AlaVox-lab/corelens/issues/346)) ([ac7f5b0](https://github.com/AlaVox-lab/corelens/commit/ac7f5b04c6adc380f1f9b059769e553d735ab952))

## [0.12.0] - 2026-11-11

### Tài liệu

- Mô hình nhiều giấy phép cho dịch vụ khai phá quy trình ([#341](https://github.com/AlaVox-lab/corelens/issues/341)) ([43fffb8](https://github.com/AlaVox-lab/corelens/commit/43fffb851ddc555bdf083f92efa437f4e57a9790))

### Tính năng mới

- **i-classify:** Mô hình ngôn ngữ cục bộ và gợi ý phân loại ([#342](https://github.com/AlaVox-lab/corelens/issues/342)) ([c2178e1](https://github.com/AlaVox-lab/corelens/commit/c2178e1322fbc40e031687704246db77e4479cd4))

## [0.11.0] - 2026-11-10

### Tính năng mới

- **i-mining:** Dịch vụ khai phá quy trình thực tế từ nhật ký ([#335](https://github.com/AlaVox-lab/corelens/issues/335)) ([02d19ef](https://github.com/AlaVox-lab/corelens/commit/02d19ef24df9f8d90e962df0475d4258943755f8))
- **i-mining:** Màn quy trình thực tế trong mục Báo cáo ([#336](https://github.com/AlaVox-lab/corelens/issues/336)) ([4e9f9f8](https://github.com/AlaVox-lab/corelens/commit/4e9f9f896444003f4063412f6bb2ed322e9a324c))

## [0.10.0] - 2026-11-09

### Kiểm thử

- Đưa công cụ kiểm chứng vào kho để người khác chạy lại ([#331](https://github.com/AlaVox-lab/corelens/issues/331)) ([51bf37c](https://github.com/AlaVox-lab/corelens/commit/51bf37cfa78046ba93d2f1f9e89168665b8ad684))

### Tính năng mới

- **i-classify:** Thẻ gợi ý có xác nhận và đo tỷ lệ ghi đè ([#328](https://github.com/AlaVox-lab/corelens/issues/328)) ([53af88b](https://github.com/AlaVox-lab/corelens/commit/53af88babc38cdda5b1a5264bacce3a80fbc6b46))
- **infra:** Tiêu đề bảo mật, giới hạn tốc độ và nhịp bộ quét ([#329](https://github.com/AlaVox-lab/corelens/issues/329)) ([193c609](https://github.com/AlaVox-lab/corelens/commit/193c6095052137a6f32322ee425ea32b81620980))
- **d-schema:** Đưa cấu hình vào migration, nâng cấp giữ dữ liệu ([#330](https://github.com/AlaVox-lab/corelens/issues/330)) ([23322cf](https://github.com/AlaVox-lab/corelens/commit/23322cf09c9e940475d7a4dba882016a56d5dd50))

## [0.9.1] - 2026-11-08

### Sửa lỗi

- **h-portal:** Nâng Next.js 16.4.5 để vá cảnh báo bảo mật ([#324](https://github.com/AlaVox-lab/corelens/issues/324)) ([4ea7b8b](https://github.com/AlaVox-lab/corelens/commit/4ea7b8b762a18e21f463e5507b410b569c127526))

### Tài liệu

- **state:** Cập nhật trạng thái cuối Tuần 14–15 ([#323](https://github.com/AlaVox-lab/corelens/issues/323)) ([f671511](https://github.com/AlaVox-lab/corelens/commit/f67151154ac8b5157167d1fde09b68ace63fbe61))

## [0.9.0] - 2026-11-03

### Tính năng mới

- **d-analytics:** Lớp báo cáo, bảng điều khiển và dữ liệu mở ([#308](https://github.com/AlaVox-lab/corelens/issues/308)) ([dea7913](https://github.com/AlaVox-lab/corelens/commit/dea7913983c8a927f1fa7cb01a0073b7822e6e0b))
- **d-analytics:** Nhúng bảng điều khiển vào cổng theo phòng ([#309](https://github.com/AlaVox-lab/corelens/issues/309)) ([d8a919a](https://github.com/AlaVox-lab/corelens/commit/d8a919ae8f79920cf36e4291368675a1ea0c4ad1))

## [0.8.0] - 2026-11-02

### Kiểm thử

- **h-portal:** Kịch bản kiểm tra giao diện qua đăng nhập thật ([#290](https://github.com/AlaVox-lab/corelens/issues/290)) ([78b9d28](https://github.com/AlaVox-lab/corelens/commit/78b9d28cdfb89b84228eb089b372e3ae3981e3e6))

### Sửa lỗi

- **h-auth:** Màn đăng nhập luôn tiếng Việt và hiện tên hệ thống ([#272](https://github.com/AlaVox-lab/corelens/issues/272)) ([ea49108](https://github.com/AlaVox-lab/corelens/commit/ea49108aab573cb7f1eee538419f01295a38d86b))
- **h-portal:** Trao đổi chia phía theo người, căn giữa trang ([#280](https://github.com/AlaVox-lab/corelens/issues/280)) ([afd7f26](https://github.com/AlaVox-lab/corelens/commit/afd7f26f3ac7af461c1634b5daa1a0ff7f1470d0))
- **p-workflow:** Giữ hồ sơ của bộ quy tắc cũ trong hàng đợi ([#300](https://github.com/AlaVox-lab/corelens/issues/300)) ([d4f88d7](https://github.com/AlaVox-lab/corelens/commit/d4f88d77f6889f9b1db6c6830e59ecd51c864767))

### Tài liệu

- **p-rules:** Ghi cơ sở và nguồn cho các con số quy trình mẫu ([#282](https://github.com/AlaVox-lab/corelens/issues/282)) ([8193bbd](https://github.com/AlaVox-lab/corelens/commit/8193bbd6ba16b6c4288c690503fb3bbcff2e9bf2))
- So sánh với các sản phẩm quản lý yêu cầu cùng loại ([#284](https://github.com/AlaVox-lab/corelens/issues/284)) ([ce50b75](https://github.com/AlaVox-lab/corelens/commit/ce50b75e6b61c26ee4e01d17a6d651ad8b50faa1))
- **state:** Cập nhật trạng thái cuối Tuần 13 ([#286](https://github.com/AlaVox-lab/corelens/issues/286)) ([83e9dd6](https://github.com/AlaVox-lab/corelens/commit/83e9dd62582aa39278e603d846a81eb8e438f376))
- Dựng trang tài liệu theo người đọc và rút gọn README ([#288](https://github.com/AlaVox-lab/corelens/issues/288)) ([29200c3](https://github.com/AlaVox-lab/corelens/commit/29200c34bfe1b3d95d2aace37b206dff53983405))
- **state:** Khép đợt giao diện Tuần 13 ([#297](https://github.com/AlaVox-lab/corelens/issues/297)) ([88c83ae](https://github.com/AlaVox-lab/corelens/commit/88c83ae39357010c630bbc49906b33b28627e69f))

### Tính năng mới

- **h-portal:** Phân trang và bộ lọc phía dịch vụ cho danh sách ([#292](https://github.com/AlaVox-lab/corelens/issues/292)) ([15b946e](https://github.com/AlaVox-lab/corelens/commit/15b946eb1d25f384184446f9f01a5ab593990b67))
- **h-portal:** Ngăn xem nhanh hồ sơ ngay trong hàng đợi ([#294](https://github.com/AlaVox-lab/corelens/issues/294)) ([d379466](https://github.com/AlaVox-lab/corelens/commit/d379466a25aad1ab9bfcb00b09a6ea27755b9231))
- **h-portal:** Quy tắc chuyển động thống nhất cho giao diện ([#296](https://github.com/AlaVox-lab/corelens/issues/296)) ([3f5fb3d](https://github.com/AlaVox-lab/corelens/commit/3f5fb3d741af64408d44db89f3d5eea019e71332))

## [0.7.0] - 2026-10-27

### Tích hợp liên tục

- Thêm tích hợp liên tục cho mỗi pull request ([#258](https://github.com/AlaVox-lab/corelens/issues/258)) ([86a850c](https://github.com/AlaVox-lab/corelens/commit/86a850cbce78dfc990f352d3d182d186ebadeecc))

### Tính năng mới

- **p-workflow:** Cờ cần tôi xử lý theo bước chính trong dữ liệu ([#260](https://github.com/AlaVox-lab/corelens/issues/260)) ([6a0904e](https://github.com/AlaVox-lab/corelens/commit/6a0904e60a7227e4abf11432625c8b217adb901a))
- **h-portal:** Trang chủ theo việc cần làm và nhận diện mới ([#262](https://github.com/AlaVox-lab/corelens/issues/262)) ([d96fc89](https://github.com/AlaVox-lab/corelens/commit/d96fc89deba4b1098858fb32c0500f833bc7ff89))
- **h-portal:** Màn rỗng, khung chờ và màn không phản hồi ([#264](https://github.com/AlaVox-lab/corelens/issues/264)) ([d0a7dab](https://github.com/AlaVox-lab/corelens/commit/d0a7dabd59ffafb844cca6af7d622ddf5b018b7a))
- **p-workflow:** Trường thông tin riêng theo loại yêu cầu ([#266](https://github.com/AlaVox-lab/corelens/issues/266)) ([516cc6c](https://github.com/AlaVox-lab/corelens/commit/516cc6c5866422433194a174643cfa7af6b73625))
- **h-portal:** Hàng đợi có dải số và đăng nhập tiếng Việt ([#268](https://github.com/AlaVox-lab/corelens/issues/268)) ([5c1b696](https://github.com/AlaVox-lab/corelens/commit/5c1b696ffa362f64a95f0dd87d83d12ad884ac8f))

## [0.6.0] - 2026-10-27

### Công việc phụ trợ

- **h-portal:** Thống nhất từ ngữ trên giao diện ([#222](https://github.com/AlaVox-lab/corelens/issues/222)) ([ed2bcea](https://github.com/AlaVox-lab/corelens/commit/ed2bcea883bd3df6960fd65b81be4d17004e5d88))

### Tài liệu

- **state:** Cập nhật trạng thái cuối tuần 10 ([#216](https://github.com/AlaVox-lab/corelens/issues/216)) ([5025d9d](https://github.com/AlaVox-lab/corelens/commit/5025d9dfa20ce1655870f3e669126cfdb602cd77))
- **state:** Cập nhật trạng thái cuối tuần 11 và 12 ([#224](https://github.com/AlaVox-lab/corelens/issues/224)) ([9e092d2](https://github.com/AlaVox-lab/corelens/commit/9e092d21c88e5da15fc0b1600b9a4df06da22cf1))

### Tính năng mới

- **p-workflow:** Mở lại có giới hạn, trạng thái Không tiếp nhận ([#218](https://github.com/AlaVox-lab/corelens/issues/218)) ([037d217](https://github.com/AlaVox-lab/corelens/commit/037d217919e2b1ec23962b8b1b6581ab8bc77d39))
- **core:** Đính kèm tệp vào hồ sơ qua SeaweedFS ([#220](https://github.com/AlaVox-lab/corelens/issues/220)) ([e7ff194](https://github.com/AlaVox-lab/corelens/commit/e7ff194125adf84857f88bae832a5489d8946e99))

## [0.5.0] - 2026-10-15

### Sửa lỗi

- **h-portal:** Không gửi biểu mẫu khi bấm Tiếp tục ở bước 2 ([#190](https://github.com/AlaVox-lab/corelens/issues/190)) ([e3f5fd5](https://github.com/AlaVox-lab/corelens/commit/e3f5fd5c949e182354837b857b1572ee06ad6319))

### Tài liệu

- **i-rag:** Khảo sát cơ sở dữ liệu véc-tơ và khung LLM ([#186](https://github.com/AlaVox-lab/corelens/issues/186)) ([900b29e](https://github.com/AlaVox-lab/corelens/commit/900b29e23adf5f44b6411781cfb3c62f2e5a9d66))
- **state:** Cập nhật trạng thái cuối tuần 9 ([#195](https://github.com/AlaVox-lab/corelens/issues/195)) ([5e42f19](https://github.com/AlaVox-lab/corelens/commit/5e42f194f9413385e20dce76f675a5a787eeb98f))
- **infra:** Hướng dẫn cài từ tệp nén của bản phát hành ([#207](https://github.com/AlaVox-lab/corelens/issues/207)) ([14ae6e7](https://github.com/AlaVox-lab/corelens/commit/14ae6e71f772d3966e1af9c521e287b22f576831))

### Tính năng mới

- **h-portal:** Đổi khung cổng sang thanh bên có số đếm ([#171](https://github.com/AlaVox-lab/corelens/issues/171)) ([e35ead1](https://github.com/AlaVox-lab/corelens/commit/e35ead12cfc812893c17a7f89ae288c3fba09300))
- **h-portal:** Dựng trang hồ sơ nhân viên theo bố cục hai cột ([#173](https://github.com/AlaVox-lab/corelens/issues/173)) ([8db1d61](https://github.com/AlaVox-lab/corelens/commit/8db1d6185721d1c3b80a6c97c60dbb41bd48badb))
- **h-portal:** Dựng lại hàng đợi phòng ban và điều phối ([#176](https://github.com/AlaVox-lab/corelens/issues/176)) ([f7a0b71](https://github.com/AlaVox-lab/corelens/commit/f7a0b7143cfa9cf3ab61e5fdb01b666a8cd5c905))
- **h-portal:** Thêm hộp thư chung gom lời nhắn theo người ([#178](https://github.com/AlaVox-lab/corelens/issues/178)) ([b35f468](https://github.com/AlaVox-lab/corelens/commit/b35f4680956324983293a197b01e0447f11d542c))
- **p-rules:** Cấm điều phối viên tự điều phối hồ sơ của mình ([#180](https://github.com/AlaVox-lab/corelens/issues/180)) ([030731d](https://github.com/AlaVox-lab/corelens/commit/030731dbf723dd7c8ff74dfbfab2635577691f8b))
- **p-workflow:** Đếm quay lui theo cạnh làm lại trong dữ liệu ([#182](https://github.com/AlaVox-lab/corelens/issues/182)) ([0c09a34](https://github.com/AlaVox-lab/corelens/commit/0c09a34ca4efb80c530408afd5aa9b0290d61e81))
- **p-workflow:** Thêm trò chuyện nội bộ chỉ nhân viên thấy ([#184](https://github.com/AlaVox-lab/corelens/issues/184)) ([94c10ca](https://github.com/AlaVox-lab/corelens/commit/94c10cac90f2c7f6a2130e338f00550e1bf2f3c4))
- **h-portal:** Đưa hạn và việc cần làm lên đầu trang hồ sơ ([#193](https://github.com/AlaVox-lab/corelens/issues/193)) ([08af707](https://github.com/AlaVox-lab/corelens/commit/08af7076b6f8e457057e4728ced50496e8b7a14e))
- **h-portal:** Xem nhanh hồ sơ đang ở đâu từ nhãn trạng thái ([#197](https://github.com/AlaVox-lab/corelens/issues/197)) ([93672b4](https://github.com/AlaVox-lab/corelens/commit/93672b43da8e99686564eb81375f18d7634b3e14))
- **p-rules:** Đo đồng hồ SLA và các hạn chờ bằng giờ làm việc ([#200](https://github.com/AlaVox-lab/corelens/issues/200)) ([c742c85](https://github.com/AlaVox-lab/corelens/commit/c742c85fccec53480c1acc8e0bd6340ab7b66d48))
- **p-workflow:** Tự trả về điều phối khi quá hạn chờ xác duyệt ([#202](https://github.com/AlaVox-lab/corelens/issues/202)) ([83ca8d7](https://github.com/AlaVox-lab/corelens/commit/83ca8d7bdf76937c799fdcccfe7c36f29ca70dc1))
- **p-workflow:** Tự đóng hồ sơ Hoàn tất khi người gửi im lặng ([#204](https://github.com/AlaVox-lab/corelens/issues/204)) ([00bf041](https://github.com/AlaVox-lab/corelens/commit/00bf04166d5aecc5d0238a9e37397f32fc93d86b))
- **p-workflow:** Tự đóng hồ sơ khi người gửi không bổ sung ([#209](https://github.com/AlaVox-lab/corelens/issues/209)) ([270a07e](https://github.com/AlaVox-lab/corelens/commit/270a07e33a5045d8b94ee410955b395ca2e1d89b))
- **p-rules:** Ngưỡng sắp hết hạn khai theo loại yêu cầu ([#211](https://github.com/AlaVox-lab/corelens/issues/211)) ([e2ad4f4](https://github.com/AlaVox-lab/corelens/commit/e2ad4f42811acdffc2025f94ae4562f2bf85b68b))
- **p-rules:** Hạn theo mức ưu tiên và gia hạn từng hồ sơ ([#213](https://github.com/AlaVox-lab/corelens/issues/213)) ([e50d41c](https://github.com/AlaVox-lab/corelens/commit/e50d41cb1cac1a2e995038d0e84701ec751a3c35))

## [0.4.0] - 2026-10-04

### Công việc phụ trợ

- **h-auth:** Thêm tài khoản mẫu cho ba phòng chưa có trưởng phòng ([#148](https://github.com/AlaVox-lab/corelens/issues/148)) ([0fb26a2](https://github.com/AlaVox-lab/corelens/commit/0fb26a2091af95e67e6050fde0b554b3bac103b0))

### Sửa lỗi

- **p-rules:** Chỉ cho đặt trường ở cạnh có ràng buộc quản nó ([#85](https://github.com/AlaVox-lab/corelens/issues/85)) ([c7e6b0e](https://github.com/AlaVox-lab/corelens/commit/c7e6b0e3f299f713840cbb338f3f7b948559c18b))
- **h-auth:** Tách phiên thành hai cookie cho vừa trần 4096 byte ([#88](https://github.com/AlaVox-lab/corelens/issues/88)) ([6820ee7](https://github.com/AlaVox-lab/corelens/commit/6820ee76d783ef6cfd651bf5e00e6232fc4eecfb))
- **h-portal:** Sửa bốn lỗi hiển thị lộ ra khi chạy kịch bản kiểm thử ([#103](https://github.com/AlaVox-lab/corelens/issues/103)) ([112814b](https://github.com/AlaVox-lab/corelens/commit/112814b0dcb7bc928115bc5e879dce22fce98bf5))
- **p-rules:** Cho ân hạn trước khi leo thang lại hồ sơ được giao lại ([#105](https://github.com/AlaVox-lab/corelens/issues/105)) ([3a2afe4](https://github.com/AlaVox-lab/corelens/commit/3a2afe44c1750ff27d20202d7fea63faeee33cac))
- **h-portal:** Xếp ô nhập theo thứ tự biểu mẫu tạo hồ sơ ([#159](https://github.com/AlaVox-lab/corelens/issues/159)) ([3bb6646](https://github.com/AlaVox-lab/corelens/commit/3bb66467864eadb60209ca7df2c6f30ee074685a))
- **h-portal:** Bỏ hai câu chú giải khẳng định sai trên cổng ([#161](https://github.com/AlaVox-lab/corelens/issues/161)) ([5fd7056](https://github.com/AlaVox-lab/corelens/commit/5fd7056a22ca15ad57268e2f3df77e8d95079697))
- **h-auth:** Giữ token vừa làm mới, hết phiên thì mời đăng nhập ([#163](https://github.com/AlaVox-lab/corelens/issues/163)) ([4187c9e](https://github.com/AlaVox-lab/corelens/commit/4187c9e3666cb4b1b21eb96328cd58284cad87d1))

### Tài liệu

- **infra:** Đo giới hạn kích thước tệp tải lên của SeaweedFS ([#74](https://github.com/AlaVox-lab/corelens/issues/74)) ([c1793cf](https://github.com/AlaVox-lab/corelens/commit/c1793cf0693b02d62f294816413a1882418a16a4))
- **p-workflow:** Đề xuất ranh giới máy trạng thái cho thao tác phụ ([#115](https://github.com/AlaVox-lab/corelens/issues/115)) ([ec565db](https://github.com/AlaVox-lab/corelens/commit/ec565dbece180d644e4dc9970aaff74c47a4e9be))
- Thêm AGENTS.md cho trợ lý AI ngoài Claude Code ([#118](https://github.com/AlaVox-lab/corelens/issues/118)) ([cdbdda8](https://github.com/AlaVox-lab/corelens/commit/cdbdda8b1ca880b77dfe8ce13c07a7a1b97746da))
- **p-workflow:** Chấp nhận ADR-0005 theo ý kiến giảng viên ([#120](https://github.com/AlaVox-lab/corelens/issues/120)) ([e8e4b39](https://github.com/AlaVox-lab/corelens/commit/e8e4b39c46fccdc6b3b826792a6af0cc6cad9528))
- **state:** Cập nhật trạng thái sau tuần 7 ([#122](https://github.com/AlaVox-lab/corelens/issues/122)) ([d1c3600](https://github.com/AlaVox-lab/corelens/commit/d1c360044691ee33d71f18133bf05280ff2904e2))
- **h-portal:** Khảo sát nền tảng kho tri thức ([#135](https://github.com/AlaVox-lab/corelens/issues/135)) ([692852e](https://github.com/AlaVox-lab/corelens/commit/692852ead610e503b338fcfd833179d9fdedab55))
- **i-mining:** Khảo sát thư viện khai phá quy trình ([#138](https://github.com/AlaVox-lab/corelens/issues/138)) ([7fb61af](https://github.com/AlaVox-lab/corelens/commit/7fb61af0ff650af39c72723739ef3e394268742a))
- **state:** Cập nhật trạng thái cuối tuần 7 ([#140](https://github.com/AlaVox-lab/corelens/issues/140)) ([6136850](https://github.com/AlaVox-lab/corelens/commit/6136850efd4899c2f37d863dc86630f468539faa))
- **state:** Cập nhật trạng thái cuối tuần 8 ([#165](https://github.com/AlaVox-lab/corelens/issues/165)) ([e303936](https://github.com/AlaVox-lab/corelens/commit/e3039368c79dd9450b9687bcda85df52ca3afcd9))

### Tính năng mới

- **h-portal:** Cổng gửi yêu cầu nội bộ ([#76](https://github.com/AlaVox-lab/corelens/issues/76)) ([95361dc](https://github.com/AlaVox-lab/corelens/commit/95361dc67f94137984873e82c56c405846aa8b22))
- **h-portal:** Buồng lái điều phối viên ([#90](https://github.com/AlaVox-lab/corelens/issues/90)) ([d47e92c](https://github.com/AlaVox-lab/corelens/commit/d47e92c87de15c24994cd044cc405ee84e5ca031))
- **h-auth:** Tra danh bạ phòng ban từ Keycloak cho ô chọn người xử lý ([#92](https://github.com/AlaVox-lab/corelens/issues/92)) ([337f59b](https://github.com/AlaVox-lab/corelens/commit/337f59bc49063deb53e14c36cac5c75d602a1696))
- **h-portal:** Buồng lái phòng ban cho trưởng phòng và người xử lý ([#95](https://github.com/AlaVox-lab/corelens/issues/95)) ([015f760](https://github.com/AlaVox-lab/corelens/commit/015f760996a6b1436dc8ad9d62350692743766f7))
- **h-portal:** Hỏi lại trước thao tác không hoàn tác được ([#107](https://github.com/AlaVox-lab/corelens/issues/107)) ([7422ee3](https://github.com/AlaVox-lab/corelens/commit/7422ee30aee99ebf4ec6a325a6415f0e3dd40069))
- **h-portal:** Hàng đợi phòng ban theo dõi hồ sơ đang chờ người gửi ([#109](https://github.com/AlaVox-lab/corelens/issues/109)) ([3e4fb23](https://github.com/AlaVox-lab/corelens/commit/3e4fb2311a9112e7239cf4a024a56a53b41f2b59))
- **d-schema:** Nhật ký sự kiện ghi lịch sử thay đổi trường quyết định ([#111](https://github.com/AlaVox-lab/corelens/issues/111)) ([1920a2a](https://github.com/AlaVox-lab/corelens/commit/1920a2af39cc4c78a728386c932541f1bbb3b142))
- **p-workflow:** Bổ sung thông tin quay về đúng chỗ đã hỏi ([#113](https://github.com/AlaVox-lab/corelens/issues/113)) ([077eb7e](https://github.com/AlaVox-lab/corelens/commit/077eb7e0a221514df2af355f33e3fd1e1d82f90e))
- **d-analytics:** Sinh nhật ký sự kiện ảo theo bộ quy tắc đang chạy ([#125](https://github.com/AlaVox-lab/corelens/issues/125)) ([b2df486](https://github.com/AlaVox-lab/corelens/commit/b2df48622021dcea1a8a4d9541bf42f027094d44))
- **p-workflow:** Nhận việc về mình và sửa nội dung trước phòng ban ([#129](https://github.com/AlaVox-lab/corelens/issues/129)) ([cfe86fb](https://github.com/AlaVox-lab/corelens/commit/cfe86fb3222be0b07945506d9d6b156e6cdc61a9))
- **p-workflow:** Lời nhắn hai chiều trên hồ sơ và hỏi tiến độ ([#132](https://github.com/AlaVox-lab/corelens/issues/132)) ([b4ebf70](https://github.com/AlaVox-lab/corelens/commit/b4ebf70de3806f560130d887a671c2bd90319f89))
- **h-auth:** Hiện liên hệ người gửi cho nhân viên xử lý hồ sơ ([#146](https://github.com/AlaVox-lab/corelens/issues/146)) ([c093ec2](https://github.com/AlaVox-lab/corelens/commit/c093ec2c4aa076c9a442d98dd1d29244afed9b38))

## [0.3.0] - 2026-09-16

### Tài liệu

- **state:** Cập nhật trạng thái sau khi khép Giai đoạn 1 ([#58](https://github.com/AlaVox-lab/corelens/issues/58)) ([9bec81a](https://github.com/AlaVox-lab/corelens/commit/9bec81a5786a7a542e6b01f10a56d7915ead9625))
- **state:** Cập nhật trạng thái sau tuần 6 ([#70](https://github.com/AlaVox-lab/corelens/issues/70)) ([e85ab4d](https://github.com/AlaVox-lab/corelens/commit/e85ab4dd914ba8fa5665a79d8afd83f4883ff8f5))

### Tính năng mới

- **p-workflow:** Thêm bảng dữ liệu cho engine máy trạng thái ([#60](https://github.com/AlaVox-lab/corelens/issues/60)) ([9185c1c](https://github.com/AlaVox-lab/corelens/commit/9185c1cb1243847c87d52814bd741628441569b5))
- **infra:** Dựng bộ khung dịch vụ ứng dụng và cổng người dùng ([#63](https://github.com/AlaVox-lab/corelens/issues/63)) ([c3631d0](https://github.com/AlaVox-lab/corelens/commit/c3631d0d80ec9f6ddf83908ddc14be1bb538907e))
- **p-workflow:** Dựng điểm chuyển trạng thái duy nhất và nhật ký sự kiện ([#64](https://github.com/AlaVox-lab/corelens/issues/64)) ([d617775](https://github.com/AlaVox-lab/corelens/commit/d6177752c7651b67db9011e622216e9f24afc04a))
- **h-auth:** Tích hợp Keycloak vào dịch vụ ứng dụng và cổng ([#66](https://github.com/AlaVox-lab/corelens/issues/66)) ([29fadff](https://github.com/AlaVox-lab/corelens/commit/29fadffc396326db8da420e674d6caf165f04595))
- **p-rules:** Thêm đồng hồ SLA và cơ chế tự leo thang ([#68](https://github.com/AlaVox-lab/corelens/issues/68)) ([68fed86](https://github.com/AlaVox-lab/corelens/commit/68fed8698d19530e8a8de454a97aabfd484ada1f))

## [0.2.0] - 2026-09-12

### Công việc phụ trợ

- **infra:** Dựng hạ tầng phát triển bằng Docker Compose ([#51](https://github.com/AlaVox-lab/corelens/issues/51)) ([412e27c](https://github.com/AlaVox-lab/corelens/commit/412e27c36a3d3115d3e0f29d1e1d1937c9af062a))

### Tài liệu

- Thêm bộ tài liệu bối cảnh dự án ([#11](https://github.com/AlaVox-lab/corelens/issues/11)) ([87e1af5](https://github.com/AlaVox-lab/corelens/commit/87e1af5510a2bbc5f92880779ad6d540aaead6bf))
- Bổ sung mục 2.5 về quyền cập nhật tài liệu trạng thái ([#14](https://github.com/AlaVox-lab/corelens/issues/14)) ([8b4d30f](https://github.com/AlaVox-lab/corelens/commit/8b4d30f2a3f202c152c39390c29cb1f48957e386))
- **p-workflow:** Thêm sơ đồ luồng nghiệp vụ bằng Mermaid ([#17](https://github.com/AlaVox-lab/corelens/issues/17)) ([fc7ef86](https://github.com/AlaVox-lab/corelens/commit/fc7ef8654069072722ec03ec692266602711c92e))
- **state:** Cập nhật trạng thái dự án tuần 3 ([#22](https://github.com/AlaVox-lab/corelens/issues/22)) ([b91766d](https://github.com/AlaVox-lab/corelens/commit/b91766dfb2a37ab836f330267a8f13f071a0fd26))
- **h-auth:** Chốt Keycloak làm nền tảng định danh tập trung ([#25](https://github.com/AlaVox-lab/corelens/issues/25)) ([245075a](https://github.com/AlaVox-lab/corelens/commit/245075ada2f7d4881b1cfd8269e345bd4272c8c3))
- **infra:** Chốt SeaweedFS làm nền tảng lưu trữ đối tượng ([#27](https://github.com/AlaVox-lab/corelens/issues/27)) ([d01547b](https://github.com/AlaVox-lab/corelens/commit/d01547bb14a877c8dd7d4136b270dc012b3232cf))
- **p-workflow:** Khảo sát nền tảng tự động hóa luồng công việc ([#29](https://github.com/AlaVox-lab/corelens/issues/29)) ([74db57c](https://github.com/AlaVox-lab/corelens/commit/74db57cedc2870472dc2d3a497f5a1916e428b37))
- **d-analytics:** Chốt Apache Superset làm nền tảng BI ([#30](https://github.com/AlaVox-lab/corelens/issues/30)) ([2a41099](https://github.com/AlaVox-lab/corelens/commit/2a410991ba7a64fffc1c696fad3fa2ba897468d8))
- **state:** Cập nhật trạng thái dự án tuần 4 ([#32](https://github.com/AlaVox-lab/corelens/issues/32)) ([7c1b74b](https://github.com/AlaVox-lab/corelens/commit/7c1b74b45352afc6df521f01501ee1bb0fffadec))
- **p-workflow:** Chốt tự viết engine máy trạng thái ([#33](https://github.com/AlaVox-lab/corelens/issues/33)) ([9f3c731](https://github.com/AlaVox-lab/corelens/commit/9f3c731e7dee63521c5de536b214f9d67cdff393))
- Đồng bộ tài liệu bối cảnh với bốn quyết định đã chốt ([#35](https://github.com/AlaVox-lab/corelens/issues/35)) ([177e8d3](https://github.com/AlaVox-lab/corelens/commit/177e8d359a263342d6e5088913628c95e6b8f649))
- **p-workflow:** Vẽ lại sơ đồ luồng theo mô hình năm vai trò ([#53](https://github.com/AlaVox-lab/corelens/issues/53)) ([622c91f](https://github.com/AlaVox-lab/corelens/commit/622c91f9ac631c444dab396e9122e3bdf29be265))
- Điền bảng Đội ngũ với thành viên thật ([#55](https://github.com/AlaVox-lab/corelens/issues/55)) ([e27ea28](https://github.com/AlaVox-lab/corelens/commit/e27ea28c2cc4213f99267c2ced0e6b889dbb8679))

## [0.1.0] - 2026-08-03

### Công việc phụ trợ

- Them .gitignore va cau truc thu muc tai lieu ([#5](https://github.com/AlaVox-lab/corelens/issues/5)) ([7e98f0d](https://github.com/AlaVox-lab/corelens/commit/7e98f0d37430d181567dcfd21aa21ed6cf06faf3))
- Sua duong dan kho ma trong cau hinh sinh changelog ([#8](https://github.com/AlaVox-lab/corelens/issues/8)) ([f4322cd](https://github.com/AlaVox-lab/corelens/commit/f4322cdd0815cfa4546830d41fe1812d00e63056))

### Tài liệu

- Bo sung bo tai lieu chuan cho du an nguon mo ([#2](https://github.com/AlaVox-lab/corelens/issues/2)) ([72dc07a](https://github.com/AlaVox-lab/corelens/commit/72dc07a246f3122524cc24a1c129000156828112))


