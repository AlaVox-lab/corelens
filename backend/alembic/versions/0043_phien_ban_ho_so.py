# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# Phiên bản hồ sơ — khóa lạc quan cho lệnh đi bước (#425).
#
# Mã bản sửa    : 0043_phien_ban_ho_so
# Sửa đổi từ    : 0042_ten_vai
#
# Cửa chuyển trạng thái đã khóa dòng hồ sơ, nên hai người bấm cùng lúc không tạo hai lần chuyển. Còn hở một
# trường hợp: bước của người thứ hai VẪN hợp lệ từ trạng thái hiện tại, nhưng họ quyết định trên trang đã cũ —
# hồ sơ vừa quay lại *Đang xử lý* sau một lần bổ sung thông tin mà người xử lý chưa đọc. Cột `requests.version`
# đánh số mỗi lần hồ sơ đổi: `perform_transition` tăng nó đúng 1 ở mỗi lần chuyển thành công (kể cả cạnh tự trỏ,
# bước hệ thống leo thang / tự trả về / tự đóng), người dùng gửi lại số họ đang xem làm `expected_version`, lệch
# thì từ chối 409 và hồ sơ đứng nguyên.
#
# Hồ sơ cũ mang `version = 1` — mặc định của cột. Mốc 1 không nói hồ sơ đã đổi mấy lần (con số đó nằm ở nhật ký
# sự kiện), chỉ là điểm xuất phát: khóa lạc quan chỉ so sánh số hai lần đọc, nên không cần bằng số dòng nhật ký.
# PostgreSQL thêm cột có mặc định hằng không ghi lại cả bảng, nên bản sửa chạy nhanh kể cả khi hồ sơ nhiều.
#
# Mặc định giữ lại ở cơ sở dữ liệu (`server_default`): các đường nạp SQL thô — dữ liệu trình diễn, bài kiểm —
# chèn hồ sơ mà không biết có cột này vẫn hợp lệ.
#
# Chỉ thêm một cột: nâng cấp cụm cũ bằng `up -d --build`, không `down -v`.

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0043_phien_ban_ho_so"
down_revision: str | None = "0042_ten_vai"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "requests",
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("requests", "version")
