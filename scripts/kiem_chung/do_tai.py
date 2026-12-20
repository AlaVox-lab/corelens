# SPDX-License-Identifier: MIT
# Copyright (c) 2026 AlaVox-lab
#
# ĐO TẢI cụm thử cách ly (#595): giả lập nhiều người thao tác qua CỔNG API như cổng người dùng thật, đo thời
# gian phản hồi, thông lượng, tỷ lệ lỗi, và bộ nhớ, CPU của từng container theo bậc số người đồng thời.
#
#     python -m scripts.kiem_chung.do_tai                          # bậc 10, 25, 50, 100 người, mỗi bậc 120 giây
#     python -m scripts.kiem_chung.do_tai --bac 5,10 --thoi-gian 60 --ra ket-qua.json
#
# Chỉ thư viện chuẩn của Python 3.10 trở lên và lệnh `docker`. Chỉ chạy trên cụm thử (`cum_thu.py`): nếu địa
# chỉ trỏ vào cổng của cụm khác — kể cả cụm đang dùng thật — kịch bản thoát trước khi gửi bất cứ yêu cầu nào.
#
# MỖI "NGƯỜI ẢO" là một luồng, đăng nhập MỘT lần bằng tài khoản mẫu (luồng mật khẩu của client cổng người
# dùng — bỏ qua màn hình đăng nhập của trình duyệt) rồi giữ token, lặp: một thao tác → nghỉ ngẫu nhiên. Mọi
# lời gọi đi qua cổng API tới đúng các đường dẫn mà cổng người dùng gọi (`frontend/app/**`), không đi qua
# máy chủ Next.js. Có hai vai, chia theo `--ty-le-dieu-phoi`:
#
#   người gửi (an.nguyen)       đọc: danh sách hồ sơ của tôi, hộp việc (hồ sơ chờ tôi), chi tiết một hồ sơ
#                               ghi:  gửi yêu cầu mới (loại ngẫu nhiên trong danh mục, trường riêng bắt buộc
#                                     điền theo khai báo của loại)
#   điều phối viên (binh.tran)  đọc: hàng đợi, hộp việc (hàng đợi chờ tôi), chi tiết một hồ sơ
#                               ghi:  đi bước chính của hồ sơ chờ mình (phân loại) qua cửa chuyển trạng thái
#
# Công cụ không biết tên trạng thái, phòng ban hay mức ưu tiên nào: bước đi lấy từ `allowed_transitions` của
# chính hồ sơ (cờ `is_primary`), ô nhập điền từ gợi ý của hồ sơ hay từ danh mục mà dịch vụ trả về.
#
# Tỷ lệ đọc/ghi tính theo THAO TÁC của người ảo (mặc định 80/20). Số liệu tách đọc/ghi tính theo yêu cầu HTTP:
# GET là đọc, POST là ghi — một thao tác "đi bước" gồm một lần đọc chi tiết rồi một lần ghi, như người thật.
#
# THỜI GIAN PHẢN HỒI tính trên mọi yêu cầu đã kết thúc trong cửa sổ đo, kể cả lỗi (hết giờ tính bằng thời gian
# chờ). Phân vị theo cách xếp hạng gần nhất: phần tử thứ ceil(p/100 · n) của dãy đã sắp. Chỉ yêu cầu BẮT ĐẦU sau
# `--khoi-dong` giây mới được tính. Lỗi = không có phản hồi, hoặc mã HTTP từ 400 trở lên.
#
# GIỚI HẠN TỐC ĐỘ. Mọi người ảo cùng một địa chỉ nên sẽ đụng giới hạn theo địa chỉ của cổng API (mặc định 3000
# yêu cầu mỗi 60 giây) chứ không phải sức chứa; tạo hồ sơ còn bị giới hạn theo từng người dùng (mặc định 30 mỗi
# 60 giây) mà ở đây mọi người gửi dùng chung một tài khoản. Muốn đo sức chứa thì dựng cụm thử với hai giới hạn
# đó được nâng (biến của shell thắng tệp env của Compose; không sửa `infra/.env.example`):
#
#     export GATEWAY_RATE_LIMIT_COUNT=1000000 RATE_LIMIT_CREATE_CASE_MAX=1000000
#     python -m scripts.kiem_chung.cum_thu dung
#
# Kịch bản đọc giá trị đang chạy trong container và ghi vào kết quả; còn ở mức mặc định thì cảnh báo.
#
# Hồ sơ do kịch bản tạo mang tiêu đề `[Đo tải]` và KHÔNG gỡ ra được (nhật ký sự kiện chỉ ghi thêm): chỉ chạy
# trên cụm thử, muốn sạch lại thì `cum_thu go`.
from __future__ import annotations

import argparse
import datetime as dt
import http.client
import json
import math
import os
import platform
import random
import re
import statistics
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

try:
    from .chung import (
        DICH_VU,
        GOC_KHO,
        MAT_KHAU_MAU,
        TEP_ENV_MAU,
        CumThu,
        chay,
        docker,
        doc_env,
        dung_utf8,
        thoat,
        them_tham_so_cum,
        trang_thai_suc_khoe,
    )
except ImportError:  # chạy thẳng tệp: python scripts/kiem_chung/do_tai.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from scripts.kiem_chung.chung import (
        DICH_VU,
        GOC_KHO,
        MAT_KHAU_MAU,
        TEP_ENV_MAU,
        CumThu,
        chay,
        docker,
        doc_env,
        dung_utf8,
        thoat,
        them_tham_so_cum,
        trang_thai_suc_khoe,
    )

TIEN_TO_TIEU_DE = "[Đo tải]"
# Trọng số ba thao tác đọc. Hằng số của kịch bản, ghi vào kết quả (`kich_ban`)
TRONG_SO_DOC = (("danh-sach", 0.35), ("hop-viec", 0.25), ("chi-tiet", 0.40))
NGUONG_TI_LE_LOI = 0.05
NGUONG_P95_GIAY = 2.0
CHU_KY_DOCKER_GIAY = 5.0
# Số lần đăng nhập đồng thời tối đa lúc dựng một bậc: Keycloak băm mật khẩu tốn CPU, đăng nhập dồn một lúc sẽ
# làm sai lệch chính phép đo
SO_DANG_NHAP_DONG_THOI = 8
HAN_YEU_CAU_GIAY = 30.0
HOST_NOI_BO = ("localhost", "127.0.0.1")
DON_VI_BYTE = {"b": 1, "kib": 1024, "mib": 1024**2, "gib": 1024**3, "kb": 1000, "mb": 1000**2, "gb": 1000**3}


