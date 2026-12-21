"""Đường của trang Người và cấp (phiếu 1.14): danh sách người, cấp ở từng bộ não, quyền bật tắt thêm, cửa vào đã nối;
công tắc tại máy của câu 266; mời; đổi cấp; người này nghỉ và mở lại (câu 195).

- Tệp này không mở kho, không giữ ngữ cảnh người qua lượt: người lấy từ lượt của cửa vào, việc đổi sổ gọi hàm của Sổ
  người (ô `so` của lõi). Ai làm được gì do HÀM CỦA SỔ quyết (chỉ Chủ; mời, đặt cấp, mở lại chỉ ở cổng tại máy và chỉ
  khi công tắc bật hay ngăn đã xong); đường ở đây chỉ đổi lời từ chối thành câu cho người đọc.
- Công tắc chỉ khai ở cổng tại máy; hàm của sổ còn đòi dấu tại máy trong ngữ cảnh. Bật hay tắt có một dòng vết.
- Mời: thêm người vào sổ rồi nhờ tầng đăng nhập sinh một mã dùng một lần, sống 24 giờ. Mã thô trả đúng lần này, nằm
  sau dấu thăng của đường dẫn, dưới tên `loi-moi` để trang đăng nhập hiện đúng lời mời chứ không phải lời cấp lại
  mật khẩu (trình duyệt không gửi phần đó lên máy chủ); Zero không gửi cho ai, Chủ tự đưa.
- Trang bài kiểm (lát 1.15) ở `/bai-kiem`: tệp tĩnh; dữ liệu là kết quả lần chạy `dung\\kiem.py lat` gần nhất, đọc từ
  tệp lệnh kiểm ghi ra, chỉ Chủ xem. Đặt ở phần này vì phiếu 1.15 không mở thư mục đường nào khác.
- Mọi câu trả lời cấm lưu đệm. Câu khoá "chưa có ngăn" do máy chủ đưa, trang chỉ hiện."""

import json
from pathlib import Path

from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

from loi.hop_dong.chung import CAP, TuChoi
from loi.hop_dong.m1_nguoi import BatTat
from loi.hop_dong.m2_quyen import DONG_BANG, KHONG_BAT_DUOC
from loi.nguoi.so import CAU_TRUNG_TEN, ChuaMoNgan
from may_chu.khung.khai import AI_CUNG_DUOC, Duong
from may_chu.khung.ung_dung import luot_cua

KIN = {"Cache-Control": "no-store"}
DUONG_TRANG = "/nguoi"
_TEP_TRANG = Path(__file__).resolve().parents[3] / "web" / "trang" / "nguoi" / "index.html"
CAU_KHOA = "Chưa mời được ai: Zero đang chạy một ngăn, chờ làm xong ngăn riêng cho từng người."
CAU_BAT_CONG_TAC = ("Muốn mời ngay thì anh bật công tắc \"Cho người khác dùng Zero\" ở trang này, lúc mở Zero ngay trên "
                    "máy chạy Zero.")
CAU_CHI_TAI_MAY = ("Mời người, đặt cấp và mở lại người đã nghỉ chỉ làm được khi anh mở Zero ngay trên máy chạy Zero. "
                   "Từ ngoài, anh vẫn xem được danh sách và cho một người nghỉ.")
CAU_CONG_TAC_SAI = "Chưa đổi được công tắc: chỉ Chủ đổi được, lúc mở Zero ngay trên máy chạy Zero."
CAU_MOI_SAI = "Chưa mời được: cần một tên, một bộ não đang có, và một cấp trong Quản lý, Thành viên, Chỉ hỏi."
CAU_CAP_SAI = ("Chưa đổi được cấp: người, bộ não hay cấp không đúng. Chủ không có cấp để đổi, và cấp chỉ là Quản lý, "
               "Thành viên hoặc Chỉ hỏi.")
CAU_KHONG_BAT = ("Quyền này không bật thêm được cho ai khác Chủ: máy của anh, tiền và xoá hẳn không cần thẻ, mời người, "
                 "đọc bộ não khác luôn chỉ thuộc về Chủ. Anh vẫn tắt bớt được.")
