"""Người ở trong từng ứng dụng: Gmail có danh sách của Gmail, Zalo có danh sách của Zalo, mỗi người một mức. Ai chưa chọn thì theo mức của ứng dụng.

Mức do người dùng chọn, ở chính ứng dụng đó, ngay trên thẻ, dưới câu trả lời, hay bằng lời. Zero chỉ thêm tên để chọn, không bao giờ tự đặt hay tự nới.
Mức là của riêng từng tài khoản."""

import json
import re

import mcp.types as mt
from fastapi import APIRouter, Depends


from .. import chu_nha, ket_noi, kho, luot, nhat_ky, phep
from ..duong import ai, bo, can, tuy
from ..loi import Loi
from ..nguoi import la_quan_ly

# ung: mã ứng dụng trong ket_noi, hay "khach/<mã kênh>". lan: số lần liền bấm gửi mà không sửa chữ nào
BANG = [
    """CREATE TABLE nq_nguoi(nguoi TEXT NOT NULL, ung TEXT NOT NULL, khoa TEXT NOT NULL, ten TEXT NOT NULL DEFAULT '', hien TEXT NOT NULL, muc TEXT NOT NULL DEFAULT '', lan INTEGER NOT NULL DEFAULT 0,
    da_moi INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL, PRIMARY KEY(nguoi, ung, khoa))""",
    "UPDATE nq_nguoi SET muc='' WHERE ung LIKE 'khach/%' AND muc='toan_quyen'",
]
router = APIRouter(prefix="/api/nguoi-quen")


# ---------- cho cổng ----------
def muc_cua(bo_nao: str, nguoi: str, ung: str):
    """Hàm tra mức của một người trong ứng dụng này, None là chưa chọn."""
    return {
        d["khoa"]: d["muc"] for d in kho.doc(bo_nao, "SELECT khoa, muc FROM nq_nguoi WHERE nguoi=? AND ung=? AND muc<>''", nguoi, ung)
    }.get


def ung_khach(kenh: str) -> str:
    return f"khach/{kenh}"


def bi_chan(bo_nao: str, ung: str, khoa: str) -> bool:
    """Có ai trong trợ lý đặt người này ở Chỉ đọc không. Khách là của cả tiệm, không thuộc về riêng ai."""
    return bool(kho.mot(bo_nao, "SELECT 1 FROM nq_nguoi WHERE ung=? AND khoa=? AND muc='doc'", ung, khoa))


def da_gui(bo_nao: str, nguoi: str, ung: str, nhan: dict[str, str], da_sua: bool = False, ten: dict[str, str] | None = None) -> None:
    """Người này vừa bấm gửi. Phải sửa lời mới gửi thì đếm lại từ đầu: chưa tới lúc để Zero tự gửi."""
    for k, hien in nhan.items():
        if hien != "?":
            _co(bo_nao, nguoi, ung, k, hien, (ten or {}).get(k, ""))
            kho.ghi(
                bo_nao,
                "UPDATE nq_nguoi SET lan=CASE WHEN ? THEN 0 ELSE lan+1 END, luc=? WHERE nguoi=? AND ung=? AND khoa=?",
                int(da_sua),
                kho.bay_gio(),
                nguoi,
                ung,
                k,
            )


def nhac(bo_nao: str, nguoi: str, ung: str, nhan: dict[str, str], ten: dict[str, str]) -> str:
    """Người này chưa chọn mức ở đây mà đang bị cấm ở ứng dụng khác, cùng địa chỉ hay cùng tên: "đừng gửi cho chị Hạnh" thường là câu về người."""
    cam = kho.doc(bo_nao, "SELECT * FROM nq_nguoi WHERE nguoi=? AND ung<>? AND muc='doc'", nguoi, ung)
    if cam:
        co = muc_cua(bo_nao, nguoi, ung)
        for k, hien in nhan.items():
            t = _ten_tron(ten.get(k, ""))
            if hien != "?" and not co(k) and (d := next((d for d in cam if d["khoa"] == k or t and t == _ten_tron(d["ten"])), None)):
                return f"LƯU Ý: bạn đã đặt {d['ten'] or d['hien']} ở Chỉ đọc bên {ten_ung(bo_nao, d['ung'])}. Vẫn gửi ở đây chứ"
    return ""


