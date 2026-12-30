"""Bot khách ở bộ não chạy trên thư mục trợ lý: đọc nguồn và quy định của một việc, không đọc chuyên gia, Wiki, trí nhớ. Người dùng sửa bảng giá bằng Excel thì câu kế tiếp dùng giá mới."""
from functools import lru_cache
from pathlib import Path

from .. import chu_nha, ghi_chu, kho, kiem_khach, tai_lieu
from ..loi import Loi
from . import mang_viec, tep, thu_muc

DA_DAY = "dieu-da-day.md"  # điều người dạy ngay trong lúc trả lời khách, nằm ở `_du-lieu/` của việc


def cua(b: str, bot: dict) -> str:
    """Đường dẫn việc bot đang đọc, như `_du-an/ban-hang`. Trống là bộ não hay bot này còn theo cách cũ."""
    return bot["dat"]["viec"] if thu_muc.cua_bo_nao(b) else ""


def cac(b: str) -> dict[str, str]:
    """Các việc chọn được: đường dẫn và tên."""
    goc = ghi_chu.goc_tep(b)
    return {d: t for d, t in mang_viec._ten_cho(goc).items() if thu_muc.goc_viec(d + "/x") == d}


def chon(b: str, viec: str) -> str:
    """Việc người vừa chọn. "moi" là việc Bán hàng, chưa có thì tạo."""
    ds = cac(b)
    if viec == "moi":
        return next((d for d, t in ds.items() if t.lower() == "bán hàng"), "") or mang_viec.tao("Bán hàng", "trả lời khách, báo giá, nhận đơn", thu_muc.cua_bo_nao(b), b)["duong"]
    if viec not in ds:
        raise Loi("Chọn một việc để bot đọc tài liệu và quy định ở đó.")
    return viec


def cac_tep(b: str, viec: str) -> dict[str, Path]:
    """Tệp ghi ở mục Nguồn của việc, rồi mọi tệp trong `_du-lieu/` của nó. Tệp có dòng "Không dùng" thì thôi."""
    goc = ghi_chu.goc_tep(b)
    ghi = mang_viec._lay_so(goc, viec)
    thoi = {d for x in ghi if x["khong"] for d in x["cac"]}
    rieng = sorted(Path(t.path).relative_to(goc).as_posix() for t in kho.cac_tep(goc / viec / "_du-lieu") if not tep._AN.match(t.name))
    ds = dict.fromkeys([*(d for x in ghi if not x["khong"] for d in x["cac"]), *rieng])
    return {d: goc / d for d in ds if d not in thoi and "/luu-tru/" not in d and Path(d).suffix.lower() in tai_lieu.CHU | tai_lieu.VAN_PHONG}


def _bo_kin(chu: str) -> str:
    """Bảng của tiệm hay có cột giá vốn, lãi: bỏ cả cột, kẻo model đọc nhầm thành giá bán."""
    ra, kin = [], set()
    for d in chu.split("\n"):
        dau = "\t" if "\t" in d else "|" if d.count("|") > 1 else ""
        if not dau:
            kin = set()
            ra.append(d)
            continue
        o = d.split(dau)
        co = [i for i, x in enumerate(o) if x.strip() and not x.strip().isdigit()]
        moi = {i for i in co if len(o[i]) < 40 and kiem_khach.NOI_BO.search(ghi_chu.nfc(o[i]))}
        if co and co[0] in moi:  # dòng "Tiền thuê | 12.000.000"
            continue
        kin |= moi
        ra.append(dau.join(x for i, x in enumerate(o) if i not in kin))
    return "\n".join(ra)


@lru_cache(300)
def _doan(p: Path, goc: Path, _moc: str) -> tuple[str, ...]:
    return tuple(filter(None, (kiem_khach.cho_khach(d) for d in ghi_chu.tach_doan(_bo_kin(tai_lieu._doc(p, goc))))))


def doan(b: str, viec: str) -> list[dict]:
    """Mọi đoạn chữ bot được đọc, đã bỏ chuyện trong nhà. Tệp chỉ đọc lại khi nó đổi."""
    ra, goc = [], ghi_chu.goc_tep(b)
    for d, p in cac_tep(b, viec).items():
        try:
            if not kho.chua_tai_ve(p.stat()):
                ra += [{"duong": d, "ten": p.stem, "goi_khac": [], "chu": x} for x in _doan(p, goc, tep.moc(p))]
        except (Loi, OSError, ValueError, KeyError):  # tệp hỏng hay đang bị khoá: các tệp khác vẫn dùng được, câu sau thử lại
            continue
    return ra[:tai_lieu.TRAN_DOAN]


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
        chu_nha.cua(thu_muc.cua_bo_nao(b)).chup("thêm nguồn cho bot khách")
        dong = chu.rstrip().splitlines()
        _, nguon, dau = thu_muc.tach_nguon(dong)
        if dau is None:
            dong += ["", "## Nguồn"]
            dau = len(dong) - 1
        dong.insert((nguon or [dau])[-1] + 1, f"- {nhan}: `{duong}`")
        p.write_bytes(tep.chu_ra_byte(("\r\n" if "\r\n" in chu else "\n").join(dong) + "\n", ma))


def day(b: str, viec: str, y: str, dap: str) -> None:
    """Nhớ một điều người vừa dạy, mỗi điều một dòng. Dạy lại điều cũ thì thay dòng cũ, kẻo bot gặp hai câu trả lời."""
    p = ghi_chu.goc_tep(b) / viec / "_du-lieu" / DA_DAY
    y, dap = (" ".join(x.split()) for x in (y, dap))
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(thu_muc.cua_bo_nao(b)).chup("dạy bot khách một điều")
        chu, ma = tep.doc_chu(p) if p.is_file() else ("# Điều đã dạy lúc trả lời khách\n\n", "utf-8")
        dong = [d for d in chu.splitlines() if not d.lower().startswith(f"- {y}:".lower())]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(tep.chu_ra_byte("\n".join([*dong, f"- {y}: {dap}"]) + "\n", ma))
