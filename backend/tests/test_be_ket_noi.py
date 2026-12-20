# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# Kiểm thử số tiến trình và bể kết nối cơ sở dữ liệu cấu hình được (#602).
#
# Định nghĩa hoàn thành của issue: không đặt biến nào thì cụm chạy y như trước (một tiến trình, bể 5 + 10, chờ 30
# giây); đặt thì engine dựng đúng thông số và điểm vào truyền đúng số tiến trình cho `uvicorn`. Các nhóm bài:
#
#   Cấu hình    — bốn biến, mặc định, giá trị đọc từ môi trường, giá trị sai bị từ chối lúc nạp
#   Engine      — `tao_engine` dựng bể đúng thông số; mặc định trùng mặc định của SQLAlchemy (hành vi trước #602);
#                 bể cạn thì chờ đúng `pool_timeout` rồi báo lỗi `QueuePool`
#   Điểm vào    — `docker-entrypoint.sh` chạy với các lệnh thay thế (alembic, python, uvicorn ghi lại lời gọi): mặc
#                 định `--workers 1`; số đặt được truyền đúng; migration và nạp dữ liệu chạy MỘT lần, trước máy chủ;
#                 số tiến trình sai thì dừng ngay, bằng tiếng Việt, trước mọi việc khác
#
# Các bài của điểm vào chạy trong ảnh dịch vụ như mọi bài khác (`/app/docker-entrypoint.sh`), nên không bao giờ bị bỏ qua.

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.exc import TimeoutError as HetGioBe

from app import db
from app.config import Settings, get_settings

BIEN = (
    "DXLAB_BACKEND_WORKERS",
    "DXLAB_DATABASE_POOL_SIZE",
    "DXLAB_DATABASE_MAX_OVERFLOW",
    "DXLAB_DATABASE_POOL_TIMEOUT_SECONDS",
)
DIEM_VAO = Path(__file__).resolve().parent.parent / "docker-entrypoint.sh"
DIA_CHI_GIA = "postgresql+psycopg://u:p@localhost:1/khong_ton_tai"


@pytest.fixture
def khong_bien(monkeypatch):
    """Gỡ bốn biến khỏi môi trường của bài: trong container thật compose đã đặt sẵn giá trị mặc định."""
    for ten in BIEN:
        monkeypatch.delenv(ten, raising=False)


# ---------------------------------------------------------------------------
# Cấu hình
# ---------------------------------------------------------------------------


def test_mac_dinh_dung_hanh_vi_truoc_602(khong_bien):
    cau_hinh = Settings(_env_file=None)
    assert cau_hinh.backend_workers == 1
    assert cau_hinh.database_pool_size == 5
    assert cau_hinh.database_max_overflow == 10
    assert cau_hinh.database_pool_timeout_seconds == 30


def test_doc_du_bon_bien_tu_moi_truong(khong_bien, monkeypatch):
    monkeypatch.setenv("DXLAB_BACKEND_WORKERS", "4")
    monkeypatch.setenv("DXLAB_DATABASE_POOL_SIZE", "8")
    monkeypatch.setenv("DXLAB_DATABASE_MAX_OVERFLOW", "0")
    monkeypatch.setenv("DXLAB_DATABASE_POOL_TIMEOUT_SECONDS", "12.5")
    cau_hinh = Settings(_env_file=None)
    assert cau_hinh.backend_workers == 4
    assert cau_hinh.database_pool_size == 8
    assert cau_hinh.database_max_overflow == 0, "0 tràn là hợp lệ: bể không mở thêm kết nối nào"
    assert cau_hinh.database_pool_timeout_seconds == 12.5


