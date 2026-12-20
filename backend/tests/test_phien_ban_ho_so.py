# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# Kiểm thử khóa lạc quan theo phiên bản hồ sơ (#425).
#
# Cửa chuyển trạng thái đã khóa dòng hồ sơ, nên hai lần chuyển không chen nhau được. Còn hở một trường hợp:
# bước của người thứ hai VẪN hợp lệ từ trạng thái hiện tại, nhưng họ quyết định trên một trang đã cũ — hồ sơ
# vừa quay lại *Đang xử lý* sau một lần bổ sung thông tin mà họ chưa đọc. Cột `requests.version` tăng đúng 1 ở
# mỗi lần `perform_transition` thành công; lệnh đi bước gửi kèm `expected_version`, lệch thì 409.
#
# Các nhóm bài:
#
#   Cột và bản sửa 0043  — NOT NULL mặc định 1; nâng cụm cũ (bỏ cột rồi chạy `upgrade()` của chính bản sửa): hồ
#                          sơ có sẵn đều mang 1 và đọc được
#   Engine               — tăng đúng 1 ở mọi lần chuyển, kể cả cạnh tự trỏ và bước của bộ quét nền; lần bị từ
#                          chối không tăng; tình huống của issue; kiểm phiên bản đặt TRƯỚC khi tra cạnh; gợi ý
#                          của tầng I và lời nhắn không tăng; chỉ engine được tăng
#   HTTP                 — bốn cửa nhận bước (cổng người gửi, lõi, điều phối, phòng ban): 409 kèm trạng thái và
#                          phiên bản hiện tại, hồ sơ và nhật ký đứng nguyên; đúng phiên bản hay không gửi thì
#                          chạy như cũ; thao tác hàng loạt không gửi; Idempotency-Key; đặc tả OpenAPI
#
# Mã trạng thái và mã cạnh dùng ở đây là DỮ LIỆU của bài, lấy từ dữ liệu khởi tạo như các bài của engine.

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import re
import uuid
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.auth.dependencies import current_actor, current_claims
from app.auth.directory import Person
from app.db import get_session
from app.intelligence import phan_loai
from app.intelligence.nguoi_xu_ly import cap_nhat_goi_y
from app.main import app
from app.models.case import Request
from app.rules.sla import bay_gio, gioi_han_giay
from app.workflow import khoa_trung_lap as ktl
from app.workflow.assignment import vai_tro_nhan_viec
from app.workflow.context import Actor
from app.workflow.coordination import VAI_TRO_DIEU_PHOI
from app.workflow.engine import allowed_transitions, perform_transition
from app.workflow.errors import (
    CaseVersionConflict,
    NoteRequired,
    RoleNotPermitted,
    TransitionNotAllowed,
)
from app.workflow.escalation import quet_het_han_cho, quet_va_leo_thang
from app.workflow.messages import gui_loi_nhan, loai_gui_duoc
from app.workflow.routes import MA_HTTP
from app.workflow.schemas import BuocChuyenLoiVao
from tests.test_engine import (
    NGUOI_GUI,
    PHAN_LOAI,
    _den_cho_phong_nhan,
    _den_dang_xu_ly,
    _hoi_them,
    _muc_uu_tien,
    _nguoi_phong,
    _nguoi_xu_ly,
    _so_dong_nhat_ky,
    _tao_ho_so,
)

GIO = dt.timedelta(hours=1)
DIEU_PHOI = Actor(id="pb-dp-425", name="Điều phối 425", roles=frozenset({VAI_TRO_DIEU_PHOI}))

APP = Path(__file__).resolve().parent.parent / "app"
TEP_0043 = Path(__file__).resolve().parent.parent / "alembic" / "versions" / "0043_phien_ban_ho_so.py"
_spec = importlib.util.spec_from_file_location("migration_0043", TEP_0043)
mig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mig)

# Bốn cửa nhận lệnh đi bước; `{ma}` là định danh hồ sơ
CUA_NGUOI_GUI = "/requests/{ma}"
CUA_LOI = "/core/v1/workflow/requests/{ma}"
CUA_DIEU_PHOI = "/coordination/requests/{ma}"
CUA_PHONG_BAN = "/department/requests/{ma}"


def _phien_ban_trong_csdl(session, ho_so) -> int:
    return session.scalar(text("SELECT version FROM requests WHERE id = :i"), {"i": ho_so.id})


# ---------------------------------------------------------------------------
# Cột và bản sửa 0043
# ---------------------------------------------------------------------------


def _cot_phien_ban(session):
    return session.execute(
        text(
            "SELECT data_type, is_nullable, column_default FROM information_schema.columns "
            "WHERE table_schema = current_schema() AND table_name = 'requests' AND column_name = 'version'"
        )
    ).one_or_none()


