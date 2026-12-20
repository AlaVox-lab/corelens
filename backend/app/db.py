# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# Kết nối cơ sở dữ liệu dùng chung cho toàn dịch vụ.

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import Settings, get_settings


def tao_engine(cau_hinh: Settings) -> Engine:
    """Dựng engine với bể kết nối theo cấu hình (#602).

    Ba thông số của bể là của MỖI tiến trình dịch vụ: kích thước (kết nối thường trực), số tràn (kết nối thêm khi
    cạn) và thời gian chờ một kết nối rảnh. Mặc định 5, 10 và 30 giây — đúng mặc định của SQLAlchemy mà mã dùng
    trước #602 — nên không đặt biến nào thì không có gì đổi. Tách thành hàm để bài kiểm dựng được engine với
    cấu hình tùy ý mà không phải nạp lại mô-đun.

    `pool_pre_ping` bắt kết nối đã chết trước khi dùng. Cần thiết vì PostgreSQL trong cụm Docker có thể khởi
    động lại độc lập với dịch vụ ứng dụng.
    """
    return create_engine(
        cau_hinh.database_uri,
        echo=cau_hinh.database_echo,
        pool_pre_ping=True,
        pool_size=cau_hinh.database_pool_size,
        max_overflow=cau_hinh.database_max_overflow,
        pool_timeout=cau_hinh.database_pool_timeout_seconds,
    )


engine = tao_engine(get_settings())

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Lớp gốc cho mọi mô hình dữ liệu.

    Lưu ý quan trọng cho #62 và về sau: lược đồ các bảng cấu hình của engine máy trạng
    thái KHÔNG sinh từ đây. Chúng viết bằng SQL thô trong bản sửa gốc
    alembic/versions/0000_luoc_do_cau_hinh.py (#254), và autogenerate được cấu hình bỏ
    qua chúng — xem alembic/env.py. Mô hình trong app/models/workflow_config.py chỉ để đọc.
    """


def get_session() -> Iterator[Session]:
    """Phụ thuộc của FastAPI: mở một phiên cho mỗi yêu cầu rồi đóng lại."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
