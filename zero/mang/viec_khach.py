"""Bot khách ở bộ não chạy trên thư mục trợ lý: đọc nguồn và quy định của một việc, không đọc chuyên gia, Wiki, trí nhớ. Người dùng sửa bảng giá bằng Excel thì câu kế tiếp dùng giá mới."""
import contextlib
import hashlib
import os
import re
from itertools import groupby
from pathlib import Path

from .. import chu_nha, doc_vp, ghi_chu, kho, kiem_khach, tai_lieu
from ..loi import Loi
from . import mang_viec, tep, thu_muc, tri_nho

DA_DAY, TEN_DA_DAY = "dieu-da-day.md", "Điều đã dạy"  # điều người dạy ngay trong lúc trả lời khách, nằm ở `_du-lieu/` của việc


def cua(b: str, bot: dict) -> str:
    """Đường dẫn việc bot đang đọc, như `_du-an/ban-hang`. Trống là bot lập từ trước 30/12/2026, còn đọc chuyên gia, Wiki, trí nhớ."""
    return bot["dat"]["viec"]


def con_bot_cu(b: str) -> bool:
    return bool(kho.mot(b, "SELECT 1 FROM bk_bot WHERE xoa=0 AND ifnull(dat ->> '$.viec', '')=''"))


def cac(b: str) -> dict[str, str]:
    """Các việc chọn được: đường dẫn và tên."""
    goc = ghi_chu.goc_tep(b)
    return {d: t for d, t in mang_viec._ten_cho(goc).items() if thu_muc.goc_viec(d + "/x") == d}


def chon(b: str, viec: str) -> str:
    """Việc người vừa chọn. "moi" là việc Bán hàng, chưa có thì tạo."""
    ds = cac(b)
    if viec == "moi":
        return next((d for d, t in ds.items() if t.lower() == "bán hàng"), "") or mang_viec.tao("Bán hàng", "trả lời khách, báo giá, nhận đơn", thu_muc.nha(b), b)["duong"]
    if viec not in ds:
        raise Loi("Chọn một việc để bot đọc tài liệu và quy định ở đó.")
    return viec


def con(b: str, viec: str) -> bool:
    return (ghi_chu.goc_tep(b) / viec).is_dir()


def cac_tep(b: str, viec: str) -> dict[str, os.stat_result]:
    """Tệp ghi ở mục Nguồn của việc, rồi mọi tệp trong `_du-lieu/` của nó, kèm cỡ và giờ sửa. Tệp có dòng "Không dùng" thì thôi."""
    goc = ghi_chu.goc_tep(b)
    ghi, rieng = mang_viec._lay_so(goc, viec), {t.path[len(str(goc)) + 1:].replace(os.sep, "/"): t.stat() for t in kho.cac_tep(goc / viec / "_du-lieu") if not tep._AN.match(t.name)}
    thoi, ra = {d for x in ghi if x["khong"] for d in x["cac"]}, {}
    for d in dict.fromkeys([*(d for x in ghi if not x["khong"] for d in x["cac"]), *sorted(rieng)]):
        if d not in thoi and "/luu-tru/" not in d and os.path.splitext(d)[1].lower() in tai_lieu.CHU | tai_lieu.VAN_PHONG:
            with contextlib.suppress(OSError):  # vừa bị xoá
                ra[d] = rieng.get(d) or (goc / d).stat()
    return ra


def _moc(s: os.stat_result) -> tuple[int, int]:
    return s.st_mtime_ns, s.st_size


def dau(b: str, viec: str) -> str:
    """Dấu của mọi tệp nguồn và hai tệp quy định. Câu soạn sẵn nhớ dấu này: khác đi là câu đó có thể mang giá cũ."""
    goc, ra = ghi_chu.goc_tep(b), [(d, *_moc(s)) for d, s in cac_tep(b, viec).items()]
    for p in (goc / "QUY-DINH.md", goc / viec / "QUY-DINH.md"):
        with contextlib.suppress(OSError):
            ra.append((str(p), *_moc(p.stat())))
    return hashlib.md5(repr(ra).encode()).hexdigest()