def test_cot_phien_ban_la_so_nguyen_khong_rong_mac_dinh_1(session):
    cot = _cot_phien_ban(session)
    assert cot is not None
    assert (cot.data_type, cot.is_nullable, cot.column_default) == ("integer", "NO", "1")


def test_ho_so_moi_o_phien_ban_1(session, rule_set):
    ho_so = _tao_ho_so(session)
    assert ho_so.version == 1
    assert _phien_ban_trong_csdl(session, ho_so) == 1


def test_nang_cap_cum_cu_ho_so_co_san_mang_phien_ban_1(session, rule_set, phong_ban):
    """Cụm dựng trước 0043 chưa có cột: bỏ cột (`downgrade`), rồi chạy `upgrade()` của chính bản sửa. Hồ sơ có
    sẵn — kể cả hồ sơ đã đi nhiều bước trước khi cột bị bỏ — đều mang 1, và đọc bằng mô hình như thường.

    DDL của PostgreSQL nằm trong giao dịch của bài nên hoàn tác cùng bài; cột trở lại ngay cuối bài."""
    ho_so = _den_dang_xu_ly(session, phong_ban)
    ma = ho_so.id
    assert ho_so.version > 1

    ngu_canh = MigrationContext.configure(session.connection())
    with Operations.context(ngu_canh):
        mig.downgrade()
        assert _cot_phien_ban(session) is None, "downgrade phải bỏ cột"
        mig.upgrade()

    cot = _cot_phien_ban(session)
    assert (cot.data_type, cot.is_nullable, cot.column_default) == ("integer", "NO", "1")
    assert session.scalar(text("SELECT count(*) FROM requests WHERE version <> 1")) == 0
    session.expire_all()
    assert session.get(Request, ma).version == 1


# ---------------------------------------------------------------------------
# Engine: tăng đúng 1 ở mọi lần chuyển thành công
# ---------------------------------------------------------------------------


def test_moi_lan_chuyen_thanh_cong_tang_dung_mot_ke_ca_canh_tu_tro(session, rule_set, phong_ban):
    ho_so = _tao_ho_so(session)
    nguoi_xu_ly = _nguoi_xu_ly(phong_ban)
    cac_buoc = [
        ("classified", PHAN_LOAI, {"changes": {"priority_code": _muc_uu_tien(session)}}),
        ("awaiting-acceptance", PHAN_LOAI, {"changes": {"department_code": phong_ban}}),
        ("in-progress", _nguoi_phong("approver", phong_ban), {}),
        # Cạnh tự trỏ: nhận việc về mình — trạng thái giữ nguyên, nhưng hồ sơ có người xử lý nên đã đổi
        ("in-progress", nguoi_xu_ly, {}),
        ("completed", nguoi_xu_ly, {}),
        ("closed", NGUOI_GUI, {}),
    ]
    assert ho_so.version == 1
    for den, nguoi, them in cac_buoc:
        truoc = ho_so.version
        perform_transition(session, case_id=ho_so.id, to_state=den, actor=nguoi, **them)
        assert ho_so.version == truoc + 1, den
        assert _phien_ban_trong_csdl(session, ho_so) == truoc + 1, den

    # Mỗi lần tăng khớp đúng một dòng nhật ký
    assert ho_so.version == 1 + len(cac_buoc) == 1 + _so_dong_nhat_ky(session, ho_so.id)


def test_sua_noi_dung_o_da_gui_la_canh_tu_tro_cung_tang_phien_ban(session, rule_set):
    ho_so = _tao_ho_so(session)
    perform_transition(
        session, case_id=ho_so.id, to_state="submitted", actor=NGUOI_GUI,
        changes={"title": "Máy in tầng ba kẹt giấy"},
    )
    assert ho_so.current_state == "submitted"
    assert ho_so.version == 2


def test_di_buoc_khong_gui_hay_gui_dung_phien_ban_deu_thanh_cong(session, rule_set, phong_ban):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    nguoi_xu_ly = _nguoi_xu_ly(phong_ban)
    v = ho_so.version

    # Không gửi: chạy như trước khi có khóa
    perform_transition(session, case_id=ho_so.id, to_state="in-progress", actor=nguoi_xu_ly)
    assert ho_so.version == v + 1

    # Gửi đúng phiên bản đang xem
    perform_transition(
        session, case_id=ho_so.id, to_state="completed", actor=nguoi_xu_ly,
        expected_version=ho_so.version,
    )
    assert (ho_so.current_state, ho_so.version) == ("completed", v + 2)


