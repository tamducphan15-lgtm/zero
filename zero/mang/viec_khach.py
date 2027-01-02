"""Tệp mà lượt trả lời khách được mở: nguồn của một việc trong thư mục trợ lý, trừ tệp còn cột giống giá vốn hay danh sách người. Người dùng sửa bảng giá bằng Excel thì câu kế tiếp dùng giá mới."""

import contextlib
import hashlib
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from .. import chu_nha, cot_kin, doc_vp, ghi_chu, kho, kiem_khach
from ..loi import Loi
from . import mang_viec, ten_mang, tep, thu_muc

DA_DAY, TEN_DA_DAY = "dieu-da-day.md", "Điều đã dạy"  # điều người dạy ngay trong lúc trả lời khách, nằm ở `_du-lieu/` của việc

CHU, VAN_PHONG = {".md", ".markdown", ".txt"}, {".docx", ".pptx", ".xlsx", ".xlsm", ".csv", ".pdf"}
DOC_DUOC = CHU | VAN_PHONG
_BO = set(
    "la va thi ma cho cua voi nhe nha a oi di phai can nen hay duoc roi moi cung mot cac nhung nay do kia khi luc trong ngoai chu nua lai vao ra nhu theo se dang da co cau tra "
    "loi anh chi em toi ban minh zero gi nao sao the bao nhieu ai dau may khong biet giup hoi xem noi lam viec o tu den toi ngay thang nam hom con bi tai".split()
)


@lru_cache(8192)
def tu(chu: str) -> set[str]:
    """Các chữ nói lên điều gì trong câu, không dấu."""
    return {t for t in re.findall(r"\w+", kho.bo_dau(chu)) if t not in _BO}


def doc_tep(p: Path, goc: Path) -> str:
    duoi = p.suffix.lower()
    if duoi in CHU:
        return ghi_chu.tach_dau(ghi_chu.doc_tep(p))[1]
    if duoi == ".pdf":
        return "\n\n".join(f"[Trang {i}] {t}" for i, t in enumerate(doc_vp.doc_pdf(p), 1) if t)
    return "\n".join((doc_vp.doc_docx if duoi == ".docx" else doc_vp._doc_pptx)(p)) if duoi in doc_vp.VAN_BAN else doc_vp.doc(goc, p)


def cac(b: str) -> dict[str, str]:
    """Các việc chọn được: đường dẫn và tên."""
    goc = ghi_chu.goc_tep(b)
    return {d: t for d, t in ten_mang.ten_cho(goc).items() if thu_muc.goc_viec(d + "/x") == d}


def chon(b: str, viec: str) -> str:
    """Việc người vừa chọn. "moi" là việc Bán hàng, chưa có thì tạo."""
    ds = cac(b)
    if viec == "moi":
        return (
            next((d for d, t in ds.items() if t.lower() == "bán hàng"), "")
            or mang_viec.tao("Bán hàng", "trả lời khách, báo giá, nhận đơn", thu_muc.nha(b), b)["duong"]
        )
    if viec not in ds:
        raise Loi("Chọn một việc để bot đọc tài liệu và quy định ở đó.")
    return viec


def con(b: str, viec: str) -> bool:
    return (ghi_chu.goc_tep(b) / viec).is_dir()


def cac_tep(b: str, viec: str) -> dict[str, os.stat_result]:
    """Tệp ghi ở mục Nguồn của việc, rồi mọi tệp trong `_du-lieu/` của nó, kèm cỡ và giờ sửa. Tệp có dòng "Không dùng" thì thôi."""
    goc = ghi_chu.goc_tep(b)
    ghi, rieng = (
        mang_viec._lay_so(goc, viec),
        {
            t.path[len(str(goc)) + 1 :].replace(os.sep, "/"): t.stat()
            for t in kho.cac_tep(goc / viec / "_du-lieu")
            if not tep._AN.match(t.name)
        },
    )
    thoi, ra = {d for x in ghi if x["khong"] for d in x["cac"]}, {}
    for d in dict.fromkeys([*(d for x in ghi if not x["khong"] for d in x["cac"]), *sorted(rieng)]):
        if d not in thoi and "/luu-tru/" not in d and os.path.splitext(d)[1].lower() in DOC_DUOC:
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


# ---------- đọc tệp ----------
TRAN_CHU = 300_000  # chữ của một tệp, chừng sáu nghìn dòng bảng giá. Dài hơn thì mã chỉ đối chiếu phần đầu, trang bot nói là đọc thiếu


class Tep(NamedTuple):
    moc: tuple[int, int]
    chu: str
    kin: list[dict]  # xem cot_kin.soi
    thieu: bool


_da_doc: dict[str, dict[str, Tep]] = {}  # thư mục của việc → {đường dẫn: tệp}, đúng các tệp lần gom gần nhất


def _doc(p: Path, goc: Path) -> str:
    """Trọn chữ của tệp. Bảng tính thì mọi trang không ẩn, mọi dòng, không kèm lời nhắc của bộ đọc và công thức."""
    if p.suffix.lower() not in doc_vp.BANG:
        return doc_tep(p, goc)
    t, ra = doc_vp.Tep(p), []
    for trang, o in t.so.o.items():
        r, cuoi = 1, t.so.cuoi[trang] if o and not doc_vp._an(t, trang) else 0
        while r <= cuoi and sum(map(len, ra)) <= TRAN_CHU:
            dong, r = doc_vp.hang(t, trang, r, cuoi, TRAN_CHU)
            ra += dong[1:]
        ra.append("")  # bảng của trang sau là một bảng khác
    return "\n".join(ra)