CAU_NGHI_SAI = "Chưa cho nghỉ được: không có người này, người này đang nghỉ rồi, hoặc đó là Chủ."
CAU_MO_LAI_SAI = "Chưa mở lại được: người này không đang nghỉ, hoặc đã quá hạn 90 ngày và phần riêng đã bị xoá."
CAU_KHONG_XEM = "Chỉ Chủ và Quản lý của bộ não mở được trang này."
DUONG_BAI_KIEM = "/bai-kiem"
_TEP_BAI_KIEM = Path(__file__).resolve().parents[3] / "web" / "trang" / "bai-kiem" / "index.html"
# Tệp lệnh kiểm ghi sau mỗi lần chạy tầng lat (`dung\\kiem.py`, hằng cùng tên). Tệp này không nhập `dung`.
TEP_KET_QUA = Path(__file__).resolve().parents[3] / "thu" / "kiem" / "nhat-ky" / "ket-qua-lat.json"
KQ_BAI = ("xanh", "do", "bo_qua")


def _tra(du_lieu: dict, ma: int = 200) -> JSONResponse:
    return JSONResponse(du_lieu, status_code=ma, headers=KIN)


def _cau(cau: str, ma: int = 400) -> JSONResponse:
    return _tra({"detail": cau}, ma)


async def _than(request: Request) -> dict:
    try:
        than = await request.json()
    except Exception:  # noqa: BLE001 - thân không đọc được thì coi như thân trống
        return {}
    return than if isinstance(than, dict) else {}


def _so(request: Request):
    return request.app.state.khung.loi.so


def _khoa(so, ng) -> str:
    """Lý do người đang xem chưa mời, chưa đặt cấp được; trống khi làm được."""
    if ng.cap != "chu":
        return ""
    if not (so.kho_thu or so.ngan_da_xong() or so.cong_tac_moi_nguoi()):
        return f"{CAU_KHOA} {CAU_BAT_CONG_TAC}"
    return "" if ng.tai_may is True else CAU_CHI_TAI_MAY


async def trang(request: Request):
    """Trang tĩnh, không mang dữ liệu của ai: nó tự hỏi các đường bên dưới."""
    return HTMLResponse(_TEP_TRANG.read_text(encoding="utf-8"), headers=KIN)


async def danh_sach(request: Request):
    """Người, cấp ở từng bộ não, quyền bật tắt thêm, cửa vào đã nối. Chủ thấy mọi người; Quản lý chỉ thấy người trong
    bộ não mình đang ở."""
    luot, so = luot_cua(request), _so(request)
    ng = luot.nguoi()
    try:
        du_lieu = so.nguoi_va_cap(ng, luot.luc)
    except TuChoi:
        return _cau(CAU_KHONG_XEM, 403)
    la_chu, khoa = ng.cap == "chu", _khoa(so, ng)
    return _tra({"la_chu": la_chu, "tai_may": ng.tai_may is True, "toi": ng.nguoi, "luc": luot.luc,
                 "nguoi": list(du_lieu["nguoi"]), "bo_nao": list(du_lieu["bo_nao"]),
                 "cong_tac": {"bat": so.cong_tac_moi_nguoi(), "doi_duoc": la_chu and ng.tai_may is True},
                 "moi_duoc": la_chu and not khoa, "ly_do_khoa": khoa,
                 "cap": list(CAP), "quyen": list(DONG_BANG), "khong_bat_duoc": list(KHONG_BAT_DUOC)})


async def cong_tac(request: Request):
    """Chủ bật hay tắt công tắc của câu 266 (thân: `bat` đúng hoặc sai). Chỉ ở cổng tại máy có dấu tại máy."""
    luot, than = luot_cua(request), await _than(request)
    if type(than.get("bat")) is not bool:
        return _cau(CAU_CONG_TAC_SAI)
    try:
        return _tra({"bat": _so(request).dat_cong_tac_moi_nguoi(luot.nguoi(), than["bat"], luot.luc)})
    except TuChoi:
        return _cau(CAU_CONG_TAC_SAI, 403)