def test_phien_ban_tang_theo_gia_tri_trong_csdl_khong_theo_ban_da_nap_trong_phien(
    session, rule_set, phong_ban
):
    """Bộ quét nạp cả danh sách hồ sơ vào phiên rồi mới xử lý từng hồ sơ; giữa hai lúc đó người khác có thể đã
    đổi hồ sơ ở một giao dịch khác. Tăng theo giá trị của dòng đã khóa chứ không theo bản sao đã nạp, nên không
    bao giờ mất một lần tăng: hai trạng thái khác nhau không được mang cùng một số."""
    ho_so = _den_dang_xu_ly(session, phong_ban)
    v = ho_so.version  # bản trong phiên; đối tượng đã nằm trong bản đồ định danh của phiên

    # Giao dịch khác vừa tăng phiên bản của hồ sơ — phiên này chưa hay biết
    session.execute(text("UPDATE requests SET version = version + 5 WHERE id = :i"), {"i": ho_so.id})
    assert ho_so.version == v

    perform_transition(session, case_id=ho_so.id, to_state="in-progress", actor=_nguoi_xu_ly(phong_ban))
    assert _phien_ban_trong_csdl(session, ho_so) == v + 5 + 1


def test_lan_bi_tu_choi_khong_tang_phien_ban(session, rule_set, phong_ban):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    nguoi_xu_ly = _nguoi_xu_ly(phong_ban)
    v, so_dong = ho_so.version, _so_dong_nhat_ky(session, ho_so.id)

    with pytest.raises(NoteRequired):  # yêu cầu bổ sung thông tin phải ghi nội dung
        perform_transition(session, case_id=ho_so.id, to_state="awaiting-info", actor=nguoi_xu_ly)
    with pytest.raises(TransitionNotAllowed):  # không có cạnh từ Đang xử lý về Đã gửi
        perform_transition(session, case_id=ho_so.id, to_state="submitted", actor=nguoi_xu_ly)
    with pytest.raises(RoleNotPermitted):  # người gửi không hoàn thành xử lý
        perform_transition(session, case_id=ho_so.id, to_state="completed", actor=NGUOI_GUI)

    assert ho_so.version == v
    assert _so_dong_nhat_ky(session, ho_so.id) == so_dong


# ---------------------------------------------------------------------------
# Engine: tình huống của issue và khóa lạc quan
# ---------------------------------------------------------------------------


def test_tinh_huong_cua_issue_bam_hoan_thanh_tren_trang_cu_nhan_409(session, rule_set, phong_ban):
    """Người xử lý mở hồ sơ; đồng nghiệp hỏi bổ sung; người gửi trả lời, hồ sơ quay lại Đang xử lý; người xử lý
    bấm Hoàn thành trên trang cũ. Bước vẫn hợp lệ — nhưng họ chưa đọc thông tin mới."""
    ho_so = _den_dang_xu_ly(session, phong_ban)
    nguoi_xu_ly = _nguoi_xu_ly(phong_ban, so=1)
    da_xem = ho_so.version

    _hoi_them(session, ho_so, _nguoi_xu_ly(phong_ban, so=2))
    perform_transition(
        session, case_id=ho_so.id, to_state="in-progress", actor=NGUOI_GUI, note="Máy in tầng ba."
    )
    hien_tai = ho_so.version
    assert (ho_so.current_state, hien_tai) == ("in-progress", da_xem + 2)
    assert "completed" in {c.to_state for c in allowed_transitions(session, ho_so, nguoi_xu_ly)}, (
        "bước vẫn hợp lệ từ trạng thái hiện tại — đúng chỗ hở mà khóa dòng không chặn được"
    )
    so_dong = _so_dong_nhat_ky(session, ho_so.id)

    with pytest.raises(CaseVersionConflict) as loi:
        perform_transition(
            session, case_id=ho_so.id, to_state="completed", actor=nguoi_xu_ly, expected_version=da_xem
        )

    assert loi.value.code == "case-version-conflict"
    assert (loi.value.current_state, loi.value.version) == ("in-progress", hien_tai)
    assert "tải lại trang" in loi.value.message
    # Hồ sơ đứng nguyên, nhật ký không thêm dòng nào — không có lần chuyển nào xảy ra
    assert (ho_so.current_state, ho_so.version) == ("in-progress", hien_tai)
    assert _so_dong_nhat_ky(session, ho_so.id) == so_dong
    session.refresh(ho_so)
    assert (ho_so.current_state, ho_so.version) == ("in-progress", hien_tai)

    # Tải lại rồi bấm lại với phiên bản mới thì đi được
    perform_transition(
        session, case_id=ho_so.id, to_state="completed", actor=nguoi_xu_ly, expected_version=hien_tai
    )
    assert (ho_so.current_state, ho_so.version) == ("completed", hien_tai + 1)


