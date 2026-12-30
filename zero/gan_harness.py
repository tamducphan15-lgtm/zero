"""Chỗ Zero gọi vào lớp canh: `canh.py` trong thư mục trợ lý của người đang nhờ, qua `chu_nha`."""
import asyncio
import threading
from pathlib import Path, PurePosixPath

from harness import chu as phep
from harness.chu import nguoi_nhan  # noqa: F401, để nơi gọi khỏi biết bên trong harness có gì

from . import chu_nha, giu_nha, kho, nhat_ky
from .loi import Loi


def cua(l) -> "chu_nha.ChuNha":
    return chu_nha.cua(l.nha)


def them(l) -> dict:
    """Ai nhờ, có phải phần việc giao riêng không, lần chạy nào của việc hẹn giờ."""
    return {"ai": l.goc.nguoi["ten"], "phu": "" if l is l.goc else l.ma, "lan": l.goc.lan or ""}


def phien(l) -> str:
    """Một cuộc trò chuyện là một phiên. Phần việc giao xuống tính vào cuộc đã giao nó."""
    return l.goc.hoi_thoai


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
    return hoc.quy_dinh(l.bo_nao, l.nguoi["ma"])


def tim_tep(bo_nao: str, chu: str) -> str:
    """Tên tệp mới nhất trong thư mục làm việc có đúng chữ này."""
    from .mang import tep  # mảng nạp sau
    return PurePosixPath(ds[0]["duong"]).name if (ds := tep.co_chu(bo_nao, chu)) else ""


CANH = "[Lớp canh của Zero, không phải lời người dùng]"


def mo_luot(l, cau: str) -> str:
    """Đầu một lượt có người nhờ: ghi sổ, trả về điều model cần biết thêm."""
    from .mang import thu_muc  # mảng nạp sau
    thu_muc.giu(l.bo_nao)
    if l.lan:  # sổ và trang Đã gửi kể theo tên việc, lời giao dài do Zero viết chỉ để cổng biết địa chỉ nào là người dùng đưa
        from . import theo_lich
        cau = f'Việc hẹn giờ "{theo_lich.cua_lan(l.bo_nao, l.lan)["ten"]}": {cau}'
    l.vua_mo_phien = not cua(l).da_mo(phien(l))
    try:
        chu = cua(l).mo_luot(phien(l), cau, quy_dinh(l), l.nguoi["ten"])
    except Loi:
        chu = chu_nha.HONG[0].upper() + chu_nha.HONG[1:]
    return f"{CANH}\n{chu}\n\n" if chu else ""


def dau_phien(l) -> str:
    """Phần đầu phiên cho máy phải nghe kể lại cuộc này. Trống là `mo_luot` của chính câu này vừa kể rồi."""
    if l.goc is not l or l.vua_mo_phien:
        return ""
    try:
        return f"{CANH}\n{cua(l).mo_phien(phien(l), ke_lai=True)}\n\n"
    except Loi:
        return f"{CANH}\n{chu_nha.HONG[0].upper()}{chu_nha.HONG[1:]}\n\n"


def khep(l, tra_loi: str, lan_hai: bool) -> str:
    """Lượt viết xong: báo lớp canh, kèm các thẻ còn chờ bấm. Trả về lý do phải viết tiếp, trống là được. Mỗi lượt chỉ báo xong một lần."""
    if l.da_khep:
        return ""
    ly = cua(l).dong_luot(phien(l), tra_loi, [l.the_canh[m] for m, t in l.the.items() if t["trang_thai"] == "cho_muon" and l.the_canh.get(m)], lan_hai)
    l.da_khep = not ly
    if l.da_khep:
        threading.Thread(target=_sau_luot, args=(l,), daemon=True).start()  # lần chép kho đầu tiên của một thư mục lớn mất vài giây
    return ly


def _sau_luot(l) -> None:
    from .mang import thu_muc
    giu_nha.chep(l.nha)
    try:
        thu_muc.bao_mat(l.bo_nao)
    except Exception:
        nhat_ky.log.exception("Chưa xem được tệp nào vừa mất")


async def tu_choi_muon(nha, the: dict) -> None:
    """Thẻ bị bấm Không sau khi lượt đã hết."""
    if the["canh"]:
        await asyncio.to_thread(chu_nha.cua(nha).tu_choi, the["canh"], the["hoi_thoai"])


def xem_so(l, tu_khoa: str) -> str:
    return cua(l).xem_so(tu_khoa)


def da_gui(l) -> bool:
    """Sổ có ghi lần nào người này gửi hay ghi ra ngoài mà máy chủ đã trả lời không."""
    return cua(l).da_gui()


def pham_voi_khach(bo_nao: str, chu: str) -> list[str]:
    """Vì sao đoạn chữ này không được tự gửi cho khách: phạm quy định có khoá của bộ não, hay có thông tin nhạy cảm. Trống là được."""
    from . import hoc
    from .mang import thu_muc
    cam, kin = phep.nhay_cam(chu)
    nha = thu_muc.nha(bo_nao)  # cùng các tệp quy định mà cổng của thư mục trợ lý sẽ đọc lúc bấm Gửi
    quy_dinh = [*(thu_muc.doc(Path(t.path)) for t in kho.cac_tep(nha / "cong-viec") if t.name.upper() == "QUY-DINH.MD"), *hoc.quy_dinh(bo_nao, "")]  # kèm các điều đã dặn từ trước
    return [*(f"phạm quy định: {d}" for d in phep.pham(chu, quy_dinh)), *(f"có {x}" for x in [*cam, *kin])]
