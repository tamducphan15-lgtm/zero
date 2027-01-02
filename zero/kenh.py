"""Khuôn chung của mọi kênh khách nhắn tới. Mỗi kênh là một tệp `zero/mang/kenh_<tên>.py` khai `KENH = <lớp con của Kenh>()`; thêm kênh mới là thêm một tệp, hộp thư và bot không phải sửa."""

import re
import time
from dataclasses import dataclass, field
from datetime import datetime

import httpx

from . import goi_web, kho, khoa
from .loi import Loi

HAN = httpx.Timeout(30, connect=10)


@dataclass
class Den:
    """Một tin vừa tới. `cuoc` là mã cuộc chat ở phía kênh, `ngoai` là mã tin ở phía kênh, dùng để không ghi hai lần."""

    cuoc: str
    ngoai: str
    chu: str = ""
    ten: str = ""
    vai: str = "khach"  # khach | nguoi: nhân viên trả lời thẳng trong ứng dụng của kênh
    kieu: str = "rieng"  # rieng | binh_luan
    anh: list[str] = field(default_factory=list)  # mã hay địa chỉ ảnh, `Kenh.tai` tải về
    bai: str = ""  # bài đăng mà bình luận này nằm dưới
    toi: str = ""  # tài khoản nhận tin, khi một địa chỉ nhận cho nhiều tài khoản
    luc: float = 0


class KhoaHong(Loi):
    """Hãng không nhận mã của kênh nữa: hết hạn, bị thu hồi, hay chủ tiệm gỡ quyền giữa chừng. Kênh hiện là hỏng tới khi cấp quyền lại, dù tin khách vẫn còn về."""


def hen(luc: datetime) -> str:
    """Một mốc giờ, nói như người: 21:05 hôm nay, 9:00 ngày 2/1."""
    return f"{luc.hour}:{luc:%M} " + ("hôm nay" if luc.date() == datetime.now().date() else f"ngày {luc.day}/{luc.month}")


class Noi:
    """Một tài khoản đã nối của một kênh: chìa khoá, chỗ đọc dở, và cách ghi lại hai thứ đó."""

    def __init__(self, bo_nao: str, h: dict):
        self.bo_nao, self.ma, self.ngoai, self.ten = bo_nao, h["ma"], h["ngoai"], h["ten"]
        self.bi_mat, self.phien = khoa.giai(h["bi_mat"]), None

    def luu_khoa(self, **moi) -> None:
        self.bi_mat |= moi
        kho.sua(self.bo_nao, "kh_kenh", self.ma, bi_mat=khoa.ma_hoa(self.bi_mat))


class Kenh:
    ma = ten = ""
    nhan = "hoi"  # hoi: Zero tự hỏi máy chủ của kênh. goi: kênh gọi vào địa chỉ nhận tin, nên Zero phải mở ra ngoài
    o: list[tuple[str, str, str]] = []  # (tên ô, nhãn, lời chỉ), các ô phải điền lúc nối
    tuy_o: set[str] = set()  # ô được để trống
    hien: set[str] = set()  # ô không phải bí mật: hiện chữ lúc gõ, và điền sẵn khi sửa
    cac_buoc: list[str] = []  # cách lấy các thứ phải điền, mỗi dòng một việc
    buoc_sau: list[str] = []  # việc phải làm ở trang của hãng sau khi nối, mỗi dòng một việc
    nang = ""  # nói trước khi nối mất công, để chủ tiệm biết nên tự làm hay nhờ người
    rui_ro = ""  # điều phải nói trước khi nối
    dan_dia_chi = ""  # dán địa chỉ nhận tin vào đâu
    tran = 2000  # số chữ nhiều nhất của một tin
    anh = True  # gửi ảnh được không
    het_han = 0  # giờ được trả lời tự do kể từ tin cuối của khách, 0 là không giới hạn
    hinh = ""  # tên logo trong bộ cất sẵn ở zero/logo
    de, phut, phi = "Dễ", 3, "miễn phí"  # để chọn kênh: khó dễ, mất chừng mấy phút, tốn gì
    can: list[str] = []  # phải có sẵn gì mới nối được
    dang_nhap = ""  # hãng cho cấp quyền bằng nút: meta | zalo, xem mang/noi_kenh.py
    ngung = False  # đã ngừng: không nối mới, chỉ còn để đọc cuộc cũ, xem mang/kenh_ngung.py
    tu_khai = False  # Zero tự khai được địa chỉ nhận tin với hãng, qua `sau_khi_noi`

    async def kiem(self, bi_mat: dict) -> dict:
        """Gọi thử bằng khoá vừa điền. Trả {ngoai, ten} và có thể kèm `bi_mat` đã đổi; hỏng thì ném Loi nói rõ vì sao."""
        raise NotImplementedError

    async def song(self, n: Noi, nhan) -> None:
        """Vòng nghe của kênh kiểu `hoi`, chạy tới khi bị huỷ. Có tin thì `await nhan(den)`."""

    def doc(self, n: Noi, dau, tho: bytes) -> list[Den]:
        """Kênh kiểu `goi`: thân lời gọi thành các tin. Chữ ký sai thì ném Loi 401."""
        return []

    async def sau_khi_noi(self, n: Noi, dia_chi: str) -> None:
        """Việc làm thêm khi vừa nối, như đăng ký nhận tin. `dia_chi` trống là Zero chưa mở ra ngoài. Gọi lại bao nhiêu lần cũng ra một kết quả."""

    async def soat(self, n: Noi, h: dict, dia_chi: str) -> list[dict]:
        """Bảng kiểm: từng điều phải đúng để kênh chạy, xem `muc`. `h` là dòng của kênh trong sổ."""
        return [await thu("Mã còn dùng được", self.kiem(n.bi_mat))] if self.nhan == "hoi" and self.o else []

    def luat(self, c: dict, cuoi: datetime) -> str:
        """Luật của hãng cho đúng cuộc này, nói lúc người đang soạn. `cuoi`: lúc khách nhắn hay bình luận lần cuối."""
        return ""

    async def gui_chu(self, n: Noi, cuoc: str, chu: str) -> str:
        """Gửi một tin chữ, trả mã tin ở phía kênh."""
        raise NotImplementedError

    async def gui_anh(self, n: Noi, cuoc: str, ten: str, du: bytes) -> str:
        raise Loi(f"{self.ten} không nhận ảnh từ Zero.")

    async def ten_khach(self, n: Noi, cuoc: str) -> str:
        """Tên khách, khi tin tới không kèm tên. Trống là kênh không cho biết."""
        return ""

    async def tai(self, n: Noi, anh: str) -> bytes:
        return await tai(anh)