def test_sua_noi_dung_lam_cu_trang_cua_dieu_phoi_vien(session, rule_set):
    """Ví dụ thứ hai của issue, cạnh tự trỏ: người gửi sửa nội dung ở Đã gửi lúc điều phối viên đang phân loại
    theo nội dung cũ."""
    ho_so = _tao_ho_so(session)
    da_xem = ho_so.version
    perform_transition(
        session, case_id=ho_so.id, to_state="submitted", actor=NGUOI_GUI,
        changes={"title": "Máy in tầng ba kẹt giấy, in ra toàn vệt đen"},
    )
    assert ho_so.version == da_xem + 1
    so_dong = _so_dong_nhat_ky(session, ho_so.id)

    with pytest.raises(CaseVersionConflict) as loi:
        perform_transition(
            session, case_id=ho_so.id, to_state="classified", actor=PHAN_LOAI,
            changes={"priority_code": _muc_uu_tien(session)}, expected_version=da_xem,
        )
    assert (loi.value.current_state, loi.value.version) == ("submitted", da_xem + 1)
    assert (ho_so.current_state, ho_so.priority_code) == ("submitted", None)
    assert _so_dong_nhat_ky(session, ho_so.id) == so_dong


def test_kiem_phien_ban_dat_truoc_khi_tra_canh_va_kiem_quyen(session, rule_set, phong_ban):
    """Trang đã cũ thì lỗi cạnh hay lỗi quyền bên dưới đều là chuyện của trang cũ — lý do thật cho người dùng
    là "tải lại"; phiên bản đúng thì lỗi cạnh, lỗi quyền hiện như thường."""
    ho_so = _den_dang_xu_ly(session, phong_ban)
    nguoi_xu_ly = _nguoi_xu_ly(phong_ban)
    cu, dung = ho_so.version - 1, ho_so.version

    with pytest.raises(CaseVersionConflict):  # không có cạnh Đang xử lý → Đã gửi
        perform_transition(
            session, case_id=ho_so.id, to_state="submitted", actor=nguoi_xu_ly, expected_version=cu
        )
    with pytest.raises(TransitionNotAllowed):
        perform_transition(
            session, case_id=ho_so.id, to_state="submitted", actor=nguoi_xu_ly, expected_version=dung
        )
    with pytest.raises(CaseVersionConflict):  # sai vai
        perform_transition(
            session, case_id=ho_so.id, to_state="completed", actor=NGUOI_GUI, expected_version=cu
        )
    with pytest.raises(RoleNotPermitted):
        perform_transition(
            session, case_id=ho_so.id, to_state="completed", actor=NGUOI_GUI, expected_version=dung
        )
    assert ho_so.version == dung


def test_phien_ban_sai_ca_khi_hoso_chua_tung_doi_van_la_xung_dot(session, rule_set):
    """Phiên bản "tương lai" cũng lệch: khóa so bằng, không so lớn nhỏ."""
    ho_so = _tao_ho_so(session)
    with pytest.raises(CaseVersionConflict) as loi:
        perform_transition(
            session, case_id=ho_so.id, to_state="cancelled", actor=NGUOI_GUI,
            expected_version=ho_so.version + 5,
        )
    assert loi.value.version == 1


# ---------------------------------------------------------------------------
# Engine: bước của hệ thống cũng tăng; thứ không đổi hồ sơ thì không
# ---------------------------------------------------------------------------


def test_leo_thang_cua_bo_quet_tang_phien_ban(session, rule_set, phong_ban, lich_ca_ngay, loc_cua_bai):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    v = ho_so.version
    ho_so.sla_segment_since = bay_gio(session) - dt.timedelta(seconds=gioi_han_giay(session, ho_so) + 3 * 3600)
    session.flush()

    assert ho_so.id in loc_cua_bai(quet_va_leo_thang(session))
    assert ho_so.current_state == "escalated"
    assert ho_so.version == v + 1


def test_tu_tra_ve_khi_het_han_cho_cua_bo_quet_tang_phien_ban(
    session, rule_set, phong_ban, lich_ca_ngay, loc_cua_bai
):
    ho_so = _den_cho_phong_nhan(session, phong_ban)
    v = ho_so.version

    assert loc_cua_bai(quet_het_han_cho(session, bay_gio(session) + 24 * GIO)) == [ho_so.id]
    assert ho_so.current_state == "classified"
    assert ho_so.version == v + 1


