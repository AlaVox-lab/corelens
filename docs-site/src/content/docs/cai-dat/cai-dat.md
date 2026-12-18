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

Mục này ghi cụm mặc định phục vụ được bao nhiêu người thao tác cùng lúc **trên một máy cụ thể**, đo bằng kịch bản
`scripts/kiem_chung/do_tai.py`. Đọc số cùng điều kiện đo bên dưới: máy khác cho số khác, và phép đo **chưa chạy ở
cấu hình tối thiểu** của bảng trên.

### Điều kiện đo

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

### Kết quả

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

### Đọc kết quả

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
- **Chưa đo**: cấu hình tối thiểu (Docker 4 GB), bậc trên 100 người ảo, bậc nằm giữa 50 và 100, nhiều bản dịch vụ ứng dụng,
  bảng điều khiển Superset và khai phá quy trình (kịch bản không gọi hai thứ này), và lớp cổng người dùng.

### Khi vượt ngưỡng

Theo số đo trên, dịch vụ ứng dụng là chỗ chạm trần trước. Các hướng, kèm tệp làm căn cứ:

1. **Chạy nhiều bản dịch vụ ứng dụng sau cổng API.** Một bản chỉ dùng khoảng 1,2–1,3 lõi dù máy có 24 luồng (chạy một tiến
   trình `uvicorn`, `backend/docker-entrypoint.sh`), nên thêm lõi cho một bản không thêm sức chứa. Dịch vụ đã được thiết kế
   cho nhiều bản: bộ quét nền xin khóa tư vấn của PostgreSQL, bản nào không xin được thì bỏ lượt
   (`backend/app/workflow/nhip_quet.py`); bộ đếm giới hạn tốc độ nằm trong bảng `rate_limit_hits` của PostgreSQL chứ không
   trong bộ nhớ tiến trình (`backend/app/rate_limit.py`); đồng hồ hạn tính bằng hàm `so_giay_lam_viec` của PostgreSQL lúc đọc
   (`backend/app/rules/han_cho.py`). Cổng API cân bằng vòng tròn (`type: roundrobin`) tới danh sách `nodes` của
   `infra/cong-api/apisix.yaml`, hiện có một nút `backend:8000`. Mỗi bản có bể kết nối cơ sở dữ liệu riêng tối đa 15 kết nối
   (5 thường trực và 10 tràn, mặc định của SQLAlchemy; `backend/app/db.py` không đặt lại và bản `2.0.1` không có cấu hình
   cho việc này), nên *n* bản dùng tới 15·*n* kết nối PostgreSQL: kiểm `max_connections` của PostgreSQL trước. **Chưa đo với
   nhiều bản**, nên chưa có số về mức tăng.
2. **Tách dịch vụ ra máy riêng.** Địa chỉ các dịch vụ là biến môi trường của dịch vụ ứng dụng trong
   `infra/docker-compose.yml` (`DXLAB_DATABASE_URI`, `DXLAB_KEYCLOAK_INTERNAL_URL` và `DXLAB_OIDC_JWKS_URL`,
   `DXLAB_MINING_URL`, `DXLAB_SUPERSET_INTERNAL_URL`); chuyển cơ sở dữ liệu, Keycloak, khai phá hay Superset sang máy khác
   bắt đầu bằng việc đổi các biến này. Theo số đo, PostgreSQL mới dùng 25,41–27,35 % CPU và 152,5 MiB ở bậc 100 nên chưa
   phải chỗ nghẽn; Keycloak tốn bộ nhớ nhất nhưng ít CPU. Phép đo không nói gì về khai phá và Superset vì không gọi chúng.
3. **Nâng máy.** Thêm lõi hay thêm bộ nhớ không thêm sức chứa cho một bản dịch vụ ứng dụng: số đo cho thấy nó chỉ dùng khoảng
   1,2–1,3 lõi, và cả cụm chỉ tăng khoảng 250 MiB bộ nhớ khi tải lên. Lõi nhanh hơn có thể giúp một bản, nhưng chưa đo. Máy
   lớn hơn có ích để chứa nhiều bản (mục 1) và để máy không phải hoán đổi bộ nhớ, như đã thấy ở lượt 2 và 3.

### Chạy lại phép đo

Cần cụm thử (`scripts/kiem_chung/cum_thu.py`), không chạy trên cụm đang dùng thật: kịch bản từ chối mọi địa chỉ không phải
cổng của cụm thử. Trên Linux và macOS:

```bash
export GATEWAY_RATE_LIMIT_COUNT=1000000 RATE_LIMIT_CREATE_CASE_MAX=1000000   # chỉ cho cụm thử
python -m scripts.kiem_chung.cum_thu dung
# LUÔN truyền --container: mặc định của lệnh nạp là cụm đang dùng thật
python scripts/nap_du_lieu_trinh_dien.py --xac-nhan --container thu-postgres
python -m scripts.kiem_chung.do_tai --ra ket-qua.json                         # phép đo, một lệnh
```

Trên PowerShell, thay dòng `export` bằng `$env:GATEWAY_RATE_LIMIT_COUNT = "1000000"; $env:RATE_LIMIT_CREATE_CASE_MAX = "1000000"`.
Phép đo mặc định (bốn bậc) kéo dài khoảng mười phút và in bảng từng bậc; `--help` liệt kê các tham số. Hồ sơ mang tiêu đề
`[Đo tải]` do kịch bản tạo không gỡ ra được (nhật ký sự kiện chỉ ghi thêm); muốn nền sạch thì `cum_thu go` rồi dựng lại, và
làm thế giữa các lượt nếu muốn so sánh các lượt với nhau.

## Cách 1 — cài từ bản phát hành

Dành cho người chỉ muốn dựng và dùng thử. Không cần Git.

1. Mở trang [Releases](https://github.com/AlaVox-lab/corelens/releases), chọn bản mang nhãn
   **Latest**, tải tệp **Source code (tar.gz)**
2. Bật Docker Desktop và chờ tới khi nó báo đang chạy
3. Mở terminal ở thư mục chứa tệp vừa tải và chạy bốn lệnh dưới. Thay `2.0.1` bằng phiên bản đã
   tải — tệp nén giải ra thư mục `corelens-<phiên bản>`, không phải `corelens`

Windows — PowerShell (Windows 10 và 11 có sẵn lệnh `tar`):

```powershell
tar -xzf corelens-2.0.1.tar.gz
cd corelens-2.0.1\infra
Copy-Item .env.example .env
docker compose --env-file .env up -d --build
```

Linux và macOS:

```bash
tar -xzf corelens-2.0.1.tar.gz
cd corelens-2.0.1/infra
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