@pytest.mark.parametrize(
    ("ten", "gia_tri"),
    [
        ("DXLAB_BACKEND_WORKERS", "0"),
        ("DXLAB_BACKEND_WORKERS", "-2"),
        ("DXLAB_BACKEND_WORKERS", "nhieu"),
        # `pool_size` 0 trong SQLAlchemy là KHÔNG GIỚI HẠN — thứ làm dịch vụ quá tải ăn hết kết nối của cụm
        ("DXLAB_DATABASE_POOL_SIZE", "0"),
        ("DXLAB_DATABASE_POOL_SIZE", "-1"),
        # `max_overflow` âm cũng là không giới hạn
        ("DXLAB_DATABASE_MAX_OVERFLOW", "-1"),
        ("DXLAB_DATABASE_POOL_TIMEOUT_SECONDS", "0"),
        ("DXLAB_DATABASE_POOL_TIMEOUT_SECONDS", "-30"),
        ("DXLAB_DATABASE_POOL_TIMEOUT_SECONDS", "lau"),
    ],
)
def test_gia_tri_sai_bi_tu_choi_luc_nap(khong_bien, monkeypatch, ten, gia_tri):
    monkeypatch.setenv(ten, gia_tri)
    with pytest.raises(ValidationError) as loi:
        Settings(_env_file=None)
    assert ten.removeprefix("DXLAB_").lower() in str(loi.value)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------


def test_engine_dung_dung_thong_so_be(khong_bien):
    may = db.tao_engine(
        Settings(
            _env_file=None,
            database_uri=DIA_CHI_GIA,
            database_pool_size=7,
            database_max_overflow=3,
            database_pool_timeout_seconds=12,
        )
    )
    try:
        assert may.pool.size() == 7
        assert may.pool._max_overflow == 3
        assert may.pool.timeout() == 12
        assert may.pool._pre_ping is True, "pool_pre_ping giữ nguyên: bắt kết nối chết sau khi PostgreSQL khởi động lại"
    finally:
        may.dispose()


def test_mac_dinh_cua_be_trung_mac_dinh_cua_sqlalchemy(khong_bien):
    """Không đặt biến nào thì bể y như trước #602, khi `create_engine` không đặt thông số bể nào."""
    cu = create_engine(DIA_CHI_GIA, pool_pre_ping=True)
    moi = db.tao_engine(Settings(_env_file=None, database_uri=DIA_CHI_GIA))
    try:
        assert (moi.pool.size(), moi.pool._max_overflow, moi.pool.timeout()) == (
            cu.pool.size(),
            cu.pool._max_overflow,
            cu.pool.timeout(),
        ) == (5, 10, 30)
    finally:
        cu.dispose()
        moi.dispose()


def test_engine_cua_dich_vu_theo_cau_hinh_dang_chay():
    cau_hinh = get_settings()
    assert db.engine.pool.size() == cau_hinh.database_pool_size
    assert db.engine.pool._max_overflow == cau_hinh.database_max_overflow
    assert db.engine.pool.timeout() == cau_hinh.database_pool_timeout_seconds


def test_be_can_thi_cho_dung_han_roi_bao_loi_queuepool(db_engine):
    """Bể một kết nối, không tràn, chờ một giây: kết nối thứ hai chờ chừng một giây rồi nhận đúng lỗi mà người
    vận hành sẽ thấy trong nhật ký khi bể cạn."""
    may = db.tao_engine(
        Settings(
            _env_file=None,
            database_uri=db_engine.url.render_as_string(hide_password=False),
            database_pool_size=1,
            database_max_overflow=0,
            database_pool_timeout_seconds=1,
        )
    )
    try:
        with may.connect():
            bat_dau = time.monotonic()
            with pytest.raises(HetGioBe) as loi:
                may.connect()
            cho = time.monotonic() - bat_dau
        assert "QueuePool limit of size 1 overflow 0 reached" in str(loi.value)
        assert "timeout 1.00" in str(loi.value)
        assert 0.9 <= cho < 3, f"chờ {cho:.2f} giây, đáng ra chừng 1 giây"
    finally:
        may.dispose()


# ---------------------------------------------------------------------------
# Điểm vào của ảnh
# ---------------------------------------------------------------------------

# Lệnh thay thế: mỗi lệnh ghi một dòng "<tên> <đối số>" vào tệp nhật ký rồi thoát 0, nên chạy điểm vào thật mà
# không cần cơ sở dữ liệu hay máy chủ
LENH_GIA = '#!/bin/bash\necho "$(basename "$0") $*" >> "$NHAT_KY_LENH"\n'

can_bash = pytest.mark.skipif(
    shutil.which("bash") is None or os.name == "nt",
    reason="Điểm vào là kịch bản bash; ảnh dịch vụ luôn có bash",
)