def test_goi_y_cua_tang_i_khong_tang_phien_ban(session, rule_set, phong_ban):
    """Gợi ý mới không làm cũ trang mà người dùng đang quyết định: tầng I ghi `suggested_*` bằng UPDATE riêng,
    ngoài cửa chuyển trạng thái, và không đụng `version`."""
    ho_so = _den_cho_phong_nhan(session, phong_ban)
    v = ho_so.version
    ma_muc = _muc_uu_tien(session)

    # Đường phân loại bằng mô hình ngôn ngữ (#317)
    assert phan_loai._ghi_ket_thuc(
        session, ho_so.id, {"suggested_priority_code": ma_muc, "suggestion_note": {"ok": True}}
    ) == 1
    # Đường gợi ý người xử lý (#318)
    ung_vien = Person(
        id="pb-ung-vien-425", username="pb-ung-vien-425", name="Ứng Viên 425",
        roles=frozenset(vai_tro_nhan_viec(session, rule_set.id)),
    )
    assert cap_nhat_goi_y(session, ho_so, [ung_vien])["id"] == ung_vien.id

    session.refresh(ho_so)
    assert ho_so.suggested_priority_code == ma_muc
    assert ho_so.suggested_assignee_id == ung_vien.id, "gợi ý đã được ghi thật"
    assert ho_so.version == v


def test_loi_nhan_khong_dong_toi_ho_so_nen_khong_tang_phien_ban(session, rule_set, phong_ban):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    v = ho_so.version
    loai = next(g.loai for g in loai_gui_duoc(session, ho_so, NGUOI_GUI) if g.gui_lai_tu is None)

    gui_loi_nhan(session, ho_so, NGUOI_GUI, loai.code, "Máy in ở tầng ba nhé")
    session.refresh(ho_so)
    assert ho_so.version == v


def test_chi_engine_duoc_tang_phien_ban_va_chi_tang_i_ghi_thang_vao_requests():
    """Khuôn mẫu "tăng ở đúng một chỗ" (#425, ARCHITECTURE.md mục 6.1) — canh bằng mã nguồn chứ không chỉ bằng
    lời dặn. Thêm một chỗ ghi `requests` ngoài engine, hay một phép gán `.version` thứ hai, thì bài này đỏ và
    người sửa phải quyết: đổi trường người dùng nhìn thấy thì phải đi qua `perform_transition`; chỉ ghi gợi ý
    của tầng I thì thêm tệp vào danh sách dưới đây, kèm lý do."""

    def tep_khop(mau: str) -> set[str]:
        return {
            tep.relative_to(APP).as_posix()
            for tep in APP.rglob("*.py")
            if re.search(mau, tep.read_text(encoding="utf-8"), re.M)
        }

    # `self.version = …` của lỗi `CaseVersionConflict` là thuộc tính của ngoại lệ, không phải cột của hồ sơ
    assert tep_khop(r"(?<!self)\.version\s*[+\-]?=(?!=)") == {"workflow/engine.py"}
    assert tep_khop(r"\bupdate\(\s*Request\s*\)") == {
        "intelligence/nguoi_xu_ly.py",  # gợi ý người xử lý (#318): suggested_assignee_id, assignee_suggestion
        "intelligence/phan_loai.py",  # gợi ý phân loại (#317): suggested_*, suggestion_note, số lần thử
    }


# ---------------------------------------------------------------------------
# Dấu băm lệnh của Idempotency-Key (#426) không đổi vì thêm `expected_version`
# ---------------------------------------------------------------------------


def test_dau_bam_lenh_khong_gui_phien_ban_giu_nguyen_nhu_truoc_425():
    """Khóa còn sống qua lần nâng cấp phải nhận ra lệnh cũ gửi lại — không báo nhầm `idempotency-key-reused`."""
    cu = '{"body":{"changes":{},"note":null,"to_state":"completed"},"path":{"case_id":7}}'
    than = BuocChuyenLoiVao(to_state="completed")
    assert ktl.bam_lenh(than, {"case_id": 7}) == hashlib.sha256(cu.encode("utf-8")).hexdigest()


def test_dau_bam_lenh_co_phien_ban_khac_lenh_khong_co_va_khac_phien_ban_khac():
    chung = {"case_id": 7}
    khong = ktl.bam_lenh(BuocChuyenLoiVao(to_state="completed"), chung)
    ba = ktl.bam_lenh(BuocChuyenLoiVao(to_state="completed", expected_version=3), chung)
    bon = ktl.bam_lenh(BuocChuyenLoiVao(to_state="completed", expected_version=4), chung)
    assert len({khong, ba, bon}) == 3


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------