# ---------------------------------------------------------------------------
# Mẫu đo và thống kê
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class Mau:
    bat_dau: float  # đồng hồ perf_counter của máy chạy kịch bản
    thao_tac: str
    nhom: str  # "doc" | "ghi"
    ma: int  # mã HTTP; 0 là không có phản hồi (kết nối đứt, hết giờ)
    giay: float


def la_loi(m: Mau) -> bool:
    return m.ma == 0 or m.ma >= 400


def phan_vi(da_sap: list[float], p: float) -> float:
    """Xếp hạng gần nhất: phần tử thứ ceil(p/100 · n) của dãy đã sắp tăng dần."""
    return da_sap[max(1, math.ceil(p / 100 * len(da_sap))) - 1]


def thong_ke(mau: list[Mau], cua_so_giay: float) -> dict:
    if not mau:
        return {"so_yeu_cau": 0, "thong_luong": 0.0, "trung_vi_ms": None, "p95_ms": None, "p99_ms": None,
                "lon_nhat_ms": None, "so_loi": 0, "ti_le_loi": 0.0}
    giay = sorted(m.giay for m in mau)
    so_loi = sum(1 for m in mau if la_loi(m))
    return {
        "so_yeu_cau": len(mau),
        "thong_luong": round(len(mau) / cua_so_giay, 2),
        "trung_vi_ms": round(statistics.median(giay) * 1000, 1),
        "p95_ms": round(phan_vi(giay, 95) * 1000, 1),
        "p99_ms": round(phan_vi(giay, 99) * 1000, 1),
        "lon_nhat_ms": round(giay[-1] * 1000, 1),
        "so_loi": so_loi,
        "ti_le_loi": round(so_loi / len(mau), 4),
    }


def doi_mib(chu: str) -> float:
    """`"181.9MiB / 5.78GiB"` → 181.9. Lấy phần trước dấu `/`."""
    m = re.match(r"\s*([\d.]+)\s*([A-Za-z]+)", chu.split("/")[0])
    if not m or m.group(2).lower() not in DON_VI_BYTE:
        raise ValueError(chu)
    return float(m.group(1)) * DON_VI_BYTE[m.group(2).lower()] / 1024**2


# ---------------------------------------------------------------------------
# Token và HTTP
# ---------------------------------------------------------------------------


@dataclass
class DangNhapCfg:
    keycloak: str
    realm: str
    client_id: str
    bi_mat: str
    mat_khau: str


def goi_token(cfg: DangNhapCfg, form: dict[str, str]) -> dict:
    yc = urllib.request.Request(
        f"{cfg.keycloak}/realms/{cfg.realm}/protocol/openid-connect/token",
        data=urllib.parse.urlencode({"client_id": cfg.client_id, "client_secret": cfg.bi_mat, **form}).encode(),
        method="POST",
    )
    with urllib.request.urlopen(yc, timeout=HAN_YEU_CAU_GIAY) as r:
        return json.loads(r.read())


class PhienToken:
    """Token của một người ảo: đăng nhập một lần, làm mới khi sắp hết hạn."""

    def __init__(self, cfg: DangNhapCfg, tai_khoan: str) -> None:
        self.cfg, self.tai_khoan = cfg, tai_khoan
        self.access = ""
        self.refresh = ""
        self.het_han = 0.0

    def _nhan(self, kq: dict) -> None:
        self.access = kq["access_token"]
        self.refresh = kq.get("refresh_token", "")
        self.het_han = time.monotonic() + float(kq.get("expires_in", 60))

    def dang_nhap(self) -> None:
        self._nhan(goi_token(self.cfg, {"grant_type": "password", "username": self.tai_khoan,
                                        "password": self.cfg.mat_khau}))

    def lay(self) -> str:
        if time.monotonic() >= self.het_han - 30:
            try:
                self._nhan(goi_token(self.cfg, {"grant_type": "refresh_token", "refresh_token": self.refresh}))
            except Exception:  # noqa: BLE001 — phiên làm mới hỏng thì đăng nhập lại
                self.dang_nhap()
        return self.access


class Khach:
    """Một kết nối HTTP giữ sống tới cổng API, như máy chủ cổng người dùng giữ kết nối tới nó.

    Kết nối cũ bị phía kia đóng giữa hai yêu cầu (nghỉ lâu hơn thời gian giữ) thì mở lại và gửi lại MỘT lần,
    như một máy khách HTTP thông thường; số lần đó được đếm (`ket_noi_cu_dong`) và nằm trong kết quả."""

    def __init__(self, host: str, port: int) -> None:
        self.host, self.port = host, port
        self.kn: http.client.HTTPConnection | None = None
        self.ket_noi_cu_dong = 0

    def dong(self) -> None:
        if self.kn is not None:
            self.kn.close()
            self.kn = None

    def goi(self, phuong_thuc: str, duong: str, token: str, than_json: object = None) -> tuple[int, bytes, float]:
        than = None if than_json is None else json.dumps(than_json, ensure_ascii=False).encode("utf-8")
        tieu_de = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        if than is not None:
            tieu_de["Content-Type"] = "application/json"
        bat_dau = time.perf_counter()
        ma, tho = 0, b""
        for lan in (1, 2):
            dung_lai = self.kn is not None
            if self.kn is None:
                self.kn = http.client.HTTPConnection(self.host, self.port, timeout=HAN_YEU_CAU_GIAY)
            try:
                self.kn.request(phuong_thuc, duong, body=than, headers=tieu_de)
                r = self.kn.getresponse()
                tho, ma = r.read(), r.status
                break
            except (http.client.RemoteDisconnected, ConnectionError):  # gồm cả ConnectionAbortedError của Windows
                self.dong()
                if dung_lai and lan == 1:
                    self.ket_noi_cu_dong += 1
                    continue
                break
            except (OSError, http.client.HTTPException):
                self.dong()
                break
        return ma, tho, time.perf_counter() - bat_dau


# ---------------------------------------------------------------------------
# Người ảo
# ---------------------------------------------------------------------------


