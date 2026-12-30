"""Chỗ Zero gọi vào lớp canh. Lượt chạy trong thư mục trợ lý (`l.nha`) thì canh là `canh.py` của thư mục đó, qua `chu_nha`. Còn theo cách cũ thì mỗi bộ não một phần canh ở `harness/`."""
import asyncio
import threading
from pathlib import Path, PurePosixPath

from harness import canh
from harness.chu import nguoi_nhan  # noqa: F401, để nơi gọi khỏi biết bên trong harness có gì

from . import chu_nha, giu_nha, kho, nhat_ky
from .loi import Loi


def cua(l) -> "canh.Canh | chu_nha.ChuNha":
    return chu_nha.cua(l.nha) if l.nha else canh.cua(kho.goc / "bo_nao" / l.bo_nao / "canh")


def them(l) -> dict:
    """Điều chỉ lớp canh của thư mục trợ lý cần: ai nhờ, có phải phần việc giao riêng không, lần chạy nào của việc hẹn giờ."""
    return {"ai": l.goc.nguoi["ten"], "phu": "" if l is l.goc else l.ma, "lan": l.goc.lan or ""} if l.nha else {"ai": l.goc.nguoi["ma"]}


def phien(l) -> str:
    """Một cuộc trò chuyện là một phiên. Phần việc giao xuống tính vào cuộc đã giao nó."""
    return l.goc.hoi_thoai or l.goc.ma


O_BIET = "nen_biet_truoc_khi_gui"  # ô thêm vào mọi việc gửi, đổi ở ứng dụng. Model điền, người đọc trên thẻ, ứng dụng không bao giờ nhận
KHUON_BIET = {"type": "array", "maxItems": 3, "items": {"type": "string"}, "description": "Không gửi đi, chỉ hiện cho người dùng đọc TRƯỚC khi bấm. Mỗi điều một câu ngắn, chỉ khi có điều thật mà biết rồi họ có thể đổi ý: "
              "người nhận đang nợ quá hạn, số hay giá chưa chắc, thiếu VAT, thiếu hạn dùng, lời hứa về tiền chưa có giới hạn. Biết điều đó thì ghi ở đây, đừng đợi gửi xong mới nói. Không có thì bỏ trống."}


def tach_biet(ts: dict) -> tuple[dict, list[str]]:
    """Tham số thật của ứng dụng, và những điều nên biết trước khi gửi."""
    if O_BIET not in ts:
        return ts, []
    x = ts[O_BIET]
    return {k: v for k, v in ts.items() if k != O_BIET}, [" ".join(str(y).split()) for y in (x if isinstance(x, list) else [x]) if str(y).strip()][:3]


def quy_dinh(l) -> list[str]:
    """Quy định ở trang Quy định áp cho lượt này, mỗi điều một dòng, kèm khoá để cổng giữ được bằng máy. Quy định trong thư mục trợ lý thì lớp canh ở đó tự đọc."""
    from . import hoc  # hoc cần luot, luot cần quyen, quyen cần tệp này
    return hoc.quy_dinh(l.bo_nao, "" if l.chung else l.nguoi["ma"], l.rieng)


def tim_tep(bo_nao: str, chu: str) -> str:
    """Tên tệp mới nhất trong thư mục làm việc có đúng chữ này."""
    from .mang import tep  # mảng nạp sau
    return PurePosixPath(ds[0]["duong"]).name if (ds := tep.co_chu(bo_nao, chu)) else ""


CANH = "[Lớp canh của Zero, không phải lời người dùng]"


def mo_luot(l, cau: str) -> str:
    """Đầu một lượt có người nhờ: ghi sổ, trả về điều model cần biết thêm. Phòng nhiều người thì không kể sổ của riêng ai."""
    if l.nha:
        from .mang import thu_muc  # mảng nạp sau
        thu_muc.giu(l.nha.name)
        if l.lan:  # sổ và trang Đã gửi kể theo tên việc, lời giao dài do Zero viết chỉ để cổng biết địa chỉ nào là người dùng đưa
            from . import theo_lich
            cau = f'Việc hẹn giờ "{theo_lich.cua_lan(l.bo_nao, l.lan)["ten"]}": {cau}'
    l.vua_mo_phien = bool(l.nha) and not cua(l).da_mo(phien(l))
    try:
        chu = cua(l).mo_luot(phien(l), cau, quy_dinh(l), "" if l.chung else l.nguoi["ten"] if l.nha else l.nguoi["ma"])
    except Loi:
        chu = chu_nha.HONG[0].upper() + chu_nha.HONG[1:]
    return f"{CANH}\n{chu}\n\n" if chu else ""