# ---------- đọc bảng ----------
_KHACH, _TEN = re.compile(r"\b(?:khach|kh|ho ten|ho va ten|nguoi (?:mua|nhan|dat))\b"), re.compile(r"ten|name|full name")
_LIEN_LAC = re.compile(r"\b(?:dien thoai|sdt|dt|lien he|lien lac|di dong|so may|mobile|phone|tel|zalo|e ?mail|mail)\b")
_DIA_CHI = re.compile(r"\bdia chi\b|\bnoi giao\b")
_CUA_TIEM = re.compile(r"\b(?:chi nhanh|co so|cua hang|showroom|hotline|diem ban|tong dai)\b")
_GIA_VON = re.compile(r"\b(?:gia )?von\b|\bgia (?:nhap|mua|goc|si nhap|vao|ncc|nha cung cap)\b|\bcost\b|\bloi nhuan\b")
_EMAIL, _DI_DONG = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), re.compile(r"(?<!\d)(?:\+?84|0)[ .\-]?[35789](?:[ .\-]?\d){8}(?!\d)")


def _cua_nguoi(o: str) -> str:
    """Số di động hay email trong một ô, trống là không có. Excel hay nuốt số 0 đứng đầu: 903111222 vẫn là một số máy, 350000000 thì là tiền."""
    if m := _EMAIL.search(o) or _DI_DONG.search(o):
        return re.sub(r"\D", "", m[0])[-9:] or m[0].lower()
    return o if re.fullmatch(r"[35789]\d{8}", o) and not o.endswith("000") else ""


def _het_tieu(bang: list[list[str]]) -> int:
    """Mấy dòng đầu là tên bảng, tên cột: tới dòng đầu tiên có một ô chỉ là số. Ô đầu có khi là số thứ tự của dòng nên không tính."""
    return next((i for i, d in enumerate(bang) if any(re.fullmatch(r"[+\d][\d.,\s]+(?:đ|k|vnđ|vnd|đồng)?", x, re.I) for x in d[1:])), len(bang))


def _la_so_nguoi(bang: list[list[str]], tieu: list[str]) -> bool:
    """Danh sách khách hay nhân viên: tên cột nói vậy, hay một cột có từ ba số máy, email khác nhau. Bảng chi nhánh, hotline của chính tiệm thì không phải."""
    co = lambda mau: any(mau.search(x) for x in tieu)  # noqa: E731
    if co(_KHACH) and (co(_LIEN_LAC) or co(_DIA_CHI)) or any(_TEN.fullmatch(x) for x in tieu) and co(_LIEN_LAC) and not co(_CUA_TIEM):
        return True
    return not co(_CUA_TIEM) and any(len({x for d in bang if i < len(d) and (x := _cua_nguoi(d[i]))}) > 2 for i in range(max(map(len, bang))))


def _sach_bang(bang: list[list[str]]) -> list[list[str]]:
    """Bỏ cả bảng khi nó là danh sách người: số máy của khách này không được tới câu trả lời khách khác. Còn lại thì bỏ cột giá vốn, lãi, kẻo model đọc nhầm thành giá bán."""
    dau = bang[:max(1, _het_tieu(bang))]
    if _la_so_nguoi(bang, [kiem_khach.gon(x) for d in dau for x in d if len(x) < 40]):
        return []
    ra, kin = [], {i for d in dau for i, x in enumerate(d) if len(x) < 40 and _GIA_VON.search(kiem_khach.gon(x))}
    for o in bang:
        co = [i for i, x in enumerate(o) if x and not x.isdigit()]
        moi = {i for i in co if len(o[i]) < 40 and kiem_khach.NOI_BO.search(ghi_chu.nfc(o[i]))}
        if co and co[0] in moi:  # dòng "Tiền thuê | 12.000.000"
            continue
        kin |= moi
        ra.append([x for i, x in enumerate(o) if i not in kin])
    return ra


def _ngan(d: str) -> str:
    return "\t" if "\t" in d else "|" if d.count("|") > 1 else ""