@dataclass
class NguCanh:
    """Những gì mọi người ảo dùng chung."""

    host: str
    port: int
    dang_nhap: DangNhapCfg
    ty_le_ghi: float
    nghi_tu: float
    nghi_den: float
    ma_chay: str
    loai_yeu_cau: list[dict]
    phong_ban: list[str]
    uu_tien_mac_dinh: str | None
    bat_dau: threading.Event = field(default_factory=threading.Event)
    het_gio: threading.Event = field(default_factory=threading.Event)
    hang_dang_nhap: threading.Semaphore = field(default_factory=lambda: threading.Semaphore(SO_DANG_NHAP_DONG_THOI))
    khoa: threading.Lock = field(default_factory=threading.Lock)
    # Mỗi tài khoản một khóa đăng nhập: Keycloak trả `invalid_grant` khi nhiều lần đăng nhập bằng mật khẩu của CÙNG
    # một tài khoản chạy song song (đo trên cụm thử), và các lần hỏng đó cộng vào bộ đếm chống dò mật khẩu của
    # realm — đủ nhiều thì khóa tạm chính tài khoản mẫu. Đăng nhập tuần tự theo tài khoản thì không sao
    khoa_tai_khoan: dict[str, threading.Lock] = field(default_factory=dict)
    da_nhan: set[int] = field(default_factory=set)
    dem: Counter = field(default_factory=Counter)

    def nhan_ho_so(self, ung_vien: list[int], rng: random.Random) -> int | None:
        """Mỗi điều phối viên ảo nhận một hồ sơ chưa ai nhận — như các điều phối viên thật chia nhau việc."""
        with self.khoa:
            con = [i for i in ung_vien if i not in self.da_nhan]
            if not con:
                return None
            ma = rng.choice(con)
            self.da_nhan.add(ma)
            return ma

    def cong(self, khoa: str, so: int = 1) -> None:
        with self.khoa:
            self.dem[khoa] += so


def gia_tri_truong(truong: dict) -> object:
    """Một giá trị hợp lệ cho trường riêng theo kiểu khai báo (`app/rules/truong_rieng.py`)."""
    kieu = truong.get("kind")
    if kieu == "number":
        return 1
    if kieu == "date":
        return dt.date.today().isoformat()
    if kieu == "choice":
        return (truong.get("options") or [""])[0]
    return "Hồ sơ do kịch bản đo tải tạo"