def _chay_diem_vao(tmp_path: Path, **bien) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    thu_muc_lenh = tmp_path / "lenh"
    thu_muc_lenh.mkdir(exist_ok=True)
    for ten in ("alembic", "python", "uvicorn"):
        tep = thu_muc_lenh / ten
        tep.write_text(LENH_GIA, encoding="utf-8")
        tep.chmod(0o755)
    nhat_ky = tmp_path / "lenh.log"
    nhat_ky.write_text("", encoding="utf-8")

    moi_truong = {k: v for k, v in os.environ.items() if k != "DXLAB_BACKEND_WORKERS"}
    moi_truong.update(
        PATH=f"{thu_muc_lenh}{os.pathsep}{os.environ['PATH']}", NHAT_KY_LENH=str(nhat_ky), **bien
    )
    ket_qua = subprocess.run(
        ["bash", str(DIEM_VAO)],
        env=moi_truong,
        capture_output=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    return ket_qua, nhat_ky.read_text(encoding="utf-8").splitlines()


@can_bash
def test_diem_vao_mac_dinh_mot_tien_trinh(tmp_path):
    ket_qua, lenh = _chay_diem_vao(tmp_path)
    assert ket_qua.returncode == 0, ket_qua.stderr
    assert "--workers 1 " in lenh[-1]
    assert "(1 tiến trình)" in ket_qua.stdout


@can_bash
def test_diem_vao_bien_rong_cung_la_mac_dinh(tmp_path):
    """Compose truyền biến rỗng khi `.env` ghi `BACKEND_WORKERS=` — phải ra mặc định, không phải lỗi."""
    ket_qua, lenh = _chay_diem_vao(tmp_path, DXLAB_BACKEND_WORKERS="")
    assert ket_qua.returncode == 0, ket_qua.stderr
    assert "--workers 1 " in lenh[-1]


@can_bash
@pytest.mark.parametrize("so", ["2", "4", "16"])
def test_diem_vao_truyen_dung_so_tien_trinh_va_giu_nguyen_co_cu(tmp_path, so):
    ket_qua, lenh = _chay_diem_vao(tmp_path, DXLAB_BACKEND_WORKERS=so)
    assert ket_qua.returncode == 0, ket_qua.stderr
    assert lenh[-1] == (
        f"uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers {so} --proxy-headers --no-access-log"
    )
    assert f"({so} tiến trình)" in ket_qua.stdout


@can_bash
def test_diem_vao_chay_migration_va_nap_du_lieu_mot_lan_truoc_may_chu(tmp_path):
    """Nhiều tiến trình không có nghĩa là migration chạy nhiều lần: cả hai bước nằm trong kịch bản, trước `uvicorn`
    — uvicorn mới là bên sinh các tiến trình làm việc."""
    ket_qua, lenh = _chay_diem_vao(tmp_path, DXLAB_BACKEND_WORKERS="4")
    assert ket_qua.returncode == 0, ket_qua.stderr
    assert [dong.split(" ", 1)[0] for dong in lenh] == ["alembic", "python", "uvicorn"]
    assert lenh[0] == "alembic upgrade head"
    assert lenh[1] == "python -m app.cau_hinh.khoi_tao"


@can_bash
@pytest.mark.parametrize("sai", ["0", "-1", "abc", "1.5", "2x", " 2", "2 ", "007", "0x10"])
def test_diem_vao_tu_choi_so_tien_trinh_sai_bang_tieng_viet_truoc_moi_viec(tmp_path, sai):
    ket_qua, lenh = _chay_diem_vao(tmp_path, DXLAB_BACKEND_WORKERS=sai)
    assert ket_qua.returncode == 1
    assert "DXLAB_BACKEND_WORKERS" in ket_qua.stderr
    assert "số nguyên từ 1 trở lên" in ket_qua.stderr
    assert f"'{sai}'" in ket_qua.stderr, "câu lỗi nói rõ giá trị nhận được"
    assert lenh == [], "không migration, không nạp dữ liệu, không máy chủ: dừng ngay đầu điểm vào"
    assert "Áp dụng migration" not in ket_qua.stdout
