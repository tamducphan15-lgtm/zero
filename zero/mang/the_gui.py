"""Thẻ xin phép cho tin và thư gửi đi: người sửa được phần chữ ngay trên thẻ, và thứ gửi đi đúng là thứ đang hiện trên thẻ lúc bấm. Người nhận là một địa chỉ email thì sửa được, và bấm Gửi vẫn qua cổng với địa chỉ mới. Người nhận kiểu khác, số tiền, mã thì không sửa được ở đây.
Thẻ để quá hạn thì mở lại được, người vẫn phải đọc lại rồi mới bấm."""

import copy
import json
import re

from fastapi import APIRouter, Depends

from .. import dong_co, hoi_thoai, ket_noi, kho, khoa, luot, nhat_ky, phep, quyen
from ..duong import ai, bo
from ..loi import Loi
from . import nguoi_quen

router = APIRouter()
TRAN = 60_000  # chữ của tin, thư hiện trọn trên thẻ, không cắt như các thẻ khác
_GUI = re.compile(r"\b(?:send|reply|forward|gui|nhan tin|tra loi)\b|\b(?:post|create|add)\b.*\b(?:messages?|comments?|mail|email|sms)\b")
_NHAP = re.compile(r"\b(?:draft|nhap)\b")  # lưu nháp thì chưa gửi cho ai
_CHU = {
    "text",
    "message",
    "body",
    "content",
    "caption",
    "html",
    "message_text",
    "body_text",
    "body_html",
    "text_body",
    "html_body",
    "message_body",
    "noi_dung",
    "loi_nhan",
    "tin_nhan",
    "subject",
    "title",
    "tieu_de",
}
_BOC = {"payload", "data", "params", "email", "mail"}  # hãng bọc phần chữ trong một lớp nữa
_TIEN = {"amount", "price", "money", "total", "tien", "so_tien", "gia"}
_sua: dict[str, dict] = {}  # thẻ mà lượt còn đang đợi: tham số người vừa sửa
_ke: dict[str, list[str]] = {}  # lượt: bản vừa gửi khác bản model soạn, để nói lại cho nó


def _khoa(ten: str) -> str:
    return quyen.tach_tu(ten).replace(" ", "_")


def _duong(ts: dict, goc: tuple = ()):
    for k, v in ts.items():
        if isinstance(v, str) and v.strip() and _khoa(k) in _CHU:
            yield [*goc, k]
        elif isinstance(v, dict) and _khoa(k) in _CHU | _BOC:
            yield from _duong(v, (*goc, k))


def _lay(ts: dict, duong: list[str]):
    for k in duong:
        ts = ts[k]
    return ts


def o_chu(cong_cu: str, tham_so: dict) -> list[list[str]]:
    """Đường tới từng ô chữ sửa được của một lời gọi gửi tin, gửi thư. Trống là không phải việc gửi chữ cho ai."""
    ten, ts = ket_noi.mo_goi(cong_cu, tham_so)
    viec_ = quyen.tach_tu(ten.split("__", 2)[-1])
    if (
        not ten.startswith("mcp__")
        or ten.startswith("mcp__zero__")
        or not _GUI.search(viec_)
        or _NHAP.search(viec_)
        or any(_khoa(k) in _TIEN for k in ts)
    ):
        return []
    return list(_duong(ts))


def cho_trang(bo_nao: str, cong_cu: str, tham_so: dict, hien: dict) -> dict | None:
    """{qua: tên ứng dụng, o: các ô chữ sửa được, toi: các ô địa chỉ email sửa được}. `hien` là thứ thẻ bày ra: chỗ nào bị che hay cắt thì không cho sửa, vì sửa trên bản cắt là gửi thiếu."""
    that = ket_noi.mo_goi(cong_cu, tham_so)[1]
    o, toi = ([d for d in ds if _lay(hien, d) == _lay(that, d)] for ds in (o_chu(cong_cu, tham_so), phep.o_mot_email(that)))
    return {"qua": ket_noi.tra_cong_cu(bo_nao, ket_noi.mo_goi(cong_cu, tham_so)[0])[0], "o": o, "toi": toi} if o else None


def cua_the(bo_nao: str, t: dict) -> dict | None:
    """Như trên, cho một dòng ở bảng `the`."""
    return (
        cho_trang(bo_nao, t["cong_cu"], khoa.giai(t["du"]), json.loads(t["tham_so"]))
        if t["du"] and t["trang_thai"] in ("cho", "cho_muon")
        else None
    )


# ---------- người sửa rồi bấm Gửi ----------
def soan(bo_nao: str, t: dict, sua: list[dict]) -> dict | None:
    """Tham số mới theo đúng chữ đang hiện trên thẻ: [{o: đường, chu}]. Trống là không đổi gì. Chỉ các ô chữ của thẻ này mới được đổi."""
    du, duoc = copy.deepcopy(khoa.giai(t["du"])), cua_the(bo_nao, t)
    trong, doi = ket_noi.mo_goi(t["cong_cu"], du)[1], False
    for s in sua:
        if duoc and s.get("o") in duoc["toi"] and isinstance(s.get("chu"), str):
            _xet_noi_nhan(bo_nao, t["cua"], ket_noi.mo_goi(t["cong_cu"], du)[0], s["chu"])
        elif not duoc or s.get("o") not in duoc["o"] or not isinstance(s.get("chu"), str):
            raise Loi("Trên thẻ này chỉ sửa được lời gửi đi.", "Muốn đổi người nhận hay số tiền thì bấm Không rồi nhắn lại cho Zero.")
        if not s["chu"].strip():
            raise Loi("Lời gửi đi đang trống.", "Viết lại rồi bấm Gửi, hoặc bấm Không.")
        cha = _lay(trong, s["o"][:-1])
        if cha[s["o"][-1]] != s["chu"]:
            cha[s["o"][-1]], doi = s["chu"], True
    return du if doi else None