class NguoiAo(threading.Thread):
    def __init__(self, stt: int, vai: str, tai_khoan: str, ctx: NguCanh, bac: int, hat_giong: int) -> None:
        super().__init__(daemon=True, name=f"nguoi-ao-{stt}")
        self.stt, self.vai, self.ctx, self.bac = stt, vai, ctx, bac
        # Tên thao tác mang tên vai (`gui/…`, `dieu-phoi/…`): hai vai đọc cùng tên đường nhưng khác đường dẫn và khác
        # độ nặng, gộp chung thì không biết đường nào làm chậm
        self.vai_ngan = "gui" if vai == "nguoi_gui" else "dieu-phoi"
        self.rng = random.Random(hat_giong)
        self.phien = PhienToken(ctx.dang_nhap, tai_khoan)
        self.khach = Khach(ctx.host, ctx.port)
        self.mau: list[Mau] = []
        self.ho_so: list[int] = []  # hồ sơ đã thấy ở lần đọc danh sách gần nhất
        self.cho_toi: list[int] = []  # hồ sơ đang chờ chính mình (điều phối viên)
        self.so_tao = 0
        self.da_dang_nhap = threading.Event()
        self.hoat_dong = False

    # --- vòng đời ---------------------------------------------------------------------------------

    def run(self) -> None:
        try:
            with self.ctx.hang_dang_nhap, self.ctx.khoa_tai_khoan[self.phien.tai_khoan]:
                self.phien.dang_nhap()
            self.hoat_dong = True
        except Exception as loi:  # noqa: BLE001
            self.ctx.cong("dang_nhap_loi")
            print(f"  người ảo {self.stt} ({self.phien.tai_khoan}) không đăng nhập được: {loi}", file=sys.stderr)
        finally:
            self.da_dang_nhap.set()
        self.ctx.bat_dau.wait()
        if not self.hoat_dong:
            return
        # Lệch pha ban đầu để mọi người không bấm cùng một giây
        if self.ctx.het_gio.wait(self.rng.uniform(0, self.ctx.nghi_den)):
            return
        while not self.ctx.het_gio.is_set():
            try:
                self.mot_thao_tac()
            except Exception as loi:  # noqa: BLE001 — một thao tác hỏng không được làm chết người ảo
                self.ctx.cong("thao_tac_hong")
                print(f"  người ảo {self.stt}: thao tác hỏng: {loi!r}", file=sys.stderr)
            if self.ctx.het_gio.wait(self.rng.uniform(self.ctx.nghi_tu, self.ctx.nghi_den)):
                break
        self.khach.dong()

    def goi(self, phuong_thuc: str, duong: str, thao_tac: str, than_json: object = None) -> tuple[int, bytes]:
        bat_dau = time.perf_counter()
        ma, tho, giay = self.khach.goi(phuong_thuc, duong, self.phien.lay(), than_json)
        self.mau.append(Mau(bat_dau, f"{self.vai_ngan}/{thao_tac}", "doc" if phuong_thuc == "GET" else "ghi", ma, giay))
        return ma, tho

    @staticmethod
    def doc_json(ma: int, tho: bytes) -> dict | None:
        if ma != 200 or not tho:
            return None
        try:
            return json.loads(tho)
        except ValueError:
            return None

    # --- thao tác ---------------------------------------------------------------------------------

    def mot_thao_tac(self) -> None:
        ghi = self.rng.random() < self.ctx.ty_le_ghi
        if self.vai == "nguoi_gui":
            self.tao_ho_so() if ghi else self.nguoi_gui_doc()
        else:
            self.di_buoc() if ghi else self.dieu_phoi_doc()

    def chon_doc(self) -> str:
        ten, trong_so = zip(*TRONG_SO_DOC, strict=True)
        return self.rng.choices(ten, weights=trong_so)[0]

    def nguoi_gui_doc(self) -> None:
        thao_tac = self.chon_doc()
        if thao_tac == "chi-tiet" and not self.ho_so:
            thao_tac = "danh-sach"
        if thao_tac == "chi-tiet":
            self.goi("GET", f"/requests/{self.rng.choice(self.ho_so)}", thao_tac)
            return
        duong = "/requests?needs_action=true&limit=200" if thao_tac == "hop-viec" else "/requests?limit=50"
        kq = self.doc_json(*self.goi("GET", duong, thao_tac))
        if kq and kq.get("items"):
            self.ho_so = [h["id"] for h in kq["items"]][:100]

    def tao_ho_so(self) -> None:
        loai = self.rng.choice(self.ctx.loai_yeu_cau)
        self.so_tao += 1
        than = {
            "title": f"{TIEN_TO_TIEU_DE} {self.ctx.ma_chay} b{self.bac} #{self.stt}-{self.so_tao}",
            "description": "Hồ sơ do kịch bản đo tải tạo (scripts/kiem_chung/do_tai.py).",
            "request_type_code": loai["code"],
            "details": {t["code"]: gia_tri_truong(t) for t in loai.get("fields", []) if t.get("required")},
        }
        ma, tho = self.goi("POST", "/requests", "tao-ho-so", than)
        kq = json.loads(tho) if ma == 201 and tho else None
        if kq:
            self.ho_so = [kq["id"], *self.ho_so][:100]

    def dieu_phoi_doc(self) -> None:
        thao_tac = self.chon_doc()
        biet = [*self.cho_toi, *self.ho_so]
        if thao_tac == "chi-tiet" and not biet:
            thao_tac = "danh-sach"
        if thao_tac == "chi-tiet":
            self.goi("GET", f"/coordination/requests/{self.rng.choice(biet)}", thao_tac)
            return
        if thao_tac == "hop-viec":
            self.doc_hop_viec()
            return
        kq = self.doc_json(*self.goi("GET", "/coordination/queue?limit=50", thao_tac))
        if kq and kq.get("items"):
            self.ho_so = [h["id"] for h in kq["items"]][:100]

    def doc_hop_viec(self) -> None:
        kq = self.doc_json(*self.goi("GET", "/coordination/queue?needs_action=true&limit=200", "hop-viec"))
        if kq is not None:
            self.cho_toi = [h["id"] for h in kq.get("items", [])]

    def di_buoc(self) -> None:
        if not self.cho_toi:
            self.doc_hop_viec()
        ma_ho_so = self.ctx.nhan_ho_so(self.cho_toi, self.rng)
        if ma_ho_so is None:
            self.ctx.cong("khong_co_viec")
            return
        self.cho_toi = [i for i in self.cho_toi if i != ma_ho_so]
        ct = self.doc_json(*self.goi("GET", f"/coordination/requests/{ma_ho_so}", "chi-tiet"))
        if ct is None:
            return
        canh = self.chon_canh(ct)
        if canh is None:
            self.ctx.cong("khong_co_buoc_chinh")
            return
        than = {
            "to_state": canh["to_state"],
            "note": "Đo tải" if canh.get("requires_note") else None,
            "changes": self.thay_doi(canh, ct),
        }
        self.goi("POST", f"/coordination/requests/{ma_ho_so}/transitions", "di-buoc", than)

    @staticmethod
    def chon_canh(ct: dict) -> dict | None:
        """Bước chính đang chờ chính người xem — cùng cờ mà màn hình dùng để đặt nút chính."""
        chinh = [c for c in ct.get("allowed_transitions", []) if c.get("is_primary")]
        doi_trang_thai = [c for c in chinh if not c.get("keeps_state")]
        return (doi_trang_thai or chinh or [None])[0]

    def thay_doi(self, canh: dict, ct: dict) -> dict[str, str]:
        """Điền các ô nhập của bước từ gợi ý của hồ sơ, rồi từ danh mục dịch vụ trả về. Ô lạ thì bỏ trống."""
        ra: dict[str, str] = {}
        for ma in canh.get("fields", []):
            if ma == "department_code":
                goi_y = ct.get("suggested_department") or ct.get("department")
                ra[ma] = goi_y["code"] if goi_y else self.rng.choice(self.ctx.phong_ban)
            elif ma == "priority_code":
                goi_y = ct.get("suggested_priority") or ct.get("priority")
                ma_uu_tien = goi_y["code"] if goi_y else self.ctx.uu_tien_mac_dinh
                if ma_uu_tien:
                    ra[ma] = ma_uu_tien
            elif ma == "request_type_code":
                goi_y = ct.get("suggested_request_type") or ct.get("request_type")
                if goi_y:
                    ra[ma] = goi_y["code"]
        return ra


# ---------------------------------------------------------------------------
# Đo docker
# ---------------------------------------------------------------------------


class DoDocker(threading.Thread):
    """Chạy `docker stats --no-stream` mỗi vài giây cho các container của cụm thử."""

    def __init__(self, cac_container: list[str], chu_ky: float) -> None:
        super().__init__(daemon=True, name="do-docker")
        self.cac_container, self.chu_ky = cac_container, chu_ky
        self.dung = threading.Event()
        self.mau: list[tuple[float, str, float, float]] = []  # (perf_counter, container, CPU %, MiB)
        self.loi = 0

    def run(self) -> None:
        while not self.dung.is_set():
            bat_dau = time.perf_counter()
            kq = chay([docker(), "stats", "--no-stream", "--format", "{{json .}}", *self.cac_container],
                      cho_toi_da=60)
            luc = time.perf_counter()
            if kq.ma != 0:
                self.loi += 1
            for dong in kq.dau_ra.splitlines():
                try:
                    d = json.loads(dong)
                    self.mau.append((luc, d["Name"], float(d["CPUPerc"].rstrip("%")), doi_mib(d["MemUsage"])))
                except (ValueError, KeyError):
                    self.loi += 1
            self.dung.wait(max(0.0, self.chu_ky - (time.perf_counter() - bat_dau)))


def tong_hop_docker(mau: list[tuple[float, str, float, float]], tu: float, den: float) -> dict[str, dict]:
    theo: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for luc, ten, cpu, mib in mau:
        if tu <= luc <= den:
            theo[ten].append((cpu, mib))
    return {
        ten: {
            "cpu_tb_phan_tram": round(statistics.fmean(c for c, _ in v), 2),
            "cpu_dinh_phan_tram": round(max(c for c, _ in v), 2),
            "bo_nho_tb_mib": round(statistics.fmean(m for _, m in v), 1),
            "bo_nho_dinh_mib": round(max(m for _, m in v), 1),
            "so_mau": len(v),
        }
        for ten, v in sorted(theo.items())
    }


