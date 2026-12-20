---
title: Cài đặt
description: Yêu cầu máy, sức chứa đã đo, hai cách cài (từ bản phát hành, từ kho mã), kiểm cụm, các dịch vụ sau khi dựng, và việc phải làm trước khi dùng thật.
sidebar:
  order: 1
---

Cả cụm tám dịch vụ dựng bằng **một lệnh** Docker Compose, không cần cài thêm gì trên máy ngoài
Docker. Mọi lời gọi API từ ngoài cụm đi qua **cổng API** (Apache APISIX) ở cổng `9080`; dịch vụ ứng dụng
và PostgreSQL không mở cổng ra máy.

## Yêu cầu môi trường

| Thành phần | Yêu cầu |
|---|---|
| Docker | Docker Desktop trên Windows và macOS, hoặc Docker Engine 24 trở lên trên Linux — kèm Docker Compose v2. Kiểm bằng `docker compose version` |
| Bộ nhớ cấp cho Docker | tối thiểu **4 GB**, máy từ 8 GB RAM. Đo 28/11: tám dịch vụ của cụm mặc định lúc rảnh dùng 1,7 GiB (Keycloak 650 MiB); trên Docker Desktop cho Windows, máy ảo của Docker chiếm khoảng 4,6 GB khi cả cụm chạy |
| Ổ đĩa trống | khoảng **10 GB**, tính trên ổ chứa dữ liệu của Docker. Đo 28/11, lần dựng đầu dùng khoảng 7,2 GB: ảnh chứa 5,6 GB, bộ đệm dựng cổng người dùng 1,4 GB, dữ liệu và lớp ghi của container 0,3 GB |
| Mạng | cần Internet ở lần dựng đầu để tải ảnh chứa và thư viện; các lần sau không cần |
| Cổng cần trống | 3000 · 8080 · 8088 · 8333 · 9080 |
| Python *(tùy chọn)* | **3.10 trở lên**, chỉ để chạy các kịch bản tiện ích trong `scripts/` — nạp dữ liệu trình diễn, nâng cấp, sao lưu, tài khoản dịch vụ. Cụm không cần Python trên máy; riêng `scripts/quet_giay_phep.py` (quét giấy phép) cần 3.11 vì đọc cấu hình bằng `tomllib`. Chỉ dùng thư viện chuẩn, không phải `pip install`. Trên Ubuntu và Debian lệnh tên là `python3`: gõ `python3` ở mọi chỗ tài liệu ghi `python` |

## Sức chứa đã đo

Mục này ghi cụm phục vụ được bao nhiêu người thao tác cùng lúc **trên một máy cụ thể**, đo bằng kịch bản
`scripts/kiem_chung/do_tai.py`. Có hai đợt đo, mỗi đợt một bảng riêng: ngày 18/12 với một tiến trình `uvicorn`, ngày
20/12 với một, hai và bốn tiến trình. Hai đợt **không so trực tiếp với nhau ở bậc 100** (lý do ở đợt sau). Đọc số cùng
điều kiện đo bên dưới: máy khác cho số khác, và phép đo **chưa chạy ở cấu hình tối thiểu** của bảng trên.

### Điều kiện đo ngày 18/12 (một tiến trình)

| Mục | Giá trị |
|---|---|
| Ngày đo | 18/12/2026, ba lượt liên tiếp (20:34 – 21:09 giờ máy, UTC+7). Mỗi lượt dựng lại cụm từ cơ sở dữ liệu trống |
| Phiên bản và cấu hình | Corelens `2.0.1`, cụm mặc định tám dịch vụ, không bật hồ sơ Compose tùy chọn |
| Máy | Intel Core i7-13700HX (16 lõi, 24 luồng), RAM 15,63 GB, Windows 11 Pro 10.0.22621 |
| Docker | Docker Desktop 29.7.2 trên WSL2, thấy 24 CPU và **5,78 GiB** bộ nhớ (6.209.318.912 byte). Lớn hơn mức tối thiểu 4 GB ở bảng trên, nên đây **không phải số đo của cấu hình tối thiểu** |
| Cùng chạy trên máy | Kịch bản phát tải chạy trên chính máy này, cùng trình duyệt và các ứng dụng khác của người dùng (không đóng được). RAM khả dụng của Windows trong từng lượt: nhỏ nhất 1.875 MB (lượt 1), 186 MB (lượt 2), 1.228 MB (lượt 3). Lượt 2 và 3 có đợt hoán đổi bộ nhớ lớn, xem *Đọc kết quả* |
| Nền dữ liệu | 600 hồ sơ mẫu nạp bằng `scripts/nap_du_lieu_trinh_dien.py` (3.722 sự kiện, 49 hồ sơ đang mở); hàng đợi điều phối có 15 hồ sơ lúc bắt đầu |
| Người ảo | Mỗi người ảo đăng nhập một lần bằng tài khoản mẫu rồi giữ token, lặp: một thao tác, nghỉ ngẫu nhiên 2–5 giây. 70 % là người gửi, 30 % là điều phối viên. 80 % thao tác là đọc (danh sách hồ sơ, hộp việc, chi tiết hồ sơ), 20 % là ghi (gửi yêu cầu; điều phối viên đi bước chính của hồ sơ chờ mình qua cửa chuyển trạng thái) |
| Đường đi của lời gọi | Qua cổng API (cổng `29080` của cụm thử, `9080` ở cụm mặc định), tới đúng các đường dẫn mà cổng người dùng gọi. **Không đi qua máy chủ Next.js và trình duyệt**, nên số đo không gồm lớp cổng người dùng |
| Mỗi bậc | 120 giây, bỏ 10 giây đầu; bậc 10, 25, 50, 100 người ảo; dừng tăng khi tỷ lệ lỗi trên 5 % hoặc p95 trên 2 giây |
| Giới hạn tốc độ | Phép đo **đã nâng hai giới hạn tốc độ, chỉ ở cụm thử**: giới hạn của cổng API theo địa chỉ (`GATEWAY_RATE_LIMIT_COUNT`, mặc định 3.000 yêu cầu mỗi 60 giây) lên 1.000.000, vì mọi người ảo cùng một địa chỉ; và giới hạn tạo hồ sơ theo người dùng (`RATE_LIMIT_CREATE_CASE_MAX`, mặc định 30 mỗi 60 giây) lên 1.000.000, vì mọi người gửi ảo dùng chung một tài khoản. Không nâng thì phép đo chỉ đo hai giới hạn này, không đo sức chứa. Ở cụm thật cả hai vẫn bật, và cổng người dùng chuyển địa chỉ của từng người dùng cuối cho cổng API (`infra/cong-api/apisix.yaml`) nên giới hạn theo địa chỉ tính riêng cho từng người |