def _xet_noi_nhan(bo_nao: str, nguoi: str, cong_cu: str, dia_chi: str) -> None:
    """Địa chỉ người vừa gõ phải là đúng một email, và không phải người đang ở mức Chỉ đọc. Phần còn lại cổng xét khi bấm."""
    if not phep.DIA_CHI.fullmatch(dia_chi.strip()):
        raise Loi("Địa chỉ email chưa đúng.", "Gõ đúng một địa chỉ, như ten@congty.vn.")
    h, _ = ket_noi.tra_viec(bo_nao, cong_cu)
    if h and nguoi_quen.muc_cua(bo_nao, nguoi, h["ma"])(phep.khoa_noi(dia_chi, cong_cu.split("__")[1])) == "doc":
        raise Loi(f"{dia_chi.strip()} đang ở mức Chỉ đọc nên không gửi gì cho họ.", "Đổi mức của người này rồi bấm lại.", 403)


def ghi(bo_nao: str, nguoi: dict, t: dict, du: dict) -> None:
    """Thẻ vừa bấm nhận lời đã sửa. Bản Zero soạn lúc đầu nằm lại ở nhật ký."""
    hien = ket_noi.mo_goi(t["cong_cu"], du)[1]
    nhat_ky.ghi(
        bo_nao,
        f"{nguoi['ten']} sửa lời trước khi gửi",
        f"{t['nhan']}. Zero soạn: {t['tham_so']}. Đã gửi: {json.dumps(hien, ensure_ascii=False)}",
    )
    kho.sua(bo_nao, "the", t["ma"], du=khoa.ma_hoa(du), tham_so=json.dumps(hien, ensure_ascii=False))
    t |= {"du": khoa.ma_hoa(du), "tham_so": json.dumps(hien, ensure_ascii=False), "nguoi_sua": True}
    _sua[t["ma"]] = du


def nhan(l, goc, the: dict, tham_so: dict, buoc: str | None) -> None:
    """Lượt đang đợi vừa được bấm Gửi: lấy lời đã sửa vào chính `tham_so`, để thứ chạy đúng là thứ vừa hiện. `l` là lượt gọi công cụ, `goc` là lượt có thẻ."""
    du = _sua.pop(the["ma"], None)
    if du is None:
        return
    tham_so.clear()
    tham_so.update(du)
    hien = khoa.che(ket_noi.mo_goi(the["cong_cu"], du)[1], goc.bi_mat)
    goc.the[the["ma"]] = {**goc.the[the["ma"]], "tham_so": hien}
    da_sua(l, the["cong_cu"], du, buoc)


def da_sua(l, cong_cu: str, du: dict, buoc: str | None) -> None:
    """Ghi vào bước là người đã sửa, và nói cho model biết bản thật sự gửi đi."""
    if buoc in l.buoc:
        luot._doi_buoc(l, buoc, tham_so=luot._cat(ket_noi.mo_goi(cong_cu, du)[1], TRAN), nguoi_sua=True)
    that = ket_noi.mo_goi(cong_cu, du)[1]
    _ke.setdefault(l.ma, []).append(
        "\n".join([*(f"Gửi tới: {_lay(that, o)}" for o in phep.o_mot_email(that)), *(_lay(that, o) for o in o_chu(cong_cu, du))])
    )


def nhac_buoc(l) -> str:
    return "".join(
        f"[{l.nguoi['ten']} đã sửa lời ngay trên thẻ rồi mới bấm Gửi. Bản đã gửi đi là bản dưới đây, không phải bản bạn soạn; kể lại thì kể đúng bản này.\n{chu}]\n"
        for chu in _ke.pop(l.ma, [])
    )


def sau_luot(l, trang_thai: str) -> None:
    _ke.pop(l.ma, None)


# ---------- thẻ hết hạn ----------
@router.post("/api/the/{ma}/mo-lai")
def mo_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Thẻ không ai bấm kịp: hiện lại y như cũ, thêm 24 giờ. Chưa làm gì cho tới khi người đọc lại rồi bấm."""
    t = luot.the_cua(b, n["ma"], ma)
    if t["trang_thai"] != "het_han" and not (t["trang_thai"] == "cho_muon" and t["luc"] < luot.moc_the()):
        raise Loi("Thẻ này đã bấm rồi hoặc vẫn còn hạn.", "Tải lại trang để thấy đúng.", 409)
    if luot.the_cu(b, t):
        raise Loi("Thẻ này từ bản Zero trước nên không chạy lại được.", "Nhắn lại việc đó trong cuộc này.", 409)
    if not t["du"] or t["cong_cu"] == dong_co.THE_DOI_MODEL:
        raise Loi("Thẻ này không mở lại được.", "Nhắn Zero làm lại việc đó.", 409)
    if not kho.ghi(
        b,
        "UPDATE the SET trang_thai='cho_muon', da_chay=0, bam_luc=NULL, luc=? WHERE ma=? AND trang_thai=? AND luc=?",
        kho.bay_gio(),
        ma,
        t["trang_thai"],
        t["luc"],
    ):
        raise Loi("Thẻ này vừa được bấm ở nơi khác.", "Tải lại trang để thấy đúng.", 409)
    nhat_ky.ghi(b, "Mở lại thẻ hết hạn", t["nhan"])
    return hoi_thoai.the_ra(luot.the_cua(b, n["ma"], ma), b)