# ---------------------------------------------------------------------------
# Chuẩn bị và kiểm an toàn
# ---------------------------------------------------------------------------


def kiem_dich(cum: CumThu, cong_api: str, keycloak: str) -> tuple[str, int]:
    """Thoát nếu địa chỉ không phải của cụm thử. Trả (host, cổng) của cổng API."""
    mau = doc_env(TEP_ENV_MAU)
    env = cum.env()
    dich = {}
    for ten, url, bien in (("--cong-api", cong_api, "GATEWAY_PORT"), ("--keycloak", keycloak, "KEYCLOAK_PORT")):
        p = urllib.parse.urlparse(url)
        cong = p.port or 80
        if p.hostname not in HOST_NOI_BO:
            thoat(f"{ten} {url!r}: chỉ đo cụm thử trên máy này (localhost). Dừng, chưa gửi yêu cầu nào.", 2)
        if cong != int(env[bien]) or cong == int(mau[bien]) or cong < cum.dich_cong:
            thoat(f"{ten} {url!r}: cổng {cong} không phải cổng {bien} của cụm thử ({env[bien]}), hoặc trùng cổng "
                  f"của cụm đang dùng thật ({mau[bien]}). Dừng, chưa gửi yêu cầu nào.", 2)
        dich[ten] = (p.hostname, cong)
    backend = cum.container("backend")
    if trang_thai_suc_khoe(backend) != "healthy":
        thoat(f"Container {backend} chưa khỏe. Dựng cụm thử bằng: python -m scripts.kiem_chung.cum_thu dung", 2)
    return dich["--cong-api"]


def docker_exec(container: str, *lenh: str, moi_truong: dict[str, str] | None = None) -> str:
    cho_env: list[str] = []
    for k, v in (moi_truong or {}).items():
        cho_env += ["-e", f"{k}={v}"]
    kq = chay([docker(), "exec", *cho_env, container, *lenh], cho_toi_da=60)
    return kq.dau_ra.strip() if kq.ma == 0 else ""


def doc_bien_container(container: str, *ten: str) -> dict[str, str | None]:
    env = dict(d.split("=", 1) for d in docker_exec(container, "env").splitlines() if "=" in d)
    return {t: env.get(t) for t in ten}


def dem_ho_so(cum: CumThu) -> dict:
    """Số hồ sơ có sẵn trong cụm: tổng, đang mở, và số do kịch bản này tạo ở các lần chạy trước."""
    sql = ("select count(*), count(*) filter (where not s.is_terminal), "
           "count(*) filter (where left(r.title, 8) = :tien_to) "
           "from requests r join states s on s.rule_set_id = r.rule_set_id and s.code = r.current_state")
    kq = docker_exec(cum.container("postgres"), "sh", "-c",
                     'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tA -F, -c "$SQL"',
                     moi_truong={"SQL": sql.replace(":tien_to", f"'{TIEN_TO_TIEU_DE}'")})
    try:
        tong, mo, do_tai = (int(x) for x in kq.split(","))
    except ValueError:
        return {"loi": f"không đọc được số hồ sơ: {kq!r}"}
    return {"tong": tong, "dang_mo": mo, "do_tai_truoc_do": do_tai}


def thong_tin_may() -> dict:
    """Điều kiện máy đo. Tên bộ xử lý thương mại và RAM của máy chủ không đọc được bằng thư viện chuẩn trên mọi
    hệ điều hành, nên người chạy ghi thêm vào tài liệu; ở đây chỉ ghi những gì đọc được chắc chắn."""
    kq = chay([docker(), "info", "--format", "{{.NCPU}}|{{.MemTotal}}|{{.ServerVersion}}|{{.OperatingSystem}}|"
               "{{.KernelVersion}}"], cho_toi_da=30)
    ncpu, bo_nho, ban, hdh, nhan = (kq.dau_ra.strip().split("|") + [""] * 5)[:5]
    return {
        "may": {"he_dieu_hanh": platform.platform(), "bo_xu_ly": platform.processor(),
                "so_luong_logic": os.cpu_count(), "python": platform.python_version()},
        "docker": {"so_cpu": int(ncpu) if ncpu.isdigit() else None,
                   "bo_nho_byte": int(bo_nho) if bo_nho.isdigit() else None,
                   "phien_ban": ban, "he_dieu_hanh": hdh, "nhan": nhan},
    }


# ---------------------------------------------------------------------------
# Đo từng bậc
# ---------------------------------------------------------------------------


def do_hang_doi(khach: Khach, phien: PhienToken) -> int | None:
    ma, tho, _ = khach.goi("GET", "/coordination/queue?limit=1", phien.lay())
    return json.loads(tho)["total"] if ma == 200 and tho else None