def _gom(b: str, viec: str) -> dict[str, Tep]:
    """Chữ của các tệp nguồn. Tệp chỉ đọc lại khi nó đổi."""
    goc = ghi_chu.goc_tep(b)
    cu, moi = _da_doc.get(k := str(goc / viec), {}), {}
    for d, s in cac_tep(b, viec).items():
        if d in cu and cu[d].moc == _moc(s):
            moi[d] = cu[d]
        elif not kho.chua_tai_ve(s):
            with contextlib.suppress(
                Loi, OSError, ValueError, KeyError
            ):  # tệp hỏng hay đang bị khoá: các tệp khác vẫn dùng được, câu sau thử lại
                chu = _doc(goc / d, goc)
                kin = cot_kin.soi(goc / d, chu)
                if Path(d).suffix.lower() not in doc_vp.BANG:
                    chu = "\n\n".join(
                        ghi_chu.tach_doan(chu)
                    )  # mỗi đoạn mang tên mục của nó: "25.000đ" dưới mục Giao hàng không phải là giá một món
                moi[d] = Tep(_moc(s), chu[:TRAN_CHU], kin, len(chu) > TRAN_CHU)
    _da_doc[k] = moi
    return moi


def _con_kin(b: str, duong: str, t: Tep) -> list[dict]:
    """Những chỗ kín mà chưa ai nói là khách nghe được."""
    cho = {(h["trang"], h["cot"]) for h in kho.doc(b, "SELECT trang, cot FROM bk_cho_doc WHERE duong=?", duong)} if t.kin else ()
    return [x for x in t.kin if (x["trang"], x["cot"]) not in cho]


def doc_duoc(b: str, viec: str) -> dict[str, str]:
    """Các tệp nguồn mà lượt trả lời khách được mở, và chữ của chúng. Tệp có cột giống giá vốn hay danh sách người thì chưa, tới khi người bỏ cột hoặc cho đọc."""
    return {d: t.chu for d, t in _gom(b, viec).items() if not _con_kin(b, d, t)}


def cho_doc(b: str, duong: str, kin: list[dict], nguoi: str) -> None:
    """Người vừa xem và nói các chỗ này khách nghe được."""
    for x in kin:
        kho.ghi(
            b,
            "INSERT OR REPLACE INTO bk_cho_doc(duong, trang, cot, nguoi, luc) VALUES(?,?,?,?,?)",
            duong,
            x["trang"],
            x["cot"],
            nguoi,
            kho.bay_gio(),
        )


def bo_cot(b: str, viec: str, duong: str) -> None:
    """Bỏ các cột kín khỏi tệp. Bản trước khi bỏ lấy lại được như mọi tệp khác."""
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(thu_muc.nha(b)).chup("bỏ cột kín trước khi cho bot khách đọc")
        cot_kin.bo_cot(ghi_chu.goc_tep(b) / duong, _con_kin(b, duong, _gom(b, viec)[duong]))


def nguon(b: str, bot: dict) -> kiem_khach.Nguon:
    """Mọi điều các tệp nguồn nói, cho mã tra giá món và đối chiếu."""
    return kiem_khach.doc_nguon("\n\n".join(doc_duoc(b, bot["dat"]["viec"]).values()))


def ten_tep(duong: str) -> str:
    return TEN_DA_DAY if duong.endswith(f"/{DA_DAY}") else Path(duong).stem


def ke_tep(b: str, viec: str) -> list[dict]:
    """Các tệp nguồn cho trang bot: {duong, ten, thieu, bang, kin}. `kin`: các cột làm bot chưa đọc tệp này."""
    return [
        {"duong": d, "ten": ten_tep(d), "thieu": t.thieu, "bang": Path(d).suffix.lower() in doc_vp.BANG, "kin": _con_kin(b, d, t)}
        for d, t in _gom(b, viec).items()
        if t.chu.strip()
    ]


# ---------- điều đã dạy ----------
_CHUNG = set(
    "thoi gian gia tien bao lau gio ngay cach loai size co so luong con hang chinh sach may giao doi tra nhan lam xong mau hoi khach muon can dat mua ban nhieu duoc".split()
)  # chữ của kiểu câu hỏi, không nói lên món nào


def tu_rieng(cau: str) -> set[str]:
    """Các chữ cho biết câu này hỏi về món gì, điều gì: "may đồ cưới bao lâu" là {do, cuoi}."""
    return {t for t in tu(cau) if len(t) > 1} - _CHUNG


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
    """Nhớ một điều người vừa dạy, mỗi điều một dòng kèm đúng câu khách hỏi. Dạy lại điều cũ thì thay dòng cũ, kẻo bot gặp hai câu trả lời. `dap` trống là quên điều đó."""
    if not con(b, viec):
        raise Loi("Không thấy việc mà bot đang đọc nữa nên chưa nhớ được.", "Mở trang của bot, bấm Sửa để chọn lại việc.", 409)
    p = ghi_chu.goc_tep(b) / viec / "_du-lieu" / DA_DAY
    y, dap = (" ".join(x.split()) for x in (y.replace(":", ","), dap))
    with ghi_chu.khoa_ghi[b]:
        chu_nha.cua(thu_muc.nha(b)).chup("dạy bot khách một điều")
        chu, ma = tep.doc_chu(p) if p.is_file() else ("# Điều đã dạy lúc trả lời khách\n\n", "utf-8")
        cu = re.compile(rf"- (?:Khách hỏi )?{re.escape(y)}:", re.I)
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(
            tep.chu_ra_byte(
                "\n".join([*(d for d in chu.splitlines() if not cu.match(d)), *([f"- Khách hỏi {y}: {dap}"] if dap else [])]) + "\n", ma
            )
        )