### Kết quả ngày 18/12 (một tiến trình)

Mỗi dòng là một bậc ở một lượt. Ba lượt dùng cùng tham số và cùng nền dữ liệu; bậc 100 lệch nhau nhiều giữa các lượt nên
bảng ghi cả ba. Hàng đợi điều phối là số hồ sơ đang mở mà điều phối viên thấy; `—` là lượt 1 chưa ghi giá trị cuối bậc
(kịch bản được sửa sau lượt đó). Thời gian phản hồi tính trên mọi yêu cầu kể cả lỗi, hết giờ tính là 30 giây.

| Người ảo | Lượt | Thông lượng (yêu cầu/giây) | Trung vị (ms) | p95 (ms) | Lỗi | Hàng đợi điều phối, đầu → cuối bậc (hồ sơ) | CPU đỉnh `thu-backend` (%) | RAM đỉnh `thu-backend` (MiB) |
|---:|---:|---:|---:|---:|---:|---|---:|---:|
| 10 | 1 | 2,95 | 38,3 | 96,7 | 0 | 15 → — | 12,36 | 100,0 |
| 10 | 2 | 2,95 | 39,0 | 95,2 | 0 | 15 → 63 | 25,13 | 101,3 |
| 10 | 3 | 2,95 | 38,0 | 95,8 | 0 | 15 → 63 | 25,63 | 109,8 |
| 25 | 1 | 7,42 | 57,0 | 173,2 | 0 | 63 → — | 56,95 | 116,7 |
| 25 | 2 | 7,40 | 56,5 | 168,5 | 0 | 63 → 180 | 47,84 | 106,3 |
| 25 | 3 | 7,40 | 51,6 | 153,0 | 0 | 63 → 180 | 42,60 | 103,8 |
| 50 | 1 | 14,32 | 95,8 | 672,8 | 0 | 180 → — | 122,29 | 129,1 |
| 50 | 2 | 14,33 | 95,8 | 561,1 | 0 | 180 → 388 | 132,71 | 144,5 |
| 50 | 3 | 14,35 | 89,1 | 551,3 | 0 | 180 → 390 | 120,58 | 133,4 |
| 100 | 1 | 16,09 | 2.662,1 | 5.026,3 | 0 | 390 → — | 134,34 | 217,4 |
| 100 | 2 | 13,19 | 2.819,4 | 30.002,4 | 92 (6,34 %) | 388 → 607 | 119,58 | 209,6 |
| 100 | 3 | 14,62 | 2.769,7 | 29.798,9 | 76 (4,73 %) | 390 → 641 | 132,71 | 201,2 |

Bộ nhớ và CPU từng dịch vụ ở bậc 100. Đỉnh lấy từ các mẫu `docker stats` mỗi 5 giây; CPU 100 % là một lõi.

| Dịch vụ | RAM lúc rảnh (MiB, lượt 2) | RAM đỉnh ở bậc 100 (MiB, lượt 1 / 2 / 3) | CPU đỉnh ở bậc 100 (%, lượt 1 / 2 / 3) |
|---|---:|---:|---:|
| `thu-backend` (dịch vụ ứng dụng) | 95,2 | 217,4 / 209,6 / 201,2 | 134,34 / 119,58 / 132,71 |
| `thu-cong-api` | 37,1 | 52,8 / 52,3 / 51,8 | 2,99 / 1,60 / 2,01 |
| `thu-frontend` | 52,8 | 61,1 / 61,3 / 61,2 | 7,61 / 0,00 / 0,00 |
| `thu-keycloak` | 724,4 | 787,0 / 774,9 / 768,5 | 8,09 / 6,88 / 22,44 |
| `thu-khai-pha` | 140,4 | 140,7 / 141,0 / 140,6 | 6,47 / 0,13 / 0,11 |
| `thu-postgres` | 86,7 | 150,9 / 152,5 / 151,3 | 26,78 / 25,41 / 27,35 |
| `thu-seaweedfs` | 72,8 | 65,9 / 74,1 / 74,1 | 1,47 / 0,52 / 0,36 |
| `thu-superset` | 196,8 | 196,8 / 197,2 / 200,8 | 0,02 / 0,03 / 0,03 |
| **Cả tám dịch vụ** | 1.406,2 | 1.672,6 / 1.662,9 / 1.649,5 | |

Dòng cuối là tổng các đỉnh; mỗi đỉnh có thể rơi vào một thời điểm khác nhau.

### Đọc kết quả ngày 18/12

Chỉ những điều bảng trên chứng minh:

- **10, 25 và 50 người ảo: không lỗi nào ở cả ba lượt.** p95 là 95,2–96,7 ms ở bậc 10, 153,0–173,2 ms ở bậc 25 và
  551,3–672,8 ms ở bậc 50.
- **100 người ảo vượt ngưỡng ở cả ba lượt**: p95 từ 5.026,3 ms trở lên, vượt 2 giây. Thông lượng không tăng so với bậc 50
  (14,32–14,35 yêu cầu/giây ở bậc 50, 13,19–16,09 ở bậc 100) trong khi trung vị tăng từ 89,1–95,8 ms lên 2.662,1–2.819,4
  ms. Ngưỡng nằm **giữa 50 và 100 người ảo**; chưa đo bậc ở giữa nên không nói chính xác hơn được.