@pytest.fixture
def client(session):
    """Máy khách dùng chung phiên của bài; đổi người gọi bằng `_dat`. Phần dựng cảnh phải `commit` — lý do ở
    fixture cùng tên trong test_routes.py: điểm cuối gọi `session.rollback()` khi engine từ chối."""
    tac_nhan = {"actor": NGUOI_GUI}
    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[current_actor] = lambda: tac_nhan["actor"]
    app.dependency_overrides[current_claims] = lambda: {
        "sub": tac_nhan["actor"].id, "preferred_username": "nguoi.gui.425", "name": tac_nhan["actor"].name,
    }
    with TestClient(app) as c:
        c.tac_nhan = tac_nhan
        yield c
    app.dependency_overrides.clear()


def _dat(client, actor: Actor) -> None:
    client.tac_nhan["actor"] = actor


def _kiem_409(session, r, ho_so, *, trang_thai: str, version: int, so_dong: int) -> None:
    """409 `case-version-conflict` kèm trạng thái và phiên bản hiện tại; hồ sơ và nhật ký đứng nguyên."""
    assert r.status_code == 409, r.text
    chi_tiet = r.json()["detail"]
    assert chi_tiet["code"] == "case-version-conflict"
    assert chi_tiet["message"] == "Hồ sơ vừa được người khác cập nhật — tải lại trang để xem bản mới nhất."
    assert (chi_tiet["current_state"], chi_tiet["version"]) == (trang_thai, version)
    session.expire_all()
    assert (ho_so.current_state, ho_so.version) == (trang_thai, version)
    assert _so_dong_nhat_ky(session, ho_so.id) == so_dong


def test_chi_tiet_tra_phien_ban_o_ca_bon_cua(client, session, rule_set, phong_ban):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    session.commit()
    cac_cua = [
        (CUA_NGUOI_GUI, NGUOI_GUI),
        (CUA_LOI, NGUOI_GUI),
        (CUA_DIEU_PHOI, DIEU_PHOI),
        (CUA_PHONG_BAN, _nguoi_xu_ly(phong_ban)),
    ]
    for cua, nguoi in cac_cua:
        _dat(client, nguoi)
        r = client.get(cua.format(ma=ho_so.id))
        assert r.status_code == 200, (cua, r.text)
        assert r.json()["version"] == ho_so.version, cua


@pytest.mark.parametrize("cua", [CUA_NGUOI_GUI, CUA_LOI], ids=["cong-nguoi-gui", "loi"])
def test_nguoi_gui_di_buoc_tren_trang_cu_nhan_409_o_cong_va_loi(client, session, rule_set, cua):
    ho_so = _tao_ho_so(session)
    session.commit()
    duong = cua.format(ma=ho_so.id)
    _dat(client, NGUOI_GUI)
    da_xem = client.get(duong).json()["version"]

    # Điều phối viên phân loại sau khi người gửi mở trang
    perform_transition(
        session, case_id=ho_so.id, to_state="classified", actor=PHAN_LOAI,
        changes={"priority_code": _muc_uu_tien(session)},
    )
    session.commit()
    hien_tai, so_dong = ho_so.version, _so_dong_nhat_ky(session, ho_so.id)
    assert hien_tai == da_xem + 1

    # Sửa nội dung (Đã phân loại → Đã gửi) vẫn là cạnh hợp lệ ở trạng thái mới — nhưng trên trang cũ
    sua = {"to_state": "submitted", "changes": {"title": "Sửa trên một trang đã cũ"}}
    r = client.post(f"{duong}/transitions", json={**sua, "expected_version": da_xem})
    _kiem_409(session, r, ho_so, trang_thai="classified", version=hien_tai, so_dong=so_dong)
    assert ho_so.title != "Sửa trên một trang đã cũ"

    # Không gửi phiên bản: chạy như trước khi có khóa, phản hồi mang phiên bản mới
    r = client.post(f"{duong}/transitions", json=sua)
    assert r.status_code == 200, r.text
    assert (r.json()["state"]["code"], r.json()["version"]) == ("submitted", hien_tai + 1)


@pytest.mark.parametrize("cua", [CUA_NGUOI_GUI, CUA_LOI], ids=["cong-nguoi-gui", "loi"])
def test_nguoi_gui_di_buoc_dung_phien_ban_thanh_cong_va_tra_phien_ban_moi(client, session, rule_set, cua):
    ho_so = _tao_ho_so(session)
    session.commit()
    duong = cua.format(ma=ho_so.id)
    da_xem = client.get(duong).json()["version"]

    r = client.post(
        f"{duong}/transitions",
        json={"to_state": "submitted", "changes": {"title": "Sửa đúng phiên bản"}, "expected_version": da_xem},
    )
    assert r.status_code == 200, r.text
    assert r.json()["version"] == da_xem + 1
    assert client.get(duong).json()["version"] == da_xem + 1