def chay_bac(bac: int, ts: argparse.Namespace, ctx: NguCanh, giam_sat: tuple[Khach, PhienToken],
             do_dk: DoDocker, ng_gui: list[str], dieu_phoi: list[str]) -> tuple[dict, list[str]]:
    """Đo một bậc. Trả (kết quả của bậc, các dòng CSV của MỌI yêu cầu bậc này, kể cả lúc khởi động)."""
    so_dp = max(1, round(bac * ts.ty_le_dieu_phoi)) if bac > 1 else 0
    vai = ["dieu_phoi"] * so_dp + ["nguoi_gui"] * (bac - so_dp)
    ctx.bat_dau.clear()
    ctx.het_gio.clear()
    ctx.da_nhan.clear()
    ctx.dem.clear()
    ctx.khoa_tai_khoan = {tk: threading.Lock() for tk in (*ng_gui, *dieu_phoi)}
    nguoi = []
    for stt, v in enumerate(vai, start=1):
        tk = (dieu_phoi if v == "dieu_phoi" else ng_gui)[stt % len(dieu_phoi if v == "dieu_phoi" else ng_gui)]
        nguoi.append(NguoiAo(stt, v, tk, ctx, bac, ts.hat_giong * 1000 + bac * 100 + stt))
    for n in nguoi:
        n.start()
    for n in nguoi:
        n.da_dang_nhap.wait(timeout=180)
    hoat_dong = [n for n in nguoi if n.hoat_dong]
    hang_doi_dau = do_hang_doi(*giam_sat)
    # Giờ máy của cửa sổ đo (#602): để đặt cạnh số đo của máy chủ (RAM khả dụng, hoán đổi) và số kết nối PostgreSQL
    # lấy mẫu ở ngoài kịch bản, theo đúng từng bậc
    bat_dau_may = dt.datetime.now().astimezone()
    t0 = time.perf_counter()
    ctx.bat_dau.set()
    ctx.het_gio.wait(timeout=ts.thoi_gian)
    t_het = time.perf_counter()
    ket_thuc_may = dt.datetime.now().astimezone()
    ctx.het_gio.set()
    for n in nguoi:
        n.join(timeout=HAN_YEU_CAU_GIAY + 15)
    hang_doi_cuoi = do_hang_doi(*giam_sat)

    tu, den = t0 + ts.khoi_dong, t0 + ts.thoi_gian
    cua_so = ts.thoi_gian - ts.khoi_dong
    mau = [m for n in nguoi for m in n.mau if tu <= m.bat_dau < den]
    dong_tho = [f"{bac},{m.thao_tac},{m.nhom},{m.ma},{m.bat_dau - t0:.3f},{m.giay:.4f}"
                for n in nguoi for m in n.mau]
    tong = thong_ke(mau, cua_so)
    ket_qua = {
        "bac": bac,
        "nguoi_ao": {"dat": bac, "dang_nhap_duoc": len(hoat_dong),
                     "nguoi_gui": sum(1 for n in hoat_dong if n.vai == "nguoi_gui"),
                     "dieu_phoi": sum(1 for n in hoat_dong if n.vai == "dieu_phoi")},
        "thoi_gian_giay": ts.thoi_gian,
        "khoi_dong_giay": ts.khoi_dong,
        "do_thuc_te_giay": round(t_het - t0, 2),
        "bat_dau_may": bat_dau_may.isoformat(timespec="seconds"),
        "ket_thuc_may": ket_thuc_may.isoformat(timespec="seconds"),
        "tong": tong,
        "doc": thong_ke([m for m in mau if m.nhom == "doc"], cua_so),
        "ghi": thong_ke([m for m in mau if m.nhom == "ghi"], cua_so),
        "theo_thao_tac": {ten: thong_ke([m for m in mau if m.thao_tac == ten], cua_so)
                          for ten in sorted({m.thao_tac for m in mau})},
        "ma_http": dict(sorted(Counter(str(m.ma) for m in mau).items())),
        "hang_doi_dieu_phoi": {"dau": hang_doi_dau, "cuoi": hang_doi_cuoi},
        "ket_noi_cu_dong": sum(n.khach.ket_noi_cu_dong for n in nguoi),
        "dem_khac": dict(ctx.dem),
        "docker": tong_hop_docker(do_dk.mau, tu, den),
        "vuot_nguong": {"ti_le_loi": tong["ti_le_loi"] > NGUONG_TI_LE_LOI,
                        "p95": bool(tong["p95_ms"] and tong["p95_ms"] > NGUONG_P95_GIAY * 1000)},
    }
    return ket_qua, dong_tho