- **Hai trong ba lượt còn có yêu cầu hết giờ 30 giây ở bậc 100** (92 và 76), đều bắt đầu từ khoảng giây 90 của bậc. Ở lượt 3,
  nhật ký truy cập của dịch vụ ứng dụng cho thấy: sau đợt hoán đổi bộ nhớ 70.080 trang mỗi giây của Windows (khoảng 21:08:00),
  không yêu cầu nào hoàn tất từ 21:08:30 đến 21:08:49; rồi một loạt yêu cầu hoàn tất sau tới 34,3 giây, cùng 15 lỗi
  `QueuePool limit of size 5 overflow 10 reached, connection timed out, timeout 30.00` (chờ kết nối cơ sở dữ liệu quá
  30 giây). Lượt 2 cũng ghi một đợt hoán đổi 41.330 trang mỗi giây trong bậc 100. Lượt 1 không có yêu cầu hết giờ, và là lượt
  duy nhất máy không hoán đổi bộ nhớ đáng kể (lớn nhất 1.637 trang mỗi giây). Phép đo vì vậy **không tách được** tải của bậc
  khỏi áp lực bộ nhớ của máy chủ; riêng lượt 1, đã vượt ngưỡng, là số đo sạch về phía máy.
- **Dịch vụ ứng dụng là dịch vụ dùng CPU nhiều nhất**: đỉnh 119,58–134,34 % ở bậc 100, tức khoảng 1,2–1,3 lõi trên máy có
  24 luồng. PostgreSQL 25,41–27,35 %; mọi dịch vụ còn lại không quá 22,44 %.
- **Bộ nhớ không phải giới hạn trong phép đo**: cả tám dịch vụ chỉ tăng 244,3–256,7 MiB từ lúc rảnh tới bậc 100. Keycloak
  chiếm nhiều nhất (724,4 MiB lúc rảnh, 768,5–787,0 MiB ở đỉnh) và gần như không đổi theo tải.
- **Hàng đợi điều phối phình trong lúc đo** (15 lên 607–641 hồ sơ), vì 70 % người ảo gửi yêu cầu còn 30 % xử lý, nên mỗi bậc
  chạy trên hàng đợi lớn hơn bậc trước. Đường đọc hàng đợi của điều phối viên nặng hơn hẳn các đường còn lại. Ở bậc 50 (lượt 2
  và 3), trung vị của hộp việc điều phối viên là 483,7 và 499,3 ms, của danh sách hàng đợi là 276,5 và 227,5 ms; còn hộp việc
  của người gửi là 28,7 và 25,9 ms, chi tiết hồ sơ của người gửi là 62,2 và 57,0 ms.
- **Chưa đo ở đợt này** (đợt 20/12 bổ sung bậc 75 và nhiều tiến trình): cấu hình tối thiểu (Docker 4 GB), bậc trên 100
  người ảo, nhiều **bản** container dịch vụ ứng dụng sau cổng API, bảng điều khiển Superset và khai phá quy trình (kịch
  bản không gọi hai thứ này), và lớp cổng người dùng.

### Điều kiện đo ngày 20/12 (một, hai và bốn tiến trình)

