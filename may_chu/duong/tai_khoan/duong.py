"""Đường tài khoản (phiếu 1.11, phiên 1.11c): tạo Chủ lần đầu, đăng nhập, đăng xuất, tôi là ai, đổi mật khẩu, hai lớp
tuỳ chọn (câu 272), cấp lại mật khẩu; và từ lát 1.13: ba trang tĩnh (đăng nhập, tài khoản, thiết bị) nằm ở
`web\\trang\\`, danh sách thiết bị đang đăng nhập, cho một thiết bị ra, lịch sử đăng nhập, danh sách mọi người cho Chủ.

- Mọi việc đi qua MỘT tầng đăng nhập của cả máy chủ (ô `dang_nhap` của lõi, do lối khởi động nối). Tệp này không mở
  kho, không cầm lối đăng nhập, không giữ ngữ cảnh người qua lượt: đường đòi người lấy người từ lượt của cửa vào.
- Tạo Chủ lần đầu chỉ có ở cổng tại máy và đòi dấu tại máy (`ai_duoc_vao` là `tai_may`).
- Đăng nhập đặt bánh `zero_phien` (HttpOnly, SameSite=Strict; có tick "giữ tôi đăng nhập" thì bánh sống 30 ngày, không
  tick thì mất khi đóng trình duyệt). Hạn của phiên do cửa vào xét ở mỗi lượt (câu 259).
- Mọi câu trả lời của phần này cấm lưu đệm (`Cache-Control: no-store`). Mật khẩu, mã hai lớp, mã dự phòng, mã cấp lại
  chỉ đi trong THÂN yêu cầu và thân trả lời, không bao giờ ở địa chỉ: nhật ký truy cập chỉ ghi dòng yêu cầu. Tệp này
  không gọi nhật ký. Đường dẫn cấp lại để mã sau dấu thăng, phần đó trình duyệt không gửi lên máy chủ.
- Địa chỉ để đếm lần sai là địa chỉ của KẾT NỐI ở cả hai cổng; chưa đọc tiêu đề chuyển tiếp nào (đường hầm là việc của
  Phần 13).
- Tầng dưới từ chối (`TuChoi`, ví dụ bí mật hai lớp không giải được vì khoá mã hoá đã đổi): trả một câu rõ kèm lệnh
  cứu, không sập, không đưa lời của lỗi ra ngoài."""

from dataclasses import asdict
from pathlib import Path

from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

from loi.hop_dong.chung import TuChoi
from loi.may_chu.cua_vao import CAU_CHUA_MO
from loi.may_chu.khoi_dong import gio_may
from loi.nguoi.dang_nhap import CAU_DA_BAT_HAI_LOP, CAU_HONG, CAU_MAT_KHAU_NGAN, MatKhauYeu, chuan_ten
from may_chu.khung.khai import AI_CUNG_DUOC, DA_DANG_NHAP, TAI_MAY, Duong
from may_chu.khung.ung_dung import TEN_PHIEN, cong_cua, dau_hieu, la_tai_may, luot_cua

KIN = {"Cache-Control": "no-store"}
TEN_BO_NAO_DAU = "Bộ não chính"
DUONG_TRANG = "/dang-nhap"
CAU_DA_CO_CHU = "Máy này đã có tài khoản Chủ. Hãy đăng nhập."
CAU_TEN_TRONG = "Tên đăng nhập không được để trống và không quá 200 ký tự."
CAU_MAT_KHAU_CU_SAI = ("Mật khẩu hiện tại không đúng. Sai 5 lần trong 15 phút thì 15 phút sau mới làm lại được, kể cả "
                       "khi gõ đúng.")
CAU_MA_BAT_SAI = ("Mã không đúng, hoặc lần bật này đã quá 15 phút. Gõ mã mới đang hiện trong app, hoặc bấm bật lại từ "
                  "đầu.")
CAU_TAT_SAI = ("Chưa tắt được: cần đúng mật khẩu VÀ một mã hai lớp (hoặc một mã dự phòng). Sai 5 lần trong 15 phút "
               "thì 15 phút sau mới làm lại được.")
CAU_CAP_LAI_SAI = ("Chỉ cấp lại được mật khẩu cho một người khác đang có trong Zero. Chủ quên mật khẩu của chính mình "
                   "thì chạy lệnh cứu trên máy chạy Zero: uv run dung\\chay.py cuu-mat-khau \"<tên đăng nhập>\"")