def _cat(chu: str) -> list[str]:
    """Chữ của một tệp thành các đoạn bot được đọc. Bảng dài thì đoạn nào cũng mang theo dòng tên cột: đoạn giữa bảng đứng một mình vẫn biết số nào là giá."""
    ra = []
    for dau_, nhom in groupby(chu.split("\n"), _ngan):
        if not dau_:
            dong = list(nhom)
            if len({x for d in dong if not _CUA_TIEM.search(kiem_khach.gon(d)) and (x := _cua_nguoi(d))}) > 2:  # danh sách khách gõ bằng tay, mỗi dòng một người
                dong = [d for d in dong if _CUA_TIEM.search(kiem_khach.gon(d)) or not _cua_nguoi(d)]
            ra += ghi_chu.tach_doan("\n".join(dong))
            continue
        bang = _sach_bang([[x.strip() for x in d.split(dau_)] for d in nhom])
        dong, gom = [dau_.join(o) for o in bang], ""
        tieu = dong[i - 1] if 0 < (i := _het_tieu(bang)) < len(bang) else ""
        for d in dong:
            if gom and len(gom) + len(d) > 600:
                ra.append(gom)
                gom = tieu
            gom = f"{gom}\n{d}" if gom else d
        ra += [gom] if gom else []
    return [x for d in ra if (x := kiem_khach.cho_khach(d))]


TRAN_CHU = 300_000  # chữ của một tệp, chừng sáu nghìn dòng bảng giá. Dài hơn thì trang bot nói là đọc thiếu
_da_doc: dict[str, dict[str, tuple[tuple[int, int], list[dict], bool]]] = {}  # thư mục của việc → {đường dẫn: (mốc, các đoạn, có đọc thiếu không)}, đúng các tệp lần gom gần nhất


def _doc(p: Path, goc: Path) -> str:
    """Trọn chữ của tệp. Bảng tính thì mọi trang không ẩn, mọi dòng, không kèm lời nhắc của bộ đọc và công thức."""
    if p.suffix.lower() not in doc_vp.BANG:
        return tai_lieu._doc(p, goc)
    t, ra = doc_vp.Tep(p), []
    for trang, o in t.so.o.items():
        r, cuoi = 1, t.so.cuoi[trang] if o and not doc_vp._an(t, trang) else 0
        while r <= cuoi and sum(map(len, ra)) <= TRAN_CHU:
            dong, r = doc_vp.hang(t, trang, r, cuoi, TRAN_CHU)
            ra += dong[1:]
        ra.append("")  # bảng của trang sau là một bảng khác
    return "\n".join(ra)


def _gom(b: str, viec: str) -> dict[str, tuple[tuple[int, int], list[dict], bool]]:
    goc = ghi_chu.goc_tep(b)
    cu, moi = _da_doc.get(k := str(goc / viec), {}), {}
    for d, s in cac_tep(b, viec).items():
        if d in cu and cu[d][0] == _moc(s):
            moi[d] = cu[d]
        elif not kho.chua_tai_ve(s):
            with contextlib.suppress(Loi, OSError, ValueError, KeyError):  # tệp hỏng hay đang bị khoá: các tệp khác vẫn dùng được, câu sau thử lại
                chu, ten = _doc(goc / d, goc), ten_tep(d)
                moi[d] = _moc(s), [{"duong": d, "ten": ten, "goi_khac": [], "chu": x} for x in _cat(chu[:TRAN_CHU])], len(chu) > TRAN_CHU
    _da_doc[k] = moi
    return moi


def doan(b: str, viec: str) -> list[dict]:
    """Mọi đoạn chữ bot được đọc, đã bỏ chuyện trong nhà. Tệp chỉ đọc lại khi nó đổi."""
    return [x for _, ds, _ in _gom(b, viec).values() for x in ds][:tai_lieu.TRAN_DOAN]


def ten_tep(duong: str) -> str:
    return TEN_DA_DAY if duong.endswith(f"/{DA_DAY}") else Path(duong).stem


def ke_tep(b: str, viec: str) -> list[dict]:
    """Các tệp bot đọc, cho trang bot: {duong, ten, thieu, bang}. `thieu`: dài quá nên bot mới đọc phần đầu."""
    ra, dem = [], 0
    for d, (_, ds, thieu) in _gom(b, viec).items():
        dem += len(ds)
        ra += [{"duong": d, "ten": ten_tep(d), "thieu": thieu or dem > tai_lieu.TRAN_DOAN, "bang": Path(d).suffix.lower() in doc_vp.BANG}] if ds else []
    return ra


# ---------- điều đã dạy ----------
_DONG_DAY = re.compile(r"- Khách hỏi ([^:\n]+): ")
_CHUNG = set("thoi gian gia tien bao lau gio ngay cach loai size co so luong con hang chinh sach may giao doi tra nhan lam xong mau hoi khach muon can dat mua ban nhieu duoc".split())  # chữ của kiểu câu hỏi, không nói lên món nào