Đợt này đo **nhiều tiến trình `uvicorn` trong một container** dịch vụ ứng dụng (từ #602, biến `BACKEND_WORKERS`), chưa phải
nhiều bản container sau cổng API.

| Mục | Giá trị |
|---|---|
| Ngày đo | 20/12/2026, ba lượt liên tiếp theo giờ máy (UTC+7): A 21:52–22:03, B 22:04–22:15, C 22:25–22:35. Mỗi lượt dựng lại cụm từ cơ sở dữ liệu trống rồi nạp 600 hồ sơ mẫu. **Mỗi cấu hình chỉ đo một lượt** |
| Cấu hình | **A**: một tiến trình (như ngày 18/12). **B**: hai tiến trình. **C**: bốn tiến trình. Số tiến trình đặt bằng `BACKEND_WORKERS` lúc dựng cụm; bể kết nối giữ mặc định (5 thường trực cộng 10 tràn, chờ 30 giây); `max_connections` của PostgreSQL là 100 |
| Phiên bản | Corelens `2.1.0` (đo trên mã của bản này trước khi phát hành). Cụm tám dịch vụ đã dựng; Superset chưa báo khỏe lúc kịch bản bắt đầu (cả ba lượt) nên CPU và RAM theo container chỉ lấy bảy dịch vụ còn lại |
| Máy | Như ngày 18/12: cùng máy, Docker Desktop 29.7.2 trên WSL2, 5,78 GiB bộ nhớ cho Docker |
| Điều kiện của máy | **Không giống nhau giữa các lượt.** RAM khả dụng của Windows nhỏ nhất 454 MB (A), 451 MB (B) và 2.093 MB (C); ngay trước khi đo là 464, 914 và 2.343 MB. A và B chạy lúc máy gần cạn bộ nhớ, C thì không. Mỗi bậc ghi thêm số trang hoán đổi mỗi giây lớn nhất của Windows trong cửa sổ của bậc (mẫu 5 giây) |
| Khác ngày 18/12 | Bậc 25, 50, 75, 100 người ảo (thêm 75, bỏ 10); chạy hết cả bốn bậc kể cả khi vượt ngưỡng, để cả ba cấu hình có đủ bốn bậc. Hàng đợi điều phối lúc đầu có 11 hồ sơ và phình hơn trước bậc 100 (581, 677 và 643 hồ sơ ở đầu bậc, so với 390 ngày 18/12), nên **bậc 100 của hai đợt không so với nhau được** |
| Còn lại | Người ảo, đường đi của lời gọi, giới hạn tốc độ và thời gian mỗi bậc như ngày 18/12 |

### Kết quả ngày 20/12 (một, hai và bốn tiến trình)

Mỗi dòng là một bậc ở một cấu hình. Hoán đổi lớn nhất là số trang mỗi giây lớn nhất của Windows trong cửa sổ của bậc. Để
đối chiếu, ngày 18/12 lượt không hoán đổi đáng kể có mức lớn nhất 1.637, hai lượt có đợt hoán đổi 41.330 và 70.080. Cửa sổ
từng bậc của A suy ra từ lịch của B (A chạy trước khi kịch bản ghi giờ từng bậc) và đã đối chiếu với nhật ký truy cập của
dịch vụ ứng dụng, sai lệch dưới 5 giây. `—` là giá trị cuối bậc không ghi được.

| Người ảo | Cấu hình | Thông lượng (yêu cầu/giây) | Trung vị (ms) | p95 (ms) | Lỗi | Hàng đợi điều phối, đầu → cuối bậc (hồ sơ) | CPU đỉnh `thu-backend` (%) | RAM đỉnh `thu-backend` (MiB) | Hoán đổi lớn nhất (trang/giây) | RAM khả dụng nhỏ nhất (MB) |
|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 25 | A (1 tiến trình) | 7,35 | 51,0 | 150,8 | 0 | 11 → 125 | 56,65 | 101,6 | 2.447 | 463 |
| 25 | B (2) | 7,35 | 46,9 | 135,9 | 0 | 11 → 125 | 61,89 | 224,1 | 1.916 | 697 |
| 25 | C (4) | 7,36 | 42,4 | 128,0 | 0 | 11 → 125 | 56,39 | 402,5 | 203 | 2.093 |
| 50 | A | 14,21 | 114,5 | 682,1 | 0 | 125 → 334 | 120,44 | 126,6 | 13.889 (một mẫu) | 521 |
| 50 | B | 14,69 | 65,2 | 265,1 | 0 | 125 → 339 | 135,43 | 242,0 | 11.469 (một mẫu) | 766 |
| 50 | C | 12,75 | 58,0 | 218,8 | 13 (0,93 %) | 125 → 305 | 85,35 | 424,2 | 559 | 2.141 |
| 75 | A | 15,15 | 1.471,3 | 3.889,0 | 0 | 334 → 581 | 120,52 | 200,7 | **66.632**, kèm 21.602 | 688 |
| 75 | B | 21,00 | 100,5 | 853,9 | 0 | 339 → 677 | 215,51 | 302,5 | 3.144 | 610 |
| 75 | C | 20,94 | 135,5 | 922,0 | 0 | 305 → 643 | 204,49 | 468,1 | 880 | 2.109 |
| 100 | A | 4,22 | 30.004,1 | 30.025,7 | 296 (63,79 %) | 581 → — | 119,36 | 218,4 | 1.743 | 672 |
| 100 | B | 21,95 | 857,2 | 3.547,5 | 0 | 677 → 1.053 | 257,75 | 449,9 | 2.339 | 451 |
| 100 | C | 26,77 | 215,1 | 1.557,7 | 0 | 643 → 1.067 | 266,41 | 561,7 | 816 | 2.095 |

Kết nối PostgreSQL lớn nhất, lấy mẫu mỗi 5 giây (tổng / do dịch vụ ứng dụng giữ / trần của bể): A 20 / 15 / 15, B 35 / 30 / 30,
C 33 / 28 / 60. Kịch bản đo tải không mở luồng thời gian thực nên không có kết nối `LISTEN`. Bộ nhớ lúc rảnh của dịch vụ
ứng dụng: 92,4 MiB (A), 209,4 MiB (B), 384,2 MiB (C).

### Đọc kết quả ngày 20/12

Chỉ những điều bảng trên chứng minh, kèm hai hạn chế: **mỗi cấu hình một lượt**, và **điều kiện máy khác nhau** (A và B
lúc RAM khả dụng xuống 451–454 MB, C lúc không dưới 2.093 MB). Ngày 18/12, cùng một cấu hình cho p95 ở bậc 100 từ 5.026 tới
30.002 ms giữa ba lượt, nên chênh lệch nhỏ không đáng tin; chỉ chênh lệch lớn mới đáng nói, và cũng không quy hết cho số
tiến trình được.

- **25 người ảo: ba cấu hình như nhau.** Thông lượng 7,35–7,36 yêu cầu/giây, p95 128,0–150,8 ms, không lỗi. Ở mức tải này
  số tiến trình không đổi gì.
- **50 người ảo: p95 là 682,1 ms với một tiến trình, 265,1 ms với hai, 218,8 ms với bốn**, không cấu hình nào vượt ngưỡng
  2 giây. Chênh lệch 2,6 và 3,1 lần đủ lớn để đáng nói, nhưng bậc này của A và B còn có một mẫu hoán đổi 11–14 nghìn
  trang/giây, và C có 13 lỗi (dưới đây). Chỉ kết luận được rằng hai và bốn tiến trình không tệ hơn một tiến trình ở bậc
  50; không xếp hạng B và C.
- **75 người ảo: hai và bốn tiến trình như nhau** (thông lượng 21,00 và 20,94 yêu cầu/giây; p95 853,9 và 922,0 ms; không
  lỗi), cùng dưới ngưỡng. Bậc 75 của một tiến trình vượt ngưỡng (p95 3.889,0 ms) nhưng **có đợt hoán đổi 66.632 trang/giây**,
  kèm 21.602 ở mẫu kế tiếp: phép đo **không tách được** tải của bậc khỏi áp lực bộ nhớ của máy, nên không dùng bậc này để so
  sánh.
- **100 người ảo: một tiến trình sập, hai tiến trình vượt ngưỡng, bốn tiến trình không vượt.** Một tiến trình: 296 yêu cầu
  hết giờ 30 giây (63,79 %) và 80 lỗi `QueuePool limit of size 5 overflow 10 reached` trong nhật ký; trong cửa sổ của bậc
  này máy không có đợt hoán đổi lớn (lớn nhất 1.743 trang/giây). Hai tiến trình: p95 3.547,5 ms, vượt 2 giây, không lỗi.
  Bốn tiến trình: p95 1.557,7 ms, không lỗi, thông lượng 26,77. Hai điều phải giữ khi đọc: bậc 100 của cả ba chạy trên hàng
  đợi điều phối lớn (581, 677 và 643 hồ sơ ở đầu bậc, so với 390 ngày 18/12), và C chạy lúc máy dư RAM còn B thì không.
- **Ngưỡng theo quy tắc của kịch bản** (lỗi trên 5 % hoặc p95 trên 2 giây): một tiến trình vượt ngưỡng ở bậc 100, không
  kèm hoán đổi lớn (bậc 75 cũng vượt nhưng không dùng để so), nên ngưỡng nằm ở 100 người ảo hoặc thấp hơn; hai tiến trình
  nằm giữa 75 và 100; bốn tiến trình **chưa vượt ở bậc nào, tức từ 100 người ảo trở lên**, chưa đo bậc trên 100.
  Thông lượng bậc 100 của bốn tiến trình (26,77) đã sát trần tính từ kịch bản (không đo): 100 người ảo nghỉ trung bình
  3,5 giây giữa hai thao tác thì không quá khoảng 28,6 yêu cầu/giây, nên bậc 100 chưa phải chỗ chạm trần của bốn tiến
  trình.
- **CPU**: dịch vụ ứng dụng một tiến trình đứng ở khoảng 1,2 lõi (119,36–120,52 %) từ bậc 50 trở đi; hai tiến trình lên
  257,75 % (khoảng 2,6 lõi) ở bậc 100; bốn tiến trình 266,41 % (khoảng 2,7 lõi), chưa dùng hết bốn lõi vì tải chưa đòi.
  PostgreSQL ở bậc 100 dùng 25,92 % (A), 57,14 % (B) và 59,55 % (C) CPU.
- **Bộ nhớ**: mỗi tiến trình thêm khoảng 92–105 MiB lúc rảnh (92,4 / 209,4 / 384,2 MiB với một / hai / bốn tiến trình); đỉnh
  ở bậc 100 là 218,4 / 449,9 / 561,7 MiB.
- **Kết nối PostgreSQL**: một tiến trình giữ tới 15 và hai tiến trình tới 30, đúng bằng trần của bể (1 × 15 và 2 × 15), tức
  bể dùng hết ở bậc nặng; bốn tiến trình giữ tới 28 trên trần 60. Công thức ở mục *Số kết nối PostgreSQL* bên dưới.
- **Bốn tiến trình, bậc 50: 13 yêu cầu hết giờ 30 giây (0,93 %), chưa giải thích được.** Chúng gom thành ba đợt (giây 3–5,
  36–39 và 71–73 của bậc; 25 yêu cầu nếu tính cả 10 giây khởi động, không nằm trong cửa sổ đo) và **không để lại dấu nào ở
  cổng API lẫn dịch vụ ứng dụng**: nhật ký truy cập của cả hai đều có 8.120 dòng, bằng 8.109 yêu cầu có phản hồi cộng 11 lời
  gọi ngoài số đo của kịch bản; không dòng nào lỗi, và không yêu cầu nào chậm quá 3 giây trước bậc 100. Loại trừ được bể kết
  nối (không lỗi `QueuePool`), hoán đổi bộ nhớ (lớn nhất 559 trang/giây trong bậc) và CPU (đỉnh 85,35 %); **chưa loại trừ
  được** đường từ kịch bản vào cổng API trên máy này. 12 người ảo kẹt 30 giây cũng là 12 người không gửi yêu cầu, nên
  thông lượng bậc 50 của C (12,75) thấp hơn A và B (14,21 và 14,69) vì lỗi này. Không chạy lượt hai nên không biết lỗi có
  lặp lại không.
- **Chưa đo**: lượt thứ hai của từng cấu hình, bậc trên 100 người ảo, bể kết nối khác mặc định, nhiều **bản** container
  dịch vụ ứng dụng sau cổng API, cấu hình tối thiểu (Docker 4 GB).

### Số kết nối PostgreSQL

Từ #602, số tiến trình `uvicorn` và bể kết nối cơ sở dữ liệu đặt được bằng bốn biến `.env` — `BACKEND_WORKERS`,
`DATABASE_POOL_SIZE`, `DATABASE_MAX_OVERFLOW`, `DATABASE_POOL_TIMEOUT_SECONDS`, bảng ở trang
[Cấu hình](../cau-hinh/). Mặc định giữ đúng hành vi cũ: một tiến trình, bể 5 kết nối thường trực cộng 10 tràn, chờ 30
giây. Số kết nối PostgreSQL mà dịch vụ ứng dụng có thể giữ cùng lúc:

```text
số tiến trình × (DATABASE_POOL_SIZE + DATABASE_MAX_OVERFLOW)
  + số luồng thời gian thực đang mở
  + các dịch vụ khác
```

- **Bể là của mỗi tiến trình**, nên nhân theo số tiến trình: mặc định mỗi tiến trình tối đa 15 kết nối, tức 15 / 30 / 60
  ở một / hai / bốn tiến trình.
- **Mỗi luồng thời gian thực đang mở giữ một kết nối `LISTEN` riêng, ngoài bể** — không phải mỗi tiến trình một kết nối.
  Đo trên cụm hai tiến trình: 8 luồng mở thì 8 kết nối `LISTEN`, 10 luồng thì 10. Mỗi tiến trình nhận tối đa 40 luồng
  (`realtime_max_streams` trong `backend/app/config.py`, biến `DXLAB_REALTIME_MAX_STREAMS`; tệp Compose chưa truyền biến
  này nên `.env` chưa đặt được), nên trần của phần này là 40 × số tiến trình. Kịch bản đo tải không mở luồng thời gian
  thực, nên số kết nối đo được ở bảng trên không có phần này.
- **Các dịch vụ khác**: ở cụm tám dịch vụ, đo được Keycloak giữ 3 kết nối và Superset giữ 1.
- **Giới hạn**: `max_connections` của PostgreSQL ở ảnh đang dùng là **100**, trong đó 3 dành riêng cho quản trị
  (`superuser_reserved_connections`), nên tính **97** cho các dịch vụ. Vượt thì PostgreSQL từ chối kết nối mới.

Ví dụ với bể mặc định: bốn tiến trình dùng tới 60 kết nối cho bể, cộng 4 của Keycloak và Superset, còn lại 97 − 60 − 4 =
33 cho luồng thời gian thực — trong khi mỗi tiến trình cho phép tới 40 luồng. Tăng số tiến trình hay kích thước bể thì
kiểm lại công thức trước.

### Bộ nhớ trong tiến trình

Mỗi tiến trình có bộ nhớ riêng, nên mọi thứ dịch vụ ứng dụng nhớ trong bộ nhớ đều **nhân theo số tiến trình**. Đã đọc
từng chỗ trong `backend/app` (tìm bằng `lru_cache`, biến mô-đun có thể đổi và `global`): không chỗ nào cho kết quả sai
khi chạy nhiều tiến trình, chỉ tốn thêm hoặc đo thiếu.

**Đúng khi nhiều tiến trình** — đã kiểm trên cụm hai tiến trình ngày 20/12:

- *Bộ quét nền*: mỗi tiến trình có vòng quét riêng, nhưng mỗi lượt xin khóa tư vấn của PostgreSQL nên chỉ một bản quét,
  bản kia bỏ lượt lặng lẽ. Theo dõi bảng nhịp 146 giây: mỗi chu kỳ chỉ một lượt quét ghi nhịp (lúc tiến trình này, lúc
  tiến trình kia), và `runner_pid` của bốn bộ quét có mặt ở cả hai tiến trình. 8 hồ sơ quá hạn đủ điều kiện leo thang
  được leo thang đúng 8 lần, không hồ sơ nào hai lần.
- *Giới hạn tốc độ*: bộ đếm nằm trong bảng `rate_limit_hits` của PostgreSQL. 45 yêu cầu tạo hồ sơ song song của một
  người dùng (giới hạn 30 mỗi 60 giây) cho đúng 30 mã `201` và 15 mã `429`; bộ đếm theo tiến trình sẽ cho tới 60 yêu cầu
  qua.
- *Cập nhật thời gian thực*: gửi một lời nhắn, cả 8 trên 8 luồng mở — ở tiến trình nào cũng vậy — nhận đúng tin
  (`NOTIFY` của PostgreSQL tới mọi `LISTEN`).

**Nhân theo số tiến trình — tốn thêm, không sai:**

- *Khuyến nghị cho màn Quy trình thực tế* (chỉ khi bật mô hình ngôn ngữ, hồ sơ Compose `tri-tue`): bộ nhớ đệm (tối đa 64
  mục), tập khóa "đang sinh" và hàng đợi sinh là của từng tiến trình. Cùng một khuyến nghị có thể được sinh một lần ở
  mỗi tiến trình — mô hình bị gọi tới N lần, máy chủ mô hình xử lý lần lượt — và màn hiện "đang sinh" tới khi lần hỏi
  trúng một tiến trình đã có kết quả. Kết quả không lệch: mô hình chạy với `temperature` bằng 0.
- *Token dịch vụ Keycloak, khóa ký (JWKS), mã nhúng bảng điều khiển Superset, danh bạ người nhận thư (nhớ 120 giây)*:
  mỗi tiến trình tự lấy, nên thêm N lần gọi lúc đầu.

**Đo thiếu:** bộ đếm `/metrics` — mỗi lần lấy chỉ thấy phần của tiến trình trả lời; giới hạn ở trang
[Cấu hình](../cau-hinh/).

### Khi vượt ngưỡng

Theo số đo trên, dịch vụ ứng dụng là chỗ chạm trần trước. Các hướng, kèm tệp làm căn cứ:

1. **Chạy nhiều tiến trình, rồi nhiều bản, dịch vụ ứng dụng.** Một tiến trình `uvicorn` chỉ dùng khoảng 1,2–1,3 lõi dù
   máy có 24 luồng, nên thêm lõi cho một tiến trình không thêm sức chứa. Từ #602, `BACKEND_WORKERS` chạy nhiều tiến trình
   trong cùng một container (`backend/docker-entrypoint.sh`). Đo ngày 20/12, mỗi cấu hình một lượt trên máy có điều kiện khác
   nhau: một tiến trình vượt ngưỡng ở bậc 100 người ảo, hai tiến trình nằm giữa 75 và 100, bốn tiến trình chưa vượt ở bậc
   nào (mục *Đọc kết quả ngày 20/12*). Đó là nhiều **tiến trình** trong một container, **chưa phải nhiều bản** container sau
   cổng API: cổng cân bằng vòng tròn (`type: roundrobin`) tới danh sách `nodes` của `infra/cong-api/apisix.yaml`, hiện có
   một nút `backend:8000`, và nhiều bản **chưa được đo**. Dịch vụ đã được thiết kế cho nhiều bản và nhiều tiến trình: bộ
   quét nền xin khóa tư vấn của PostgreSQL, bản nào không xin được thì bỏ lượt (`backend/app/workflow/nhip_quet.py`); bộ đếm
   giới hạn tốc độ nằm trong bảng `rate_limit_hits` của PostgreSQL chứ không trong bộ nhớ tiến trình
   (`backend/app/rate_limit.py`); đồng hồ hạn tính bằng hàm `so_giay_lam_viec` của PostgreSQL lúc đọc
   (`backend/app/rules/han_cho.py`). Cái giá: bể kết nối cơ sở dữ liệu là của **mỗi tiến trình**, nên số kết nối PostgreSQL
   nhân theo số tiến trình (công thức ở mục *Số kết nối PostgreSQL*; kiểm với `max_connections` trước khi tăng), và các bộ
   nhớ đệm trong tiến trình cũng nhân theo (mục *Bộ nhớ trong tiến trình*).
2. **Tách dịch vụ ra máy riêng.** Địa chỉ các dịch vụ là biến môi trường của dịch vụ ứng dụng trong
   `infra/docker-compose.yml` (`DXLAB_DATABASE_URI`, `DXLAB_KEYCLOAK_INTERNAL_URL` và `DXLAB_OIDC_JWKS_URL`,
   `DXLAB_MINING_URL`, `DXLAB_SUPERSET_INTERNAL_URL`); chuyển cơ sở dữ liệu, Keycloak, khai phá hay Superset sang máy khác
   bắt đầu bằng việc đổi các biến này. Theo số đo ngày 18/12, PostgreSQL mới dùng 25,41–27,35 % CPU và 152,5 MiB ở bậc 100
   nên chưa phải chỗ nghẽn (ngày 20/12, với bốn tiến trình: 59,55 % CPU, chưa tới một lõi); Keycloak tốn bộ nhớ nhất nhưng
   ít CPU. Phép đo không nói gì về khai phá và Superset vì không gọi chúng.
3. **Nâng máy.** Thêm lõi hay thêm bộ nhớ không thêm sức chứa cho một tiến trình dịch vụ ứng dụng: số đo cho thấy nó chỉ
   dùng khoảng 1,2–1,3 lõi, và cả cụm chỉ tăng khoảng 250 MiB bộ nhớ khi tải lên. Lõi nhanh hơn có thể giúp một tiến trình,
   nhưng chưa đo. Máy lớn hơn có ích để chứa nhiều tiến trình hoặc nhiều bản (mục 1; mỗi tiến trình thêm khoảng 92–105 MiB
   lúc rảnh) và để máy không phải hoán đổi bộ nhớ, như đã thấy ở lượt 2 và 3 ngày 18/12 và ở bậc 75 của một tiến trình ngày 20/12.

### Chạy lại phép đo

Cần cụm thử (`scripts/kiem_chung/cum_thu.py`), không chạy trên cụm đang dùng thật: kịch bản từ chối mọi địa chỉ không phải
cổng của cụm thử. Trên Linux và macOS:

```bash
export GATEWAY_RATE_LIMIT_COUNT=1000000 RATE_LIMIT_CREATE_CASE_MAX=1000000   # chỉ cho cụm thử
export BACKEND_WORKERS=2                                                      # tùy chọn: số tiến trình, mặc định 1
python -m scripts.kiem_chung.cum_thu dung
# LUÔN truyền --container: mặc định của lệnh nạp là cụm đang dùng thật
python scripts/nap_du_lieu_trinh_dien.py --xac-nhan --container thu-postgres
python -m scripts.kiem_chung.do_tai --ra ket-qua.json                         # phép đo, một lệnh
```

Trên PowerShell, thay hai dòng `export` bằng `$env:GATEWAY_RATE_LIMIT_COUNT = "1000000"; $env:RATE_LIMIT_CREATE_CASE_MAX = "1000000"; $env:BACKEND_WORKERS = "2"`.
Phép đo mặc định (bốn bậc) kéo dài khoảng mười phút và in bảng từng bậc; `--help` liệt kê các tham số. Hồ sơ mang tiêu đề
`[Đo tải]` do kịch bản tạo không gỡ ra được (nhật ký sự kiện chỉ ghi thêm); muốn nền sạch thì `cum_thu go` rồi dựng lại, và
làm thế giữa các lượt nếu muốn so sánh các lượt với nhau.

Đợt đo ngày 20/12 chạy `do_tai --bac 25,50,75,100 --chay-het`: `--chay-het` không dừng tăng bậc khi vượt ngưỡng, để cấu
hình nào cũng có đủ bốn bậc. Tệp kết quả JSON ghi cấu hình thật của dịch vụ ứng dụng (`cum.dich_vu_ung_dung`: số tiến
trình và ba thông số bể) và giờ máy của từng bậc (`bat_dau_may`, `ket_thuc_may`), để đặt cạnh RAM khả dụng, trang hoán
đổi mỗi giây của Windows (`typeperf`) và số kết nối PostgreSQL (`pg_stat_activity`) lấy mẫu ở ngoài kịch bản.

## Cách 1 — cài từ bản phát hành

Dành cho người chỉ muốn dựng và dùng thử. Không cần Git.

1. Mở trang [Releases](https://github.com/AlaVox-lab/corelens/releases), chọn bản mang nhãn
   **Latest**, tải tệp **Source code (tar.gz)**
2. Bật Docker Desktop và chờ tới khi nó báo đang chạy
3. Mở terminal ở thư mục chứa tệp vừa tải và chạy bốn lệnh dưới. Thay `2.1.0` bằng phiên bản đã
   tải — tệp nén giải ra thư mục `corelens-<phiên bản>`, không phải `corelens`

Windows — PowerShell (Windows 10 và 11 có sẵn lệnh `tar`):

```powershell
tar -xzf corelens-2.1.0.tar.gz
cd corelens-2.1.0\infra
Copy-Item .env.example .env
docker compose --env-file .env up -d --build
```

Linux và macOS:

```bash
tar -xzf corelens-2.1.0.tar.gz
cd corelens-2.1.0/infra
cp .env.example .env
docker compose --env-file .env up -d --build
```

## Cách 2 — cài từ kho mã

Dành cho người sẽ sửa mã và gửi đóng góp. Cần thêm Git.

```bash
git clone https://github.com/AlaVox-lab/corelens.git
cd corelens/infra
cp .env.example .env
docker compose --env-file .env up -d --build
```

Lần dựng đầu mất khoảng **10–20 phút** tùy tốc độ mạng: tải ảnh chứa và dựng bốn ảnh — dịch vụ ứng
dụng, dịch vụ khai phá, cổng người dùng, và ảnh dẫn xuất cho Superset. Cổng API dùng nguyên ảnh chính thức
của Apache APISIX, không dựng.

## Kiểm cụm đã lên

```bash
docker compose --env-file .env ps
```

Chạy trong thư mục `infra`. Sáu dịch vụ `postgres`, `backend`, `cong-api`, `frontend`, `superset`,
`khai-pha` phải báo `healthy`; `keycloak` và `seaweedfs` báo `Up`. Keycloak cần thêm khoảng một phút mới
nhận đăng nhập.

Kiểm sâu hơn: đăng nhập bằng tài khoản quản trị viên `khanh.vo` rồi mở màn **Hệ thống**
(`http://localhost:3000/he-thong`) — màn báo trạng thái từng tầng, kể cả việc bộ quy tắc quy
trình đã nạp đủ hay chưa. Chưa đăng nhập thì xem `http://localhost:9080/health` (qua cổng API).

:::note
Nếu bộ quy tắc quy trình khai sai — có ngõ cụt, có trạng thái không tới được, có bước không vai
nào đi được — **cụm dừng khởi động** thay vì chạy với luồng hỏng. Xem nhật ký bằng
`docker compose --env-file .env logs postgres`.
:::

## Các dịch vụ sau khi dựng xong

| Dịch vụ | Địa chỉ | Tài khoản mặc định |
|---|---|---|
| **Cổng người dùng** | `http://localhost:3000` | tài khoản mẫu, xem [Tài khoản mẫu](../../huong-dan/tai-khoan-mau/) |
| **Cổng API** — cửa vào duy nhất của API, tài liệu API | `http://localhost:9080/docs` | access token của Keycloak, trừ `/health*` và tài liệu |
| Keycloak — định danh | `http://localhost:8080` | `admin` / `admin` |
| Apache Superset — báo cáo | `http://localhost:8088` | `admin` / `admin` |
| SeaweedFS — lưu trữ tệp, S3 API | `http://localhost:8333` | xem `.env` |

Dịch vụ ứng dụng (`8000`) và PostgreSQL (`5432`) chỉ nghe trong mạng Compose. Người phát triển cần gọi
thẳng dịch vụ hay mở cơ sở dữ liệu bằng công cụ trên máy thì thêm tệp ghi đè thứ hai — trong `infra`:

```bash
docker compose --env-file .env -f docker-compose.yml -f docker-compose.phat-trien.yml up -d
```

Hai cổng đó lấy từ `BACKEND_PORT` và `POSTGRES_PORT` trong `.env`. Đừng dùng tệp này khi triển khai thật.
Thêm hay bỏ tệp này trên cụm đang chạy thì Compose dựng lại hai container đó (dữ liệu giữ nguyên trong
volume); Keycloak mất kết nối cơ sở dữ liệu vài giây, đăng nhập có thể báo lỗi trong lúc đó rồi tự hết.
Các kịch bản trong `scripts/` (nạp dữ liệu trình diễn, sao lưu, kiểm nâng cấp…) đi qua `docker exec`, không
cần tệp này.

## Dịch vụ tùy chọn

Cụm mặc định chạy thủ công hoàn toàn và không tải mô hình nào. Mỗi phần dưới bật riêng, bằng một hồ sơ
Compose hay một lệnh, tắt đi thì phần còn lại vẫn chạy:

| Phần | Bật để làm gì | Thêm tài nguyên |
|---|---|---|
| [Mô hình ngôn ngữ](../../cai-dat/mo-hinh-ngon-ngu/) — hồ sơ `tri-tue` | Gợi ý loại, mức ưu tiên, phòng cho điều phối viên; hồ sơ đã giải quyết tương tự trên biểu mẫu gửi | khoảng 2 GB bộ nhớ, 3 GB ổ đĩa khi bật cả hai mô hình |
| [Thông báo thư và quét mã độc](../../cai-dat/thu-va-quet-tep/) — hồ sơ `thu-thu`, `quet-tep` | Gửi thư khi hồ sơ tới bước cần người nhận thao tác hay sắp tự chuyển; quét tệp đính kèm bằng ClamAV | ClamAV khoảng 1 GB bộ nhớ |
| [Kho tri thức](../../cai-dat/kho-tri-thuc/) — hồ sơ `tri-thuc` | Wiki.js đăng nhập một lần, bài hướng dẫn hiện trong gợi ý lúc soạn yêu cầu | khoảng 300 MiB bộ nhớ |
| [Xác thực hai lớp](../../cai-dat/xac-thuc-hai-lop/) — một lệnh | Mã dùng một lần (TOTP) khi đăng nhập, chỉ bằng cấu hình Keycloak | — |

Bảng điều khiển trống vì cụm mới chưa có hồ sơ: nạp vài trăm hồ sơ giả theo mục *Dữ liệu trình diễn* ở
trang [Màn Hệ thống](../../quan-tri/he-thong/). Nâng lên bản mới: [Nâng cấp](../../cai-dat/nang-cap/); sao
lưu tay cả cụm: [Sao lưu và khôi phục](../../cai-dat/sao-luu/).

## Trước khi dùng thật

Cụm dựng từ `.env.example` là cụm **trình diễn**: mật khẩu, khóa và mười ba tài khoản mẫu đều công khai.
Hệ thống không tự chặn chúng — người cài thường tạo thêm tài khoản thử của riêng mình, và không phần mềm nào
đoán đúng được tài khoản nào là mẫu. Trước khi đưa người dùng thật vào:

1. Trong `infra/.env`, đổi mọi giá trị ghi "BẮT BUỘC đổi": mật khẩu cơ sở dữ liệu, khóa kho tệp, bí mật
   của các client, khóa phiên, khóa Superset, mật khẩu quản trị Keycloak và Superset (`admin/admin`). Tệp
   `.env` thật không bao giờ được commit lên kho mã
2. Trong Keycloak (`http://localhost:8080`, realm `dx-os-lab`), xóa các tài khoản mẫu, chỉ giữ một tài khoản
   quản trị, rồi tạo tài khoản thật theo nhu cầu. Tắt (hoặc đổi bí mật) ba client tích hợp mẫu
   `dx-integration`, `dx-integration-truong-phong`, `dx-integration-duyet` nếu không dùng — hai client sau
   chỉ để chạy ví dụ quy trình thứ hai. Ở client `dx-portal`, tắt *Direct access grants* (đăng nhập thẳng
   bằng tên và mật khẩu): realm mẫu bật nó cho bộ kiểm thử, còn cổng luôn đăng nhập qua trang Keycloak
3. Realm mẫu đã bật chống dò mật khẩu (khóa tạm sau 10 lần sai, tự mở) và chính sách mật khẩu tối thiểu
   8 ký tự; cụm dựng trước bản đó áp bằng `python scripts/xac_thuc_hai_lop.py chong-do` (xem
   [Nâng cấp](../../cai-dat/nang-cap/)). Muốn chặt hơn, sửa *Realm settings → Security defenses* và
   *Authentication → Policies*. `sslRequired` để `none` vì cụm mẫu chạy `http://localhost`; khi đưa lên tên
   miền có HTTPS, đổi thành `external` (hoặc `all`). Cổng gọi Keycloak qua địa chỉ nội bộ
   `OIDC_ISSUER_INTERNAL` (trong `infra/docker-compose.yml`): để `http://keycloak:8080/…` thì chặng đó đi
   HTTP trong mạng nội bộ; đổi sang địa chỉ `https://` thì cổng bắt buộc HTTPS ở chặng đó, không cần sửa mã
4. Sao lưu một lần ngay sau khi cấu hình xong — [Sao lưu và khôi phục](../../cai-dat/sao-luu/)

Báo lỗ hổng bảo mật theo
[`SECURITY.md`](https://github.com/AlaVox-lab/corelens/blob/main/SECURITY.md).