def _tu_choi(e: TuChoi, cau: str) -> JSONResponse:
    if isinstance(e, ChuaMoNgan):
        return _cau(f"{CAU_KHOA} {CAU_BAT_CONG_TAC}", 403)
    return _cau(CAU_TRUNG_TEN if str(e) == CAU_TRUNG_TEN else cau)


async def moi(request: Request):
    """Mời một người (thân: `ten`, `bo_nao`, `cap`). Trả mã người và đường dẫn đặt mật khẩu dùng một lần, 24 giờ."""
    luot, than, so = luot_cua(request), await _than(request), _so(request)
    ng = luot.nguoi()
    if ng.tai_may is not True and so.cong_tac_moi_nguoi():
        return _cau(CAU_CHI_TAI_MAY, 403)
    try:
        ma_nguoi = so.moi(ng, than.get("ten"), than.get("bo_nao"), than.get("cap"), luot.luc)
        ma = request.app.state.khung.loi.dang_nhap.tao_cap_lai(ng, ma_nguoi, luot.luc)
    except TuChoi as e:
        return _tu_choi(e, CAU_MOI_SAI)
    return _tra({"nguoi": ma_nguoi, "duong_dan": f"/dang-nhap#loi-moi={ma}", "het_sau_gio": 24})


def _bat_tat(tho) -> tuple | None:
    """Danh sách quyền bật tắt thêm từ thân yêu cầu; trống khi sai khuôn."""
    if not isinstance(tho, list) or len(tho) > len(DONG_BANG):
        return None
    ra = []
    for o in tho:
        if not isinstance(o, dict) or o.get("dong") not in DONG_BANG or type(o.get("bat")) is not bool:
            return None
        ra.append((o["dong"], o["bat"]))
    return tuple(ra)


async def dat_cap(request: Request):
    """Đổi cấp và quyền bật tắt thêm của một người ở một bộ não (thân: `nguoi`, `bo_nao`, `cap`, `bat_tat` tuỳ chọn).
    Sổ ghi vết trước khi đổi; có hiệu lực ở yêu cầu kế tiếp của người đó."""
    luot, than, so = luot_cua(request), await _than(request), _so(request)
    ng, nguoi, bo_nao = luot.nguoi(), than.get("nguoi"), than.get("bo_nao")
    if ng.tai_may is not True and so.cong_tac_moi_nguoi():
        return _cau(CAU_CHI_TAI_MAY, 403)
    cu = so.vai_cua(nguoi).get(bo_nao) if type(nguoi) is str and type(bo_nao) is str else None
    chon = _bat_tat(than["bat_tat"]) if "bat_tat" in than else None
    if "bat_tat" in than and chon is None:
        return _cau(CAU_CAP_SAI)
    if chon is not None and any(bat and dong in KHONG_BAT_DUOC for dong, bat in chon):
        return _cau(CAU_KHONG_BAT)
    try:
        bat_tat = (tuple(BatTat(dong=d, bat=b) for d, b in chon) if chon is not None
                   else (cu.bat_tat if cu is not None else ()))
        so.dat_cap(ng, nguoi, bo_nao, than.get("cap"), luot.luc, bat_tat, cu.truc_kenh if cu is not None else ())
    except TuChoi as e:
        return _tu_choi(e, CAU_CAP_SAI)
    return _tra({"dat": True})


async def nghi(request: Request):
    """Người này nghỉ (thân: `nguoi`): khoá ngay ở mọi cửa, hẹn xoá phần riêng sau 90 ngày."""
    luot, than = luot_cua(request), await _than(request)
    try:
        han = _so(request).cho_nghi(luot.nguoi(), than.get("nguoi"), luot.luc)
    except TuChoi:
        return _cau(CAU_NGHI_SAI)
    return _tra({"nghi": True, "han_xoa_rieng": han})