_O_TEN = ("ten", "name", "full_name", "fullname", "display_name", "displayname", "ho_ten", "title", "username")


def ten_tu_ket_qua(cac: list[str], nhan: dict[str, str]) -> dict[str, str]:
    """Tên của từng nơi nhận, lấy từ thứ Zero vừa tra trong cuộc này: danh bạ có mã kèm tên, thư có "Tên <địa chỉ>"."""
    ra: dict[str, str] = {}
    can = {hien.strip().lower(): k for k, hien in nhan.items() if hien != "?"}

    def di(x) -> None:
        if isinstance(x, dict):
            nho = {k.lower(): v for k, v in x.items()}
            if t := next((nho[o] for o in _O_TEN if isinstance(nho.get(o), str) and nho[o].strip()), None):
                for v in x.values():
                    if isinstance(v, (str, int)) and (k := can.get(str(v).strip().lower())) and str(v) != t:
                        ra.setdefault(k, " ".join(t.split())[:80])
            for v in x.values():
                di(v)
        elif isinstance(x, list):
            for v in x:
                di(v)

    for c in reversed(cac):
        for hien, k in can.items():
            if "@" in hien and (m := re.search(rf"([^\s<>\"',;:\\][^<>\"',;:\n\\]{{1,60}}?)\\?\"?\s*<{re.escape(hien)}>", c, re.I)):
                ra.setdefault(k, m[1].strip())
        try:
            di(json.loads(c))
        except ValueError:
            pass  # kết quả là chữ thường, không phải bảng
    return ra


# ---------- danh sách ----------
_XUNG = {"anh", "chi", "em", "co", "chu", "bac", "ong", "ba", "ms", "mr", "mrs"}


def _ten_tron(ten: str) -> str:
    """ "Chị Hạnh" với "Hạnh" là một cách gọi."""
    tu = phep.khong_dau(ten).split()
    return " ".join(tu[1:] if len(tu) > 1 and tu[0] in _XUNG else tu)


def _co(bo_nao: str, nguoi: str, ung: str, khoa: str, hien: str, ten: str = "") -> None:
    """Có tên trong danh sách của ứng dụng. Tên chỉ điền khi đang trống: người dùng đã đặt thì giữ."""
    if m := re.match(r"\s*\"?([^<\"]{2,60}?)\"?\s*<", hien):
        ten = ten or m[1].strip()
    kho.ghi(
        bo_nao,
        "INSERT INTO nq_nguoi(nguoi, ung, khoa, ten, hien, luc) VALUES(?,?,?,?,?,?) ON CONFLICT DO UPDATE SET ten=CASE WHEN ten='' THEN excluded.ten ELSE ten END",
        nguoi,
        ung,
        khoa,
        ten[:80],
        (phep.DIA_CHI.search(hien) or [hien])[0][:200],
        kho.bay_gio(),
    )


def ten_ung(bo_nao: str, ung: str) -> str:
    if ung.startswith("khach/"):
        from .khach import cac_kenh

        k = kho.mot(bo_nao, "SELECT loai FROM kh_kenh WHERE ma=?", ung.removeprefix("khach/"))
        return cac_kenh()[k["loai"]].ten if k and k["loai"] in cac_kenh() else "hộp thư khách"
    h = kho.mot(bo_nao, "SELECT ten FROM ket_noi WHERE ma=?", ung)
    return h["ten"] if h else "ứng dụng đã gỡ"


def _ra(bo_nao: str, d: dict) -> dict:
    return {
        "ung": d["ung"],
        "ten_ung": ten_ung(bo_nao, d["ung"]),
        "khoa": d["khoa"],
        "ten": d["ten"] or d["hien"],
        "hien": d["hien"] if d["ten"] else "",
        "muc": d["muc"],
        "lan": d["lan"],
    }