CAU_MA_CAP_LAI_SAI = "Mã cấp lại không đúng, đã dùng, hoặc đã quá 24 giờ. Nhờ Chủ cấp một mã mới."
CAU_KHONG_DOC_DUOC = ("Zero không đọc được dữ liệu đăng nhập hay xác thực hai lớp của tài khoản này (khoá mã hoá có "
                      "thể đã đổi). Trên máy chạy Zero, chạy lệnh cứu: uv run dung\\chay.py cuu-hai-lop \"<tên đăng "
                      "nhập>\", hoặc cuu-mat-khau.")
CAU_KHONG_CO_THIET_BI = ("Không cho thiết bị này ra được: nó không còn đăng nhập, không phải của anh chị, hoặc chính là "
                         "thiết bị đang dùng. Muốn rời thiết bị đang dùng thì bấm Đăng xuất.")
DUONG_TAI_KHOAN, DUONG_THIET_BI = "/tai-khoan", "/thiet-bi"
_WEB_TRANG = Path(__file__).resolve().parents[3] / "web" / "trang"
_TRANG = {DUONG_TRANG: "dang-nhap/index.html", DUONG_TAI_KHOAN: "tai-khoan/index.html",
          DUONG_THIET_BI: "tai-khoan/thiet-bi.html"}


def _tra(du_lieu: dict, ma: int = 200) -> JSONResponse:
    return JSONResponse(du_lieu, status_code=ma, headers=KIN)


def _cau(cau: str, ma: int = 400) -> JSONResponse:
    return _tra({"detail": cau}, ma)


def _tang(request: Request):
    """Tầng đăng nhập của cả máy chủ, hoặc trống khi lối khởi động chưa nối."""
    loi = request.app.state.khung.loi
    return None if loi is None else getattr(loi, "dang_nhap", None)


async def _than(request: Request) -> dict:
    try:
        than = await request.json()
    except Exception:  # noqa: BLE001 - thân không đọc được thì coi như thân trống
        return {}
    return than if isinstance(than, dict) else {}


def _chu(than: dict, o: str) -> str:
    gia_tri = than.get(o)
    return gia_tri if type(gia_tri) is str else ""


def _dia_chi(request: Request) -> str:
    """Địa chỉ của kết nối, để đếm lần sai. Không đọc tiêu đề chuyển tiếp nào."""
    return (request.client.host if request.client else "") or "khong-ro"


def _khong_doc_duoc(ham):
    """Bọc một đường đòi người: tầng dưới từ chối thì trả câu rõ, không sập."""

    async def boc(request: Request):
        try:
            return await ham(request)
        except TuChoi:
            return _cau(CAU_KHONG_DOC_DUOC, 409)

    boc.__name__, boc.__doc__ = ham.__name__, ham.__doc__
    return boc


# ---------- trang, lần đầu ----------


async def trang(request: Request):
    """Một trong ba trang tĩnh của lát 1.13: đăng nhập, tài khoản, thiết bị. Trang không mang dữ liệu của ai: nó tự
    hỏi các đường bên dưới, và tự dẫn về trang đăng nhập khi chưa có phiên."""
    return HTMLResponse((_WEB_TRANG / _TRANG[request.url.path]).read_text(encoding="utf-8"), headers=KIN)


async def lan_dau(request: Request):
    """Máy đã có Chủ chưa, và yêu cầu này có tạo Chủ được không (chỉ ở cổng tại máy có dấu tại máy)."""
    loi = request.app.state.khung.loi
    co_chu = loi is not None and loi.tinh_trang().co_chu
    tai_may = la_tai_may(request)
    return _tra({"co_chu": co_chu, "tai_may": tai_may, "tao_duoc": tai_may and not co_chu and _tang(request) is not None})