async def mo_lai(request: Request):
    """Mở lại một người đang nghỉ, trước hạn 90 ngày (thân: `nguoi`)."""
    luot, than, so = luot_cua(request), await _than(request), _so(request)
    ng = luot.nguoi()
    if ng.tai_may is not True and so.cong_tac_moi_nguoi():
        return _cau(CAU_CHI_TAI_MAY, 403)
    try:
        so.mo_lai(ng, than.get("nguoi"), luot.luc)
    except TuChoi as e:
        return _tu_choi(e, CAU_MO_LAI_SAI)
    return _tra({"mo_lai": True})


async def trang_bai_kiem(request: Request):
    """Trang tĩnh của bài kiểm, không mang dữ liệu: nó tự hỏi đường bên dưới."""
    return HTMLResponse(_TEP_BAI_KIEM.read_text(encoding="utf-8"), headers=KIN)


def _so_thuc(x) -> bool:
    return type(x) in (int, float)


def doc_ket_qua_bai_kiem(tep: Path) -> dict | None:
    """Kết quả lần chạy tầng lat gần nhất, đã soát khuôn: chỉ các ô trang cần, bài sai khuôn bị bỏ. Không có tệp, tệp
    hỏng hay sai khuôn thì trả trống."""
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or not isinstance(d.get("bai"), list) or type(d.get("lat")) is not str:
        return None
    if type(d.get("dat")) is not bool or not all(_so_thuc(d.get(o)) for o in ("luc", "tong_giay", "tran")):
        return None
    bai = [{"ten": b["ten"], "kq": b["kq"], "giay": b["giay"]} for b in d["bai"]
           if isinstance(b, dict) and type(b.get("ten")) is str and b.get("kq") in KQ_BAI and _so_thuc(b.get("giay"))]
    return {"lat": d["lat"], "dat": d["dat"], "luc": d["luc"], "tong_giay": d["tong_giay"], "tran": d["tran"],
            "dem": {k: sum(1 for b in bai if b["kq"] == k) for k in KQ_BAI},
            "cho_do": [c for c in d.get("cho_do") or [] if type(c) is str], "bai": bai}


async def ket_qua_bai_kiem(request: Request):
    """Bài nào xanh, bài nào đỏ, chạy lúc nào, mất bao lâu. Chỉ Chủ; chưa chạy lần nào thì `co` là sai."""
    luot_cua(request).nguoi()
    # khung có ô `tep_ket_qua_bai_kiem` thì đọc tệp đó (bài kiểm đặt, để không đọc kết quả thật của kho code)
    tep = getattr(request.app.state.khung, "tep_ket_qua_bai_kiem", None) or TEP_KET_QUA
    du_lieu = doc_ket_qua_bai_kiem(Path(tep))
    return _tra({"co": False} if du_lieu is None else {"co": True, **du_lieu})


# Trang là tệp tĩnh nên để `ai_cung_duoc`; dữ liệu chỉ ra ở đường đòi người. Không đường nào khai `khoa_ai`: khoá cho
# AI ngoài không xem được danh sách người và không đổi được quyền của ai.
DUONG = [
    Duong("GET", DUONG_TRANG, trang, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/nguoi/danh-sach", danh_sach, ai_duoc_vao=("chu", "quan_ly")),
    Duong("POST", "/nguoi/cong-tac", cong_tac, ai_duoc_vao="chu", cong=("tai_may",)),
    Duong("POST", "/nguoi/moi", moi, ai_duoc_vao="chu"),
    Duong("POST", "/nguoi/cap", dat_cap, ai_duoc_vao="chu"),
    Duong("POST", "/nguoi/nghi", nghi, ai_duoc_vao="chu"),
    Duong("POST", "/nguoi/mo-lai", mo_lai, ai_duoc_vao="chu"),
    Duong("GET", DUONG_BAI_KIEM, trang_bai_kiem, ai_duoc_vao=AI_CUNG_DUOC),
    Duong("GET", "/bai-kiem/ket-qua", ket_qua_bai_kiem, ai_duoc_vao="chu"),
]