def ghi_json(ts: argparse.Namespace, ket_qua: dict) -> None:
    """Ghi lại toàn bộ kết quả; gọi sau MỖI bậc để bị ngắt giữa chừng thì những bậc đã đo xong vẫn còn."""
    if ts.ra:
        ts.ra.parent.mkdir(parents=True, exist_ok=True)
        ts.ra.write_text(json.dumps(ket_qua, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def ghi_csv(ts: argparse.Namespace, dong: list[str], dau_tien: bool) -> None:
    """Nối các dòng của một bậc vào tệp CSV từng yêu cầu."""
    if ts.ra_tho:
        ts.ra_tho.parent.mkdir(parents=True, exist_ok=True)
        if dau_tien:
            ts.ra_tho.write_text("bac,thao_tac,nhom,ma_http,bat_dau_giay_ke_tu_t0_cua_bac,giay\n",
                                 encoding="utf-8", newline="\n")
        with ts.ra_tho.open("a", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(dong) + "\n")


def in_bac(kq: dict) -> None:
    n = kq["nguoi_ao"]
    print(f"\nBậc {kq['bac']} người ảo ({n['nguoi_gui']} người gửi, {n['dieu_phoi']} điều phối viên; "
          f"đăng nhập được {n['dang_nhap_duoc']}/{n['dat']}) — đo {kq['thoi_gian_giay'] - kq['khoi_dong_giay']} giây "
          f"sau {kq['khoi_dong_giay']} giây khởi động")
    print(f"  {'':8}{'yêu cầu':>9}{'y/c/giây':>10}{'trung vị':>11}{'p95':>10}{'p99':>10}{'lớn nhất':>11}{'lỗi':>7}{'tỷ lệ':>8}")
    for ten in ("tong", "doc", "ghi"):
        s = kq[ten]
        if not s["so_yeu_cau"]:
            print(f"  {ten:8}{0:>9}")
            continue
        print(f"  {ten:8}{s['so_yeu_cau']:>9}{s['thong_luong']:>10.2f}{s['trung_vi_ms']:>9.1f}ms{s['p95_ms']:>8.1f}ms"
              f"{s['p99_ms']:>8.1f}ms{s['lon_nhat_ms']:>9.1f}ms{s['so_loi']:>7}{s['ti_le_loi'] * 100:>7.2f}%")
    print("  mã HTTP: " + ", ".join(f"{k}×{v}" for k, v in kq["ma_http"].items()))
    hd = kq["hang_doi_dieu_phoi"]
    print(f"  hàng đợi điều phối (hồ sơ): {hd['dau']} → {hd['cuoi']}; kết nối cũ bị đóng và mở lại: "
          f"{kq['ket_noi_cu_dong']}; thao tác khác: {kq['dem_khac'] or '—'}")
    nang = sorted(kq["docker"].items(), key=lambda m: -m[1]["cpu_dinh_phan_tram"])[:4]
    print("  docker (CPU đỉnh % · bộ nhớ đỉnh MiB): " + "; ".join(
        f"{t} {v['cpu_dinh_phan_tram']:.1f} · {v['bo_nho_dinh_mib']:.0f}" for t, v in nang))
    if kq["vuot_nguong"]["ti_le_loi"] or kq["vuot_nguong"]["p95"]:
        print(f"  VƯỢT NGƯỠNG (lỗi > {NGUONG_TI_LE_LOI * 100:.0f} % hoặc p95 > {NGUONG_P95_GIAY:.0f} giây) — dừng tăng bậc.")


def doc_tham_so() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="python -m scripts.kiem_chung.do_tai",
        description="Đo tải cụm thử qua cổng API: nhiều người ảo đọc và ghi, đo thời gian phản hồi, thông lượng, "
                    "lỗi, CPU và bộ nhớ từng container.")
    p.add_argument("--bac", default="10,25,50,100", help="Số người ảo của từng bậc, cách nhau bằng dấu phẩy")
    p.add_argument("--thoi-gian", type=int, default=120, help="Giây mỗi bậc (mặc định 120)")
    p.add_argument("--khoi-dong", type=int, default=10, help="Giây đầu mỗi bậc không tính vào số đo (mặc định 10)")
    p.add_argument("--nghi-tu", type=float, default=2.0, help="Nghỉ giữa hai thao tác, ít nhất (giây, mặc định 2)")
    p.add_argument("--nghi-den", type=float, default=5.0, help="Nghỉ giữa hai thao tác, nhiều nhất (giây, mặc định 5)")
    p.add_argument("--ty-le-ghi", type=float, default=0.2, help="Tỷ lệ thao tác ghi (mặc định 0.2, tức đọc/ghi 80/20)")
    p.add_argument("--ty-le-dieu-phoi", type=float, default=0.3,
                   help="Tỷ lệ người ảo là điều phối viên (mặc định 0.3); số còn lại là người gửi")
    p.add_argument("--tai-khoan-nguoi-gui", default="an.nguyen", help="Tài khoản mẫu người gửi, cách nhau bằng dấu phẩy")
    p.add_argument("--tai-khoan-dieu-phoi", default="binh.tran", help="Tài khoản mẫu điều phối viên, cách nhau bằng dấu phẩy")
    p.add_argument("--mat-khau", default=MAT_KHAU_MAU, help="Mật khẩu mẫu công khai (chỉ dùng trên cụm thử)")
    p.add_argument("--cong-api", help="Địa chỉ cổng API (mặc định cổng GATEWAY_PORT của cụm thử)")
    p.add_argument("--keycloak", help="Địa chỉ Keycloak (mặc định cổng KEYCLOAK_PORT của cụm thử)")
    p.add_argument("--ra", type=Path, help="Ghi kết quả JSON vào tệp này")
    p.add_argument("--ra-tho", type=Path, help="Ghi từng yêu cầu (CSV) vào tệp này, để tính lại số đo")
    p.add_argument("--ranh", type=int, default=10, help="Giây đo lúc cụm rảnh trước bậc đầu (mặc định 10; 0 là bỏ)")
    p.add_argument("--nghi-giua-bac", type=int, default=15, help="Giây nghỉ giữa hai bậc (mặc định 15)")
    p.add_argument("--hat-giong", type=int, default=595, help="Hạt giống số ngẫu nhiên (mặc định 595)")
    p.add_argument("--chay-het", action="store_true", help="Không dừng tăng bậc khi vượt ngưỡng lỗi hay p95")
    them_tham_so_cum(p)
    ts = p.parse_args()
    try:
        ts.cac_bac = [int(x) for x in ts.bac.split(",") if x.strip()]
    except ValueError:
        thoat(f"--bac {ts.bac!r}: phải là các số nguyên cách nhau bằng dấu phẩy.", 2)
    if not ts.cac_bac or min(ts.cac_bac) < 1:
        thoat("--bac cần ít nhất một bậc, mỗi bậc từ 1 người trở lên.", 2)
    if ts.khoi_dong >= ts.thoi_gian:
        thoat("--khoi-dong phải nhỏ hơn --thoi-gian.", 2)
    if not 0 <= ts.ty_le_ghi <= 1 or not 0 <= ts.ty_le_dieu_phoi < 1 or ts.nghi_tu > ts.nghi_den:
        thoat("Tham số không hợp lệ: --ty-le-ghi trong [0,1], --ty-le-dieu-phoi trong [0,1), --nghi-tu <= --nghi-den.", 2)
    return ts


def main() -> int:
    dung_utf8()
    ts = doc_tham_so()
    cum = CumThu.tu_tham_so(ts)
    env = cum.env()
    cong_api = ts.cong_api or f"http://localhost:{env['GATEWAY_PORT']}"
    keycloak = (ts.keycloak or f"http://localhost:{env['KEYCLOAK_PORT']}").rstrip("/")
    host, cong = kiem_dich(cum, cong_api, keycloak)

    gioi_han = {
        "cong_api_theo_dia_chi": doc_bien_container(cum.container("cong-api"), "GATEWAY_RATE_LIMIT_COUNT",
                                                    "GATEWAY_RATE_LIMIT_WINDOW_SECONDS"),
        "tao_ho_so_theo_nguoi_dung": doc_bien_container(cum.container("backend"), "DXLAB_RATE_LIMIT_CREATE_CASE_MAX",
                                                        "DXLAB_RATE_LIMIT_CREATE_CASE_WINDOW_SECONDS"),
    }
    # Số tiến trình và bể kết nối của dịch vụ ứng dụng (#602) đổi sức chứa nên phải nằm trong kết quả: số đo không có
    # cấu hình đi kèm thì không so được với số đo khác
    dich_vu_ung_dung = doc_bien_container(
        cum.container("backend"), "DXLAB_BACKEND_WORKERS", "DXLAB_DATABASE_POOL_SIZE", "DXLAB_DATABASE_MAX_OVERFLOW",
        "DXLAB_DATABASE_POOL_TIMEOUT_SECONDS")
    if int(gioi_han["cong_api_theo_dia_chi"]["GATEWAY_RATE_LIMIT_COUNT"] or 0) <= 3000 or int(
            gioi_han["tao_ho_so_theo_nguoi_dung"]["DXLAB_RATE_LIMIT_CREATE_CASE_MAX"] or 0) <= 30:
        print("CẢNH BÁO: giới hạn tốc độ của cụm thử còn ở mức mặc định — số đo sẽ phản ánh giới hạn đó chứ không "
              "phải sức chứa. Xem đầu tệp do_tai.py để biết cách nâng khi dựng cụm thử.", file=sys.stderr)

    cfg = DangNhapCfg(keycloak, env["KEYCLOAK_REALM"], env["KEYCLOAK_PORTAL_CLIENT_ID"],
                      env["KEYCLOAK_PORTAL_SECRET"], ts.mat_khau)
    ng_gui = [t.strip() for t in ts.tai_khoan_nguoi_gui.split(",") if t.strip()]
    dieu_phoi = [t.strip() for t in ts.tai_khoan_dieu_phoi.split(",") if t.strip()]

    # Phiên của người giám sát: lấy danh mục và đếm hàng đợi, không tính vào số đo
    giam_sat = (Khach(host, cong), PhienToken(cfg, dieu_phoi[0]))
    try:
        giam_sat[1].dang_nhap()
    except Exception as loi:  # noqa: BLE001
        thoat(f"Không đăng nhập được bằng {dieu_phoi[0]!r} ở {keycloak}: {loi}", 2)

    def lay_danh_muc(duong: str) -> list[dict]:
        ma, tho, _ = giam_sat[0].goi("GET", duong, giam_sat[1].lay())
        if ma != 200:
            thoat(f"GET {duong} trả {ma} qua cổng API: không đo được.", 2)
        return json.loads(tho)

    loai = lay_danh_muc("/request-types")
    phong = [p["code"] for p in lay_danh_muc("/departments")]
    uu_tien = next((m["code"] for m in lay_danh_muc("/priorities") if m.get("is_default")), None)
    if not loai or not phong:
        thoat("Cụm chưa có loại yêu cầu hay phòng ban: không đo được.", 2)

    bat_dau_utc = dt.datetime.now(dt.UTC)
    ma_chay = bat_dau_utc.strftime("%Y%m%d-%H%M%S")
    ctx = NguCanh(host, cong, cfg, ts.ty_le_ghi, ts.nghi_tu, ts.nghi_den, ma_chay, loai, phong, uu_tien)

    cac_container = [c for c in (cum.container(d) for d in DICH_VU) if trang_thai_suc_khoe(c) != "khong-co"]
    dang_chay = [c for c in cac_container if trang_thai_suc_khoe(c) in ("healthy", "running")]
    thieu = [c for c in (cum.container(d) for d in DICH_VU) if c not in dang_chay]
    if thieu:
        print(f"CẢNH BÁO: các container chưa chạy hay chưa khỏe: {', '.join(thieu)}. Cụm mặc định có {len(DICH_VU)} "
              "dịch vụ; chờ chúng khỏe rồi đo lại nếu muốn đo đủ cụm.", file=sys.stderr)
    version = (GOC_KHO / "VERSION").read_text(encoding="utf-8").strip()
    thong_tin = thong_tin_may()
    ket_qua: dict = {
        "ma_chay": ma_chay,
        "bat_dau_utc": bat_dau_utc.isoformat(timespec="seconds"),
        "bat_dau_may": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "phien_ban_corelens": version,
        **thong_tin,
        "cum": {"du_an": cum.du_an, "container_dang_chay": dang_chay, "cong_api": f"{host}:{cong}",
                "gioi_han_toc_do": gioi_han, "dich_vu_ung_dung": dich_vu_ung_dung, "ho_so_co_san": dem_ho_so(cum)},
        "kich_ban": {
            "ty_le_ghi": ts.ty_le_ghi, "ty_le_dieu_phoi": ts.ty_le_dieu_phoi, "nghi_giay": [ts.nghi_tu, ts.nghi_den],
            "trong_so_doc": dict(TRONG_SO_DOC), "tai_khoan_nguoi_gui": ng_gui, "tai_khoan_dieu_phoi": dieu_phoi,
            "thoi_gian_giay": ts.thoi_gian, "khoi_dong_giay": ts.khoi_dong, "hat_giong": ts.hat_giong,
            "chu_ky_docker_giay": CHU_KY_DOCKER_GIAY, "so_loai_yeu_cau": len(loai), "so_phong_ban": len(phong),
        },
        "bac": [],
    }
    print(f"Đo tải cụm thử {cum.du_an} qua {host}:{cong} · Corelens {version} · {len(dang_chay)} container chạy · "
          f"hồ sơ có sẵn {ket_qua['cum']['ho_so_co_san']}")
    print("Dịch vụ ứng dụng: " + ", ".join(f"{k.removeprefix('DXLAB_')}={v}" for k, v in dich_vu_ung_dung.items()))

    do_dk = DoDocker(dang_chay, CHU_KY_DOCKER_GIAY)
    do_dk.start()
    try:
        if ts.ranh:
            print(f"\nĐo lúc rảnh {ts.ranh} giây…")
            t = time.perf_counter()
            time.sleep(ts.ranh)
            ket_qua["ranh"] = tong_hop_docker(do_dk.mau, t, time.perf_counter())
            ghi_json(ts, ket_qua)
        for i, bac in enumerate(ts.cac_bac):
            if i:
                time.sleep(ts.nghi_giua_bac)
            kq, dong_tho = chay_bac(bac, ts, ctx, giam_sat, do_dk, ng_gui, dieu_phoi)
            ket_qua["bac"].append(kq)
            ghi_json(ts, ket_qua)
            ghi_csv(ts, dong_tho, dau_tien=i == 0)
            in_bac(kq)
            if (kq["vuot_nguong"]["ti_le_loi"] or kq["vuot_nguong"]["p95"]) and not ts.chay_het:
                ket_qua["dung_o_bac"] = bac
                break
    except KeyboardInterrupt:
        print("\nBị ngắt: ghi những bậc đã đo xong.", file=sys.stderr)
        ctx.het_gio.set()
        ket_qua["bi_ngat"] = True
    finally:
        do_dk.dung.set()
        do_dk.join(timeout=70)
        ket_qua["loi_do_docker"] = do_dk.loi
        ket_qua["ho_so_sau_do"] = dem_ho_so(cum)

    ket_qua["hoan_tat"] = not ket_qua.get("bi_ngat", False)
    ghi_json(ts, ket_qua)
    if ts.ra:
        print(f"\nĐã ghi kết quả: {ts.ra}")
    if ts.ra_tho:
        print(f"Đã ghi từng yêu cầu: {ts.ra_tho}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