async def tao_chu(request: Request):
    """Tạo tài khoản Chủ lần đầu: tên đăng nhập, mật khẩu, tên bộ não đầu. Bộ gác của đường đã đòi dấu tại máy; hàm
    dựng Chủ của lối khởi động chỉ chạy khi chưa có Chủ."""
    than, tang, loi = await _than(request), _tang(request), request.app.state.khung.loi
    if tang is None:
        return _cau(CAU_CHUA_MO, 403)
    if loi.tinh_trang().co_chu:
        return _cau(CAU_DA_CO_CHU, 409)
    if chuan_ten(than.get("ten")) is None:
        return _cau(CAU_TEN_TRONG)
    try:
        tang.tao_chu(loi, _chu(than, "ten"), than.get("mat_khau"), _chu(than, "ten_bo_nao").strip() or TEN_BO_NAO_DAU,
                     dau_hieu(request, "tao-chu-lan-dau"), gio_may())
    except MatKhauYeu:
        return _cau(CAU_MAT_KHAU_NGAN)
    except TuChoi:
        return _cau(CAU_CHUA_MO, 403)
    return _tra({"tao": True})


# ---------- đăng nhập, đăng xuất ----------


async def dang_nhap(request: Request):
    """Thân: `ten`, `mat_khau`, `ma` (mã hai lớp hoặc mã dự phòng, chỉ cần khi người đó đã bật), `giu` (ô "giữ tôi
    đăng nhập"). Được thì 200 và đặt bánh phiên; còn lại 401 với `trang_thai` là `hong` hay `can_hai_lop`."""
    than, tang = await _than(request), _tang(request)
    if tang is None or not tang.da_co_loi():  # chưa có Chủ: cùng một câu như sai mật khẩu
        return _tra({"trang_thai": "hong", "detail": CAU_HONG}, 401)
    thiet_bi = " ".join(request.headers.get("user-agent", "").split())[:120] or "trình duyệt"
    try:
        kq = tang.dang_nhap(_chu(than, "ten"), _chu(than, "mat_khau"), dia_chi=_dia_chi(request),
                            cong=cong_cua(request), co_chia_tai_may=la_tai_may(request), luc=gio_may(),
                            thiet_bi=thiet_bi, giu=than.get("giu") is True, ma_hai_lop=_chu(than, "ma") or None)
    except TuChoi:
        return _tra({"trang_thai": "hong", "detail": CAU_KHONG_DOC_DUOC}, 401)
    if kq.trang_thai != "duoc" or not kq.ma_phien:
        trang_thai = "can_hai_lop" if kq.trang_thai == "can_hai_lop" else "hong"
        return _tra({"trang_thai": trang_thai, "detail": kq.cau or CAU_HONG}, 401)
    tl = _tra({"trang_thai": "duoc", "giu": kq.giu})
    tl.set_cookie(TEN_PHIEN, kq.ma_phien, max_age=kq.song_giay, httponly=True, samesite="strict", path="/")
    return tl


async def dang_xuat(request: Request):
    """Đăng xuất phiên của lượt này và xoá bánh phiên."""
    luot = luot_cua(request)
    tl = _tra({"dang_xuat": _tang(request).dang_xuat(luot.nguoi(), luot.luc)})
    tl.delete_cookie(TEN_PHIEN, path="/", httponly=True, samesite="strict")
    return tl


async def dang_xuat_noi_khac(request: Request):
    """Đăng xuất mọi thiết bị khác của chính mình; thiết bị đang dùng ở lại."""
    luot = luot_cua(request)
    return _tra({"thu_hoi": _tang(request).dang_xuat_noi_khac(luot.nguoi(), luot.luc)})


async def toi(request: Request):
    """Tôi là ai ở lượt này, kèm tình trạng hai lớp của chính mình."""
    ng, tang = luot_cua(request).nguoi(), _tang(request)
    return _tra({"nguoi": ng.nguoi, "ten": tang.ten_cua(ng) or "", "cap": ng.cap, "bo_nao": ng.bo_nao,
                 "tai_may": ng.tai_may, "hai_lop": tang.tinh_trang_hai_lop(ng).bat})


# ---------- thiết bị đang đăng nhập, lịch sử đăng nhập (lát 1.13) ----------


async def phien(request: Request):
    """Các thiết bị đang đăng nhập: của chính mình; Chủ thấy của mọi người. `ma` là mã của dòng, không phải bánh."""
    luot = luot_cua(request)
    return _tra({"phien": [asdict(t) for t in _tang(request).thiet_bi(luot.nguoi(), luot.luc)], "luc": luot.luc})


