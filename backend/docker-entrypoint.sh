#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# Điểm vào của ảnh chứa dịch vụ ứng dụng.
#
# Chạy migration trước rồi mới khởi động máy chủ. Thứ tự này bảo đảm ứng dụng không
# bao giờ phục vụ yêu cầu trên một lược đồ cũ.

set -euo pipefail

# Số tiến trình của máy chủ (#602). Kiểm NGAY ĐẦU, trước migration: cấu hình sai thì dừng với một câu rõ ràng
# thay vì đã chạy migration xong rồi mới lỗi, và `--workers` nhận chữ lạ sẽ báo lỗi của uvicorn bằng tiếng Anh.
# Mặc định 1 là đúng hành vi trước #602. Cùng biến với trường `backend_workers` của app/config.py.
SO_TIEN_TRINH="${DXLAB_BACKEND_WORKERS:-1}"
if ! [[ "$SO_TIEN_TRINH" =~ ^[1-9][0-9]*$ ]]; then
    echo "==> Lỗi cấu hình: DXLAB_BACKEND_WORKERS (biến BACKEND_WORKERS trong .env) phải là số nguyên từ 1 trở lên, nhận được '${SO_TIEN_TRINH}'. Dịch vụ không khởi động." >&2
    exit 1
fi

echo "==> Áp dụng migration"

# Từ #254 Alembic sở hữu cả lược đồ cấu hình của engine (bản sửa gốc 0000), nên cụm dựng
# mới đi trọn chuỗi từ cơ sở dữ liệu trống, còn cụm cũ chỉ chạy các bản sửa còn thiếu.
alembic upgrade head

echo "==> Nạp và kiểm tra cấu hình quy trình"

# Lần đầu nạp dữ liệu khởi tạo từ /seed (infra/seed/); lần nào cũng kiểm nhất quán đồ thị.
# Cấu hình hỏng thì lệnh thoát mã lỗi và dịch vụ không lên — xem app/cau_hinh/khoi_tao.py.
python -m app.cau_hinh.khoi_tao

echo "==> Khởi động máy chủ ứng dụng (${SO_TIEN_TRINH} tiến trình)"

# Không dùng dòng truy cập của uvicorn: lớp giữa app/quan_sat.py ghi dòng truy cập dạng JSON, mang
# mã yêu cầu và thời gian xử lý (#247)
#
# Nhiều tiến trình (#602): migration và nạp dữ liệu khởi tạo ở trên chạy MỘT lần, trong tiến trình này, trước khi
# `uvicorn` sinh các tiến trình làm việc — không tiến trình nào chạy lại chúng. `--workers 1` (mặc định) giống hệt
# không đặt: uvicorn chạy thẳng, không có tiến trình giám sát riêng.
exec uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers "${SO_TIEN_TRINH}" \
    --proxy-headers \
    --no-access-log