def test_cua_dieu_phoi_phan_loai_tren_trang_cu_nhan_409(client, session, rule_set):
    ho_so = _tao_ho_so(session)
    session.commit()
    _dat(client, DIEU_PHOI)
    da_xem = client.get(CUA_DIEU_PHOI.format(ma=ho_so.id)).json()["version"]

    # Người gửi sửa nội dung ở Đã gửi: cạnh tự trỏ, trạng thái không đổi
    _dat(client, NGUOI_GUI)
    r = client.post(
        f"/requests/{ho_so.id}/transitions",
        json={"to_state": "submitted", "changes": {"title": "Máy in tầng ba kẹt giấy liên tục"}},
    )
    assert r.status_code == 200, r.text
    so_dong = _so_dong_nhat_ky(session, ho_so.id)

    _dat(client, DIEU_PHOI)
    phan_loai_buoc = {"to_state": "classified", "changes": {"priority_code": _muc_uu_tien(session)}}
    r = client.post(
        f"/coordination/requests/{ho_so.id}/transitions", json={**phan_loai_buoc, "expected_version": da_xem}
    )
    _kiem_409(session, r, ho_so, trang_thai="submitted", version=da_xem + 1, so_dong=so_dong)

    # Tải lại: thấy nội dung mới, bấm với phiên bản mới thì phân loại được
    moi = client.get(CUA_DIEU_PHOI.format(ma=ho_so.id)).json()
    assert moi["title"] == "Máy in tầng ba kẹt giấy liên tục"
    r = client.post(
        f"/coordination/requests/{ho_so.id}/transitions",
        json={**phan_loai_buoc, "expected_version": moi["version"]},
    )
    assert r.status_code == 200, r.text
    assert (r.json()["state"]["code"], r.json()["version"]) == ("classified", da_xem + 2)


def test_cua_phong_ban_tinh_huong_cua_issue(client, session, rule_set, phong_ban):
    """Đúng chuỗi của issue qua các cửa thật: người xử lý mở hồ sơ; đồng nghiệp hỏi bổ sung; người gửi trả lời;
    người xử lý bấm Hoàn thành trên trang cũ."""
    ho_so = _den_dang_xu_ly(session, phong_ban)
    session.commit()
    nguoi_xu_ly, dong_nghiep = _nguoi_xu_ly(phong_ban, so=1), _nguoi_xu_ly(phong_ban, so=2)
    duong = CUA_PHONG_BAN.format(ma=ho_so.id)

    _dat(client, nguoi_xu_ly)
    da_xem = client.get(duong).json()["version"]

    _dat(client, dong_nghiep)
    r = client.post(
        f"{duong}/transitions",
        json={"to_state": "awaiting-info", "note": "Máy in nào, ở tầng mấy?", "expected_version": da_xem},
    )
    assert r.status_code == 200, r.text
    assert r.json()["version"] == da_xem + 1

    _dat(client, NGUOI_GUI)
    r = client.post(
        f"/requests/{ho_so.id}/transitions", json={"to_state": "in-progress", "note": "Máy in tầng ba."}
    )
    assert r.status_code == 200, r.text
    assert (r.json()["state"]["code"], r.json()["version"]) == ("in-progress", da_xem + 2)
    so_dong = _so_dong_nhat_ky(session, ho_so.id)

    _dat(client, nguoi_xu_ly)
    r = client.post(
        f"{duong}/transitions", json={"to_state": "completed", "expected_version": da_xem}
    )
    _kiem_409(session, r, ho_so, trang_thai="in-progress", version=da_xem + 2, so_dong=so_dong)

    # Tải lại: thấy lời trả lời của người gửi, bấm với phiên bản mới thì hoàn thành được
    moi = client.get(duong).json()
    assert moi["version"] == da_xem + 2
    r = client.post(
        f"{duong}/transitions", json={"to_state": "completed", "expected_version": moi["version"]}
    )
    assert r.status_code == 200, r.text
    assert r.json()["state"]["code"] == "completed"


@pytest.mark.parametrize("cua", [CUA_NGUOI_GUI, CUA_LOI, CUA_DIEU_PHOI, CUA_PHONG_BAN])
def test_phien_ban_khong_hop_le_bi_chan_o_cua_nhan_lenh(client, session, rule_set, phong_ban, cua):
    ho_so = _den_dang_xu_ly(session, phong_ban)
    session.commit()
    _dat(client, {CUA_DIEU_PHOI: DIEU_PHOI, CUA_PHONG_BAN: _nguoi_xu_ly(phong_ban)}.get(cua, NGUOI_GUI))

    for sai in (0, -1, "abc", 1.5):
        r = client.post(
            f"{cua.format(ma=ho_so.id)}/transitions", json={"to_state": "completed", "expected_version": sai}
        )
        assert r.status_code == 422, (sai, r.text)
    assert _so_dong_nhat_ky(session, ho_so.id) == 3