async def cho_ra(request: Request):
    """Cho một thiết bị khác ra (thân: `ma`): yêu cầu kế tiếp của nó bị từ chối, kể cả tin kế trên WebSocket đang mở."""
    luot, than = luot_cua(request), await _than(request)
    duoc = _tang(request).cho_ra(luot.nguoi(), than.get("ma"), luot.luc)
    return _tra({"cho_ra": True}) if duoc else _cau(CAU_KHONG_CO_THIET_BI)


async def lich_su(request: Request):
    """Lịch sử đăng nhập, mới trước: của chính mình; Chủ thấy của mọi người."""
    return _tra({"lich_su": [asdict(d) for d in _tang(request).lich_su(luot_cua(request).nguoi())]})


async def moi_nguoi(request: Request):
    """Chủ xem danh sách mọi người, để tạo mã cấp lại mật khẩu cho người khác."""
    return _tra({"nguoi": [{"ma": ma, "ten": ten, "la_chu": la_chu}
                           for ma, ten, la_chu in _tang(request).moi_nguoi(luot_cua(request).nguoi())]})


async def doi_mat_khau(request: Request):
    """Đổi mật khẩu của chính mình: phiên đang dùng ở lại, các nơi khác bị đăng xuất."""
    luot, than = luot_cua(request), await _than(request)
    try:
        duoc = _tang(request).doi_mat_khau(luot.nguoi(), _chu(than, "mat_khau_cu"), than.get("mat_khau_moi"), luot.luc)
    except MatKhauYeu:
        return _cau(CAU_MAT_KHAU_NGAN)
    return _tra({"doi": True}) if duoc else _cau(CAU_MAT_KHAU_CU_SAI)


# ---------- hai lớp tuỳ chọn (câu 272) ----------


async def hai_lop(request: Request):
    tt = _tang(request).tinh_trang_hai_lop(luot_cua(request).nguoi())
    return _tra({"bat": tt.bat, "ma_du_phong_con": tt.ma_du_phong_con})


async def hai_lop_bat_dau(request: Request):
    """Bước một: trả bí mật (để nhập tay) và chuỗi `otpauth://` (để vẽ mã QR). Chưa bật gì."""
    luot, than, tang = luot_cua(request), await _than(request), _tang(request)
    ng = luot.nguoi()
    if tang.tinh_trang_hai_lop(ng).bat:
        return _cau(CAU_DA_BAT_HAI_LOP, 409)
    cho = tang.bat_dau_hai_lop(ng, luot.luc, _chu(than, "ten")[:80])
    return _tra({"bi_mat": cho.bi_mat, "duong_otpauth": cho.duong_otpauth, "het_luc": cho.het_luc})


async def hai_lop_xac_nhan(request: Request):
    """Bước hai: gõ một mã đúng thì hai lớp bật, và nhận 10 mã dự phòng, chỉ hiện lần này."""
    luot, than = luot_cua(request), await _than(request)
    cac_ma = _tang(request).xac_nhan_hai_lop(luot.nguoi(), _chu(than, "ma").strip(), luot.luc)
    return _cau(CAU_MA_BAT_SAI) if cac_ma is None else _tra({"ma_du_phong": list(cac_ma)})


async def hai_lop_tat(request: Request):
    """Tắt hai lớp của chính mình: cần mật khẩu VÀ một mã hai lớp hay mã dự phòng (như Javis)."""
    luot, than = luot_cua(request), await _than(request)
    duoc = _tang(request).tat_hai_lop_bang_mat_khau(luot.nguoi(), _chu(than, "mat_khau"), _chu(than, "ma") or None,
                                                     luot.luc)
    return _tra({"tat": True}) if duoc else _cau(CAU_TAT_SAI)


async def hai_lop_ma_du_phong(request: Request):
    """Sinh lại 10 mã dự phòng: cần mật khẩu, bộ cũ hết hiệu lực ngay. Bộ mới chỉ hiện lần này."""
    luot, than = luot_cua(request), await _than(request)
    cac_ma = _tang(request).sinh_lai_ma_du_phong(luot.nguoi(), _chu(than, "mat_khau"), luot.luc)
    return _cau(CAU_MAT_KHAU_CU_SAI) if cac_ma is None else _tra({"ma_du_phong": list(cac_ma)})


# ---------- cấp lại mật khẩu ----------