def danh_sach(bo_nao: str, nguoi: str, ung: str = "") -> list[dict]:
    """Ai đã được chọn mức đứng trước, rồi tới người hay gửi."""
    return [
        _ra(bo_nao, d)
        for d in kho.doc(
            bo_nao, "SELECT * FROM nq_nguoi WHERE nguoi=? AND (?='' OR ung=?) ORDER BY muc='', lan DESC, luc DESC", nguoi, ung, ung
        )
    ]


def mot(bo_nao: str, nguoi: str, ung: str, khoa: str, hien: str = "", ten: str = "") -> dict:
    d = kho.mot(bo_nao, "SELECT * FROM nq_nguoi WHERE nguoi=? AND ung=? AND khoa=?", nguoi, ung, khoa)
    return _ra(bo_nao, d or {"ung": ung, "khoa": khoa, "ten": ten, "hien": hien or khoa, "muc": "", "lan": 0})


def dat(bo_nao: str, nguoi: dict, ung: str, khoa: str, moi: str, hien: str = "", ten: str = "") -> dict:
    """Đổi mức của một người trong một ứng dụng. `moi` trống là về theo ứng dụng. Chỉ gọi tới từ một cú bấm hay một câu nói của người dùng."""
    if moi and moi not in chu_nha.TEN_MUC:
        raise Loi("Chọn Chỉ đọc, Đề xuất hoặc Toàn quyền.")
    if ung.startswith("khach/"):
        if not la_quan_ly(bo_nao, nguoi):
            raise Loi("Khách của cả tiệm thì Quản lý mới đổi được.", ma=403)
        if moi == "toan_quyen":
            raise Loi("Tin cho khách luôn có người đọc rồi bấm Gửi.", "Chọn Đề xuất hoặc Chỉ đọc.")
    cu = kho.mot(bo_nao, "SELECT muc FROM nq_nguoi WHERE nguoi=? AND ung=? AND khoa=?", nguoi["ma"], ung, khoa)
    if not cu:
        if not re.fullmatch(r"[^\s:]{1,80}:.{1,200}", khoa) or not hien.strip() or ten_ung(bo_nao, ung) == "ứng dụng đã gỡ":
            raise Loi("Không có người này trong danh sách.", ma=404)
        _co(bo_nao, nguoi["ma"], ung, khoa, hien, ten)
    kho.ghi(bo_nao, "UPDATE nq_nguoi SET muc=? WHERE nguoi=? AND ung=? AND khoa=?", moi, nguoi["ma"], ung, khoa)
    ra = mot(bo_nao, nguoi["ma"], ung, khoa)
    nhat_ky.ghi(
        bo_nao,
        f"Đổi mức gửi cho {ra['ten']}",
        f"{nguoi['ten']}: {ra['ten_ung']}, {chu_nha.TEN_MUC.get((cu or {}).get('muc'), 'chưa chọn')} thành {chu_nha.TEN_MUC.get(moi, 'chưa chọn')}",
    )
    return ra


# ---------- nói bằng lời ----------
CONG_CU = [
    mt.Tool(
        name="muc_gui",
        description='Người dùng nói muốn Zero được gửi thẳng, phải hỏi, hay không được gửi cho một người ("anh Tuấn thì cứ gửi luôn", "Zalo của chị Hạnh thì hỏi tôi trước"). '
        "Mức nằm ở từng ứng dụng. Nới ra thì thẻ xác nhận tự hiện. Mức gửi chỉ nằm ở đây: đừng ghi thêm vào quy định. Bỏ trống muc để xem danh sách.",
        inputSchema={
            "type": "object",
            "properties": {
                "ten": {"type": "string", "description": "Tên hay địa chỉ, để tìm trong danh sách"},
                "muc": {"type": "string", "enum": list(chu_nha.TEN_MUC)},
                "dia_chi": {
                    "type": "string",
                    "description": "Địa chỉ email, số điện thoại hay mã của người đó, lấy từ thư hay danh bạ vừa đọc. Có thì đặt được cho cả người chưa từng gửi",
                },
                "ung_dung": {
                    "type": "string",
                    "description": "Tên ứng dụng người dùng nói tới, như Gmail, Zalo. Trống là mọi ứng dụng đang có người đó",
                },
            },
            "required": ["ten"],
        },
    )
]
NHAN = {"muc_gui": ("Xem mức gửi", "ten")}