def test_thao_tac_hang_loat_khong_gui_phien_ban_va_van_tang_tung_ho_so(client, session, rule_set):
    cac_ma = [_tao_ho_so(session).id for _ in range(2)]
    session.commit()
    _dat(client, DIEU_PHOI)
    buoc = next(
        b for b in client.get("/coordination/bulk-transitions").json()["actions"]
        if "priority_code" in {f["code"] for f in b["fields"]}
    )

    r = client.post(
        "/coordination/bulk-transitions",
        json={
            "activity_code": buoc["activity_code"], "case_ids": cac_ma,
            "changes": {"priority_code": _muc_uu_tien(session)},
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["succeeded"] == 2
    session.expire_all()
    assert [session.get(Request, ma).version for ma in cac_ma] == [2, 2]


# ---------------------------------------------------------------------------
# HTTP: Idempotency-Key của lõi (#426) cùng khóa lạc quan
# ---------------------------------------------------------------------------


def test_khoa_trung_lap_khong_giu_lan_bi_409_vi_lech_phien_ban(client, session, rule_set):
    """Lần đầu bị từ chối thì khóa không được giữ: tải lại, gửi lại cùng khóa với phiên bản mới thì chạy; gửi
    lại lần nữa nhận đúng kết quả đó, bước không đi lần hai."""
    ho_so = _tao_ho_so(session)
    session.commit()
    duong = f"{CUA_LOI.format(ma=ho_so.id)}/transitions"
    da_xem = client.get(CUA_LOI.format(ma=ho_so.id)).json()["version"]

    # Điều phối viên hỏi bổ sung sau khi tích hợp đọc hồ sơ; Hủy yêu cầu vẫn đi được từ Chờ bổ sung
    perform_transition(
        session, case_id=ho_so.id, to_state="awaiting-info", actor=PHAN_LOAI, note="Máy in nào?"
    )
    session.commit()
    so_dong = _so_dong_nhat_ky(session, ho_so.id)
    khoa = {ktl.TIEU_DE_KHOA: str(uuid.uuid4())}
    so_khoa = "SELECT count(*) FROM idempotency_keys WHERE actor = :a"

    r = client.post(duong, json={"to_state": "cancelled", "expected_version": da_xem}, headers=khoa)
    _kiem_409(session, r, ho_so, trang_thai="awaiting-info", version=da_xem + 1, so_dong=so_dong)
    assert session.scalar(text(so_khoa), {"a": NGUOI_GUI.id}) == 0, "lần bị từ chối không giữ khóa"

    than = {"to_state": "cancelled", "expected_version": da_xem + 1}
    dau = client.post(duong, json=than, headers=khoa)
    lap = client.post(duong, json=than, headers=khoa)
    assert dau.status_code == 200, dau.text
    assert ktl.TIEU_DE_TRA_LAI not in dau.headers
    assert (lap.status_code, lap.headers[ktl.TIEU_DE_TRA_LAI]) == (200, "true")
    assert lap.json() == dau.json()
    assert dau.json()["version"] == da_xem + 2
    assert _so_dong_nhat_ky(session, ho_so.id) == so_dong + 1


# ---------------------------------------------------------------------------
# Đặc tả OpenAPI
# ---------------------------------------------------------------------------


def test_dac_ta_co_phien_ban_o_chi_tiet_va_expected_version_tuy_chon_o_ba_than_lenh():
    cac_luoc_do = app.openapi()["components"]["schemas"]
    for ten in ("ChuyenTrangThaiVao", "BuocChuyenLoiVao", "ChuyenTrangThaiCoTruongVao"):
        luoc_do = cac_luoc_do[ten]
        assert "expected_version" in luoc_do["properties"], ten
        assert "expected_version" not in luoc_do.get("required", []), ten
        assert luoc_do["properties"]["expected_version"]["description"], ten
    # Thao tác hàng loạt không gửi phiên bản (người dùng không xem từng hồ sơ)
    assert "expected_version" not in cac_luoc_do["ChuyenHangLoatVao"]["properties"]

    for ten in ("HoSoChiTietRa", "HoSoNguoiGuiRa", "HoSoDieuPhoiRa", "HoSoPhongBanRa"):
        assert cac_luoc_do[ten]["properties"]["version"]["type"] == "integer", ten
        assert "version" in cac_luoc_do[ten]["required"], ten


def test_loi_lech_phien_ban_dich_sang_409():
    assert MA_HTTP[CaseVersionConflict] == 409