def dau_phien(l) -> str:
    """Phần đầu phiên cho máy phải nghe kể lại cuộc này. Trống là `mo_luot` của chính câu này vừa kể rồi."""
    if not l.nha or not l.hoi or l.goc is not l or l.thu or l.vua_mo_phien:
        return ""
    try:
        return f"{CANH}\n{cua(l).mo_phien(phien(l), ke_lai=True)}\n\n"
    except Loi:
        return f"{CANH}\n{chu_nha.HONG[0].upper()}{chu_nha.HONG[1:]}\n\n"


def khep(l, tra_loi: str, lan_hai: bool) -> str:
    """Lượt viết xong: báo lớp canh, kèm các thẻ còn chờ bấm. Trả về lý do phải viết tiếp, trống là được. Mỗi lượt chỉ báo xong một lần."""
    if l.da_khep:
        return ""
    if not l.nha:
        if lan_hai:
            cua(l).dong_luot(phien(l), tra_loi)
        return ""
    ly = cua(l).dong_luot(phien(l), tra_loi, [l.the_canh[m] for m, t in l.the.items() if t["trang_thai"] == "cho_muon" and l.the_canh.get(m)], lan_hai)
    l.da_khep = not ly
    if l.da_khep:
        threading.Thread(target=_sau_luot, args=(l.nha,), daemon=True).start()  # lần chép kho đầu tiên của một thư mục lớn mất vài giây
    return ly


def _sau_luot(nha) -> None:
    from .mang import thu_muc
    giu_nha.chep(nha)
    try:
        thu_muc.bao_mat(nha.name)
    except Exception:
        nhat_ky.log.exception("Chưa xem được tệp nào vừa mất")


async def tu_choi_muon(nha, the: dict) -> None:
    """Thẻ bị bấm Không sau khi lượt đã hết."""
    if the["canh"]:
        await asyncio.to_thread(chu_nha.cua(nha).tu_choi, the["canh"], the["hoi_thoai"])


def xem_so(l, tu_khoa: str) -> str:
    if l.nha:
        return cua(l).xem_so(tu_khoa)
    if l.chung:
        return "Phòng này có nhiều người nên không tra sổ riêng của ai."
    ds = cua(l).so.ke_viec(tu_khoa, l.nguoi["ma"])
    return "\n".join("- " + d for d in ds[-20:]) + ("\n(cũ trước, mới ở cuối)" if len(ds) > 1 else "") if ds else "Sổ không ghi việc gửi hay ghi ra ngoài nào khớp. Nói đúng như vậy, đừng đoán là đã gửi."


def da_gui(l) -> bool:
    """Sổ có ghi lần nào người này gửi hay ghi ra ngoài mà máy chủ đã trả lời không."""
    return cua(l).da_gui() if l.nha else any(v["o"] == "tra" and v.get("ai", "") == l.goc.nguoi["ma"] for v in cua(l).so.viec().values())


def pham_voi_khach(bo_nao: str, chu: str) -> list[str]:
    """Vì sao đoạn chữ này không được tự gửi cho khách: phạm quy định có khoá của bộ não, hay có thông tin nhạy cảm. Trống là được."""
    from . import hoc
    from .mang import thu_muc
    cam, kin = canh.phep.nhay_cam(chu)
    nha = thu_muc.cua_bo_nao(bo_nao)  # cùng các tệp quy định mà cổng của thư mục trợ lý sẽ đọc lúc bấm Gửi
    quy_dinh = [thu_muc.doc(Path(t.path)) for t in kho.cac_tep(nha / "cong-viec") if t.name.upper() == "QUY-DINH.MD"] if nha else hoc.quy_dinh(bo_nao, "")
    return [*(f"phạm quy định: {d}" for d in canh.phep.pham(chu, quy_dinh)), *(f"có {x}" for x in [*cam, *kin])]