def muc(ten: str, dat: bool | None, sua: str = "") -> dict:
    """Một dòng của bảng kiểm. `dat`: True là được, False là phải sửa, None là không xem được hay chỉ nên biết. `sua`: phải làm gì."""
    return {"ten": ten, "dat": dat, "sua": "" if dat else sua}


async def thu(ten: str, viec) -> dict:
    """Một dòng của bảng kiểm từ một lời gọi: chạy được là đạt, hỏng thì mang lý do."""
    try:
        await viec
        return muc(ten, True)
    except Loi as e:
        return muc(ten, None if e.loai == "mang" else False, " ".join(filter(None, (e.loi, e.cach_sua))))


async def goi(cach: str, url: str, **kw) -> tuple[int, dict]:
    """Một lời gọi tới máy chủ của kênh: (mã trả lời, thân JSON). Lỗi ném ra không mang địa chỉ, vì địa chỉ có khi chứa khoá."""
    try:
        async with goi_web.khach(timeout=kw.pop("timeout", HAN)) as may:
            tra = await may.request(cach, url, **kw)
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        chua_toi = isinstance(e, (httpx.ConnectError, httpx.ConnectTimeout))
        raise Loi(
            f"Không tới được máy chủ của kênh ({type(e).__name__})." + ("" if chua_toi else " Tin có thể đã tới khách rồi."),
            "Kiểm tra mạng của máy." if chua_toi else "Xem trong ứng dụng của kênh rồi hãy gửi lại.",
            503,
            "mang",
        ) from None
    try:
        than = tra.json()
    except ValueError:
        than = {}
    return tra.status_code, than if isinstance(than, dict) else {"data": than}


async def tai(url: str, tran: int = 20 * 1024 * 1024, dau: dict | None = None) -> bytes:
    if not url.startswith(("http://", "https://")):
        raise Loi("Ảnh này không có địa chỉ để tải.")
    try:
        async with goi_web.khach(timeout=60, follow_redirects=True) as may, may.stream("GET", url, headers=dau) as t:
            du = b""
            async for khuc in t.aiter_bytes():
                du += khuc
                if len(du) > tran:
                    raise Loi("Ảnh lớn quá 20 MB.")
            if t.status_code != 200 or not du:
                raise Loi(f"Máy chủ của kênh không đưa ảnh ({t.status_code}).")
            return du
    except (httpx.HTTPError, httpx.InvalidURL) as e:
        raise Loi(f"Không tải được ảnh ({type(e).__name__}).", loai="mang") from None


def tron(chu: str) -> str:
    """Bỏ dấu Markdown: khách chỉ thấy chữ trơn."""
    chu = re.sub(r"!?\[([^\]\n]*)\]\((\S+?)\)", lambda m: m[1] if m[1] == m[2] or not m[2].startswith("http") else f"{m[1]}: {m[2]}", chu)
    chu = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", r"\2", re.sub(r"^\s{0,3}#{1,6}\s+", "", chu, flags=re.M), flags=re.S)
    return re.sub(r"^(\s*)[*•]\s+", r"\1- ", chu, flags=re.M).replace("\u2014", "-").replace("\u2013", "-").strip()


def chia(chu: str, tran: int) -> list[str]:
    """Cắt tin dài ở chỗ xuống dòng, không có thì hết câu, rồi khoảng trắng."""
    ra, chu = [], chu.strip()
    while len(chu) > tran:
        cho = next((i for d in ("\n", ". ", " ") if (i := chu.rfind(d, tran // 3, tran)) > 0), tran - 1) + 1
        ra.append(chu[:cho].strip())
        chu = chu[cho:].strip()
    return [*ra, chu] if chu else ra


def giay(v) -> float:
    """Giờ của kênh, giây hay mili giây, thành giây. Không đọc được thì là bây giờ."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return time.time()
    return v / 1000 if v > 1e11 else v if v > 1e9 else time.time()