def tu_rieng(cau: str) -> set[str]:
    """Các chữ cho biết câu này hỏi về món gì, điều gì: "may đồ cưới bao lâu" là {do, cuoi}."""
    return {t for t in tri_nho._tu(cau) if len(t) > 1} - _CHUNG


def bo_day_khac_mon(chu: str, khach: str) -> str:
    """Bỏ điều đã dạy cho một món mà khách này không hề nhắc tới, trong khi khách cũng hỏi đúng kiểu câu đó: dạy "may đồ cưới bao lâu" thì khách hỏi may áo dài không được nghe thời gian may đồ cưới."""
    if "- Khách hỏi " not in chu:
        return chu
    hoi = tri_nho._tu(khach)

    def dung(d: str) -> bool:
        rieng = tu_rieng(m[1]) if (m := _DONG_DAY.search(d)) else set()
        return not rieng or bool(rieng & hoi) or not (tri_nho._tu(m[1]) & hoi)
    return "\n".join(d for d in chu.split("\n") if dung(d))


def quy_dinh(b: str, viec: str) -> str:
    """Các dòng quy định chung rồi của việc này. Khoá thì cổng giữ, model chỉ cần đọc lời."""
    ra, goc = [], ghi_chu.goc_tep(b)
    for p in (goc / "QUY-DINH.md", goc / viec / "QUY-DINH.md"):
        dong = thu_muc.doc(p).splitlines()
        ra += [chu_nha.KHOA.sub("", dong[i]).rstrip() for i in thu_muc.tach_nguon(dong)[0]]
    return "\n".join(ra)


def ghi_nguon(b: str, viec: str, nhan: str, duong: str) -> None:
    """Thêm một dòng vào mục Nguồn của việc. Đã có thì thôi."""
    p = ghi_chu.goc_tep(b) / viec / "QUY-DINH.md"
    with ghi_chu.khoa_ghi[b]:
        chu, ma = tep.doc_chu(p) if p.is_file() else (f"# {thu_muc.ten_mang(p.parent)}\n", "utf-8")
        if f"`{duong}`" in chu:
            return
        chu_nha.cua(thu_muc.nha(b)).chup("thêm nguồn cho bot khách")
        dong = chu.rstrip().splitlines()
        _, nguon, dau = thu_muc.tach_nguon(dong)
        if dau is None:
            dong += ["", "## Nguồn"]
            dau = len(dong) - 1
        dong.insert((nguon or [dau])[-1] + 1, f"- {nhan}: `{duong}`")
        p.write_bytes(tep.chu_ra_byte(("\r\n" if "\r\n" in chu else "\n").join(dong) + "\n", ma))


def doi_nguon(b: str, viec: str, cu: str, moi: str) -> None:
    """Thư mục `cu` nay là `moi`: đường dẫn trong mục Nguồn đi theo, kẻo dòng "Không dùng" trỏ vào chỗ trống và bảng giá cũ lại được đọc."""
    p = ghi_chu.goc_tep(b) / viec / "QUY-DINH.md"
    if p.is_file():
        tho = p.read_bytes()
        p.write_bytes(tho.replace(f"`{cu}/".encode(), f"`{moi}/".encode()))


def day(b: str, viec: str, y: str, dap: str) -> None:
    """Nhớ một điều người vừa dạy, mỗi điều một dòng kèm đúng câu khách hỏi. Dạy lại điều cũ thì thay dòng cũ, kẻo bot gặp hai câu trả lời."""
    if not con(b, viec):
        raise Loi("Không thấy việc mà bot đang đọc nữa nên chưa nhớ được.", "Mở trang của bot, bấm Sửa để chọn lại việc.", 409)
    p = ghi_chu.goc_tep(b) / viec / "_du-lieu" / DA_DAY
    y, dap = (" ".join(x.split()) for x in (y.replace(":", ","), dap))
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(thu_muc.nha(b)).chup("dạy bot khách một điều")
        chu, ma = tep.doc_chu(p) if p.is_file() else ("# Điều đã dạy lúc trả lời khách\n\n", "utf-8")
        cu = re.compile(rf"- (?:Khách hỏi )?{re.escape(y)}:", re.I)
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(tep.chu_ra_byte("\n".join([*(d for d in chu.splitlines() if not cu.match(d)), f"- Khách hỏi {y}: {dap}"]) + "\n", ma))