async def cap_lai(request: Request):
    """Chủ tạo mã cấp lại cho MỘT NGƯỜI KHÁC (thân: `nguoi` là mã người). Mã thô trả đúng lần này; Chủ tự đưa cho người
    đó. Mã dùng một lần, sống 24 giờ."""
    luot, than = luot_cua(request), await _than(request)
    try:
        ma = _tang(request).tao_cap_lai(luot.nguoi(), than.get("nguoi"), luot.luc)
    except TuChoi:
        return _cau(CAU_CAP_LAI_SAI)
    return _tra({"ma": ma, "duong_dan": f"{DUONG_TRANG}#cap-lai={ma}", "het_sau_gio": 24})


async def dat_lai(request: Request):
    """Người có mã cấp lại đặt mật khẩu mới. Chỉ đặt mật khẩu, không mở phiên: sau đó đăng nhập như thường."""
    than, tang = await _than(request), _tang(request)
    if tang is None or not tang.da_co_loi():
        return _cau(CAU_MA_CAP_LAI_SAI)
    try:
        duoc = tang.dat_bang_cap_lai(than.get("ma"), than.get("mat_khau_moi"), gio_may())
    except MatKhauYeu:
        return _cau(CAU_MAT_KHAU_NGAN)
    except TuChoi:
        return _cau(CAU_MA_CAP_LAI_SAI)
    return _tra({"dat": True}) if duoc else _cau(CAU_MA_CAP_LAI_SAI)


# Ba trang là tệp tĩnh, không mang dữ liệu của ai, nên để `ai_cung_duoc`: dữ liệu chỉ ra ở các đường đòi người.
# Đường không đòi người (`ai_cung_duoc`): trang, trạng thái lần đầu, đăng nhập và đặt lại bằng mã, vì chính chúng là
# chỗ người chưa có phiên phải vào được; thứ được xét là mật khẩu, mã hai lớp, mã cấp lại, trong tầng đăng nhập. Không
# đường nào ở đây khai `khoa_ai`: khoá cho AI ngoài không đổi được mật khẩu, hai lớp hay phiên của ai.
DUONG = [
    Duong("GET", DUONG_TRANG, trang, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", DUONG_TAI_KHOAN, trang, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", DUONG_THIET_BI, trang, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/tai-khoan/lan-dau", lan_dau, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("POST", "/tai-khoan/tao-chu", tao_chu, ai_duoc_vao=TAI_MAY, cong=("tai_may",)),
    Duong("POST", "/tai-khoan/dang-nhap", dang_nhap, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("POST", "/tai-khoan/dat-lai", dat_lai, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("POST", "/tai-khoan/dang-xuat", _khong_doc_duoc(dang_xuat), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/dang-xuat-noi-khac", _khong_doc_duoc(dang_xuat_noi_khac), ai_duoc_vao=DA_DANG_NHAP),
    Duong("GET", "/tai-khoan/toi", _khong_doc_duoc(toi), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/mat-khau", _khong_doc_duoc(doi_mat_khau), ai_duoc_vao=DA_DANG_NHAP),
    Duong("GET", "/tai-khoan/hai-lop", _khong_doc_duoc(hai_lop), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/hai-lop/bat-dau", _khong_doc_duoc(hai_lop_bat_dau), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/hai-lop/xac-nhan", _khong_doc_duoc(hai_lop_xac_nhan), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/hai-lop/tat", _khong_doc_duoc(hai_lop_tat), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/hai-lop/ma-du-phong", _khong_doc_duoc(hai_lop_ma_du_phong), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/cap-lai", _khong_doc_duoc(cap_lai), ai_duoc_vao="chu"),
    Duong("GET", "/tai-khoan/phien", _khong_doc_duoc(phien), ai_duoc_vao=DA_DANG_NHAP),
    Duong("POST", "/tai-khoan/phien/cho-ra", _khong_doc_duoc(cho_ra), ai_duoc_vao=DA_DANG_NHAP),
    Duong("GET", "/tai-khoan/lich-su", _khong_doc_duoc(lich_su), ai_duoc_vao=DA_DANG_NHAP),
    Duong("GET", "/tai-khoan/moi-nguoi", _khong_doc_duoc(moi_nguoi), ai_duoc_vao="chu"),
]
