"""Chỗ Zero gọi vào hệ harness. Mỗi bộ não một phần canh, sổ nằm cạnh dữ liệu của bộ não đó, ngoài thư mục làm việc."""
from pathlib import PurePosixPath

from harness import canh
from harness.chu import nguoi_nhan  # noqa: F401, để nơi gọi khỏi biết bên trong harness có gì

from . import kho


def cua(bo_nao: str) -> canh.Canh:
    return canh.cua(kho.goc / "bo_nao" / bo_nao / "canh")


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
    """Quy định áp cho lượt này, mỗi điều một dòng, kèm khoá để cổng giữ được bằng máy."""
    from . import hoc  # hoc cần luot, luot cần quyen, quyen cần tệp này
    return hoc.quy_dinh(l.bo_nao, "" if l.chung else l.nguoi["ma"], l.rieng)


def tim_tep(bo_nao: str, chu: str) -> str:
    """Tên tệp mới nhất trong thư mục làm việc có đúng chữ này."""
    from .mang import tep  # mảng nạp sau
    return PurePosixPath(ds[0]["duong"]).name if (ds := tep.co_chu(bo_nao, chu)) else ""


def mo_luot(l, cau: str) -> str:
    """Đầu một lượt có người nhờ: ghi sổ, trả về điều model cần biết thêm. Phòng nhiều người thì không kể sổ của riêng ai."""
    chu = cua(l.bo_nao).mo_luot(phien(l), cau, quy_dinh(l), "" if l.chung else l.nguoi["ma"])
    return f"[Lớp canh của Zero, không phải lời người dùng]\n{chu}\n\n" if chu else ""


def xem_so(l, tu_khoa: str) -> str:
    if l.chung:
        return "Phòng này có nhiều người nên không tra sổ riêng của ai."
    ds = cua(l.bo_nao).so.ke_viec(tu_khoa, l.nguoi["ma"])
    return "\n".join("- " + d for d in ds[-20:]) + ("\n(cũ trước, mới ở cuối)" if len(ds) > 1 else "") if ds else "Sổ không ghi việc gửi hay ghi ra ngoài nào khớp. Nói đúng như vậy, đừng đoán là đã gửi."


def da_gui(l) -> bool:
    """Sổ có ghi lần nào người này gửi hay ghi ra ngoài mà máy chủ đã trả lời không."""
    return any(v["o"] == "tra" and v.get("ai", "") == l.goc.nguoi["ma"] for v in cua(l.bo_nao).so.viec().values())


def pham_voi_khach(bo_nao: str, chu: str) -> list[str]:
    """Vì sao đoạn chữ này không được tự gửi cho khách: phạm quy định có khoá của bộ não, hay có thông tin nhạy cảm. Trống là được."""
    from . import hoc
    cam, kin = canh.phep.nhay_cam(chu)
    return [*(f"phạm quy định: {d}" for d in canh.phep.pham(chu, hoc.quy_dinh(bo_nao, ""))), *(f"có {x}" for x in [*cam, *kin])]