async def goi(l, ten: str, a: dict) -> str:
    tim, m, o = _ten_tron(str(a.get("ten") or "")).split(), a.get("muc"), phep.khong_dau(str(a.get("ung_dung") or ""))
    if m and m not in chu_nha.TEN_MUC:
        raise Loi("Chọn doc, de_xuat hoặc toan_quyen.")
    khop = [
        d
        for d in danh_sach(l.bo_nao, l.nguoi["ma"])
        if all(t in phep.khong_dau(f"{d['ten']} {d['hien']}") for t in tim) and o in phep.khong_dau(d["ten_ung"])
    ]
    if not khop and (noi := str(a.get("dia_chi") or "").strip()):
        ung = [h for h in kho.doc(l.bo_nao, "SELECT * FROM ket_noi WHERE bat=1") if o in phep.khong_dau(h["ten"])]
        if len(ung) != 1:
            return f"Ở ứng dụng nào? Đang nối: {', '.join(h['ten'] for h in ung) or 'chưa có ứng dụng nào'}. Gọi lại với ung_dung."
        khop = [
            mot(
                l.bo_nao,
                l.nguoi["ma"],
                ung[0]["ma"],
                phep.khoa_noi(noi, ket_noi.slug_cua(ung[0]["ten"])),
                noi,
                str(a.get("ten") or "")[:80],
            )
        ]
    if not khop:
        return "Chưa có ai khớp. Tìm địa chỉ của người đó trong thư hay danh bạ rồi gọi lại với dia_chi. Không tìm ra thì hỏi người dùng địa chỉ."
    ke = lambda ds: "\n".join(
        f"- {d['ten']}{' ' + d['hien'] if d['hien'] else ''} ở {d['ten_ung']}: {chu_nha.TEN_MUC.get(d['muc'], 'chưa chọn, theo mức của ứng dụng')}"
        for d in ds
    )  # noqa: E731
    if not m:
        return ke(khop[:20])
    if len({_ten_tron(d["ten"]) for d in khop}) > 1:
        return f"Có nhiều người khớp, hỏi người dùng muốn ai, rồi gọi lại với đúng tên hay địa chỉ:\n{ke(khop[:20])}"
    doi = [d for d in khop if d["muc"] != m]
    if not doi:
        return f"Đang đúng mức đó rồi, không phải đổi.\n{ke(khop)}"
    if m == "toan_quyen" and any(d["ung"].startswith("khach/") for d in doi):
        return "Khách của tiệm thì không gửi luôn được: tin nào cũng có người đọc rồi bấm Gửi. Nói đúng như vậy."
    if m == "toan_quyen" or any(
        d["muc"] == "doc" for d in doi
    ):  # siết lại thì làm luôn: người dùng vừa nói, và nhầm thì cũng không gửi nhầm cho ai
        noi = ", ".join(d["ten_ung"] + (f" (đang {chu_nha.TEN_MUC[d['muc']]})" if d["muc"] else "") for d in doi)
        cho, ly = await luot.hien_the(
            l,
            f"Từ nay gửi cho {doi[0]['ten']}: {({'toan_quyen': 'gửi luôn, không hỏi', 'de_xuat': 'hỏi trước rồi mới gửi', 'doc': 'không gửi'})[m]}?",
            "mcp__zero__muc_gui",
            {"Người": " ".join(dict.fromkeys(x for x in (doi[0]["ten"], doi[0]["hien"]) if x)), "Ở": noi, "Mức mới": chu_nha.TEN_MUC[m]},
        )
        if not cho:
            return ly
    return "Đã đổi.\n" + ke(
        [dat(l.bo_nao, l.nguoi, d["ung"], d["khoa"], m, d["hien"] or d["ten"], d["ten"] if d["hien"] else "") for d in doi]
    )


# ---------- đường web ----------
@router.get("")
def _ds(ung: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    return danh_sach(b, n["ma"], ung)


@router.patch("")
def _dat(
    ung: str = can(),
    khoa: str = can(),
    muc: str = can(),
    hien: str | None = tuy(),
    ten: str | None = tuy(),
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    return dat(b, n, ung, khoa, muc, hien or "", ten or "")
