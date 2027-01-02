"""Tệp gửi trong chat, nằm ở `kho.TRONG_CHAT`: hỏi một câu có lưu vào kho tài liệu không, và gộp thư mục `gui-len` của bản trước vào đó."""

import filecmp
import json
import os
from contextlib import suppress
from datetime import datetime
from pathlib import Path

from .. import ghi_chu, kho, luot, may, nhat_ky, quyen
from . import ten_mang, tep, thu_muc

HOI_LUU = """[Tệp vừa gửi: {ds}. Trả lời câu đang hỏi trước. Tệp nào đúng là tài liệu để tra lại nhiều lần, như hợp đồng, báo giá, bảng số liệu, thì cuối câu trả lời hỏi MỘT câu có lưu vào kho tài liệu không, kèm nhóm định xếp vào. Không chắc thì đừng hỏi.
Họ đồng ý, hay đã bảo lưu ngay trong câu này, thì dùng `move_file` chuyển vào {cho}, giữ nguyên tên. Ở đó đã có tệp trùng tên, hay có tệp trông như bản cũ của nó, thì hỏi họ giữ bản nào, đừng tự đè. Họ không đồng ý hay không nói gì thì để yên ở đó và đừng hỏi lại về tệp này.]
"""
RAC_MAY = {"desktop.ini", "thumbs.db"}


def kem_cau(l: "luot.Luot") -> str:
    if l.goc is not l or l.ma_nguon or not l.hoi or quyen.muc(l) == "doc":
        return ""
    ds = [
        t
        for t in json.loads(l.hoi["tep"])
        if kho.trong_chat(t)
        and tep.LOAI.get(Path(t).suffix.lower()) in ("van", "bang")
        and not kho.mot(
            l.bo_nao, "SELECT 1 FROM tin, json_each(tin.tep) t WHERE tin.vai='nguoi' AND tin.ma<>? AND t.value=?", l.hoi["ma"], t
        )
    ]
    mang = ten_mang.cua(l.bo_nao, l.hoi_thoai)
    return (
        HOI_LUU.format(
            ds=", ".join(f"`{t}`" for t in ds),
            cho=f"`{mang}/_du-lieu/`" if mang else "`_du-an/<việc>/_du-lieu/` của đúng việc, dùng chung nhiều việc thì `_du-lieu/`",
        )
        if ds
        else ""
    )


# ---------- thư mục của bản trước ----------
def gop(b: str) -> None:
    """Dời mọi tệp trong `gui-len` sang `_tep-trong-chat`, không đè tệp nào. Tệp đang mở thì để lại, lần sau gộp tiếp. Tắt ngang ở đâu thì chạy lại cũng ra đúng một kết quả.
    Người dùng có khi đã tự đổi tên `gui-len` từ trước: các cuộc cũ vẫn tìm ra tệp nhờ dòng của cả thư mục trong `tep_cho`."""
    goc = kho.thu_muc_tep(b)
    cu, moi = goc / kho.TRONG_CHAT_CU, goc / kho.TRONG_CHAT
    con = cu.is_dir() and not may.la_loi_noi(cu)
    if _muc_luc_may(moi / "_MUC-LUC.md"):  # theo sang khi người dùng tự đổi tên cả thư mục
        (moi / "_MUC-LUC.md").unlink(missing_ok=True)
    if not con and (not moi.is_dir() or kho.mot(b, "SELECT 1 FROM tep_cho WHERE cu=?", kho.TRONG_CHAT_CU)):
        return
    if con:
        for x in kho.doc(
            b, "SELECT cu, moi FROM tep_cho WHERE cu LIKE ?", kho.TRONG_CHAT_CU + "/%"
        ):  # lần trước tắt ngang ngay sau khi dời
            if not (goc / x["cu"]).exists():
                tep.ghi_cho(b, x["cu"], x["moi"])
        for t, _ in list(tep._moi_tep(cu, het=True)):
            try:
                with ghi_chu.khoa_ghi[b]:
                    _dua_sang(b, goc, t)
            except OSError as e:
                nhat_ky.ghi(b, "Chưa gộp được tệp gửi trong chat", f"{t}: {e.strerror or e}", loi=True)
        for g, _, _ in os.walk(cu, topdown=False):
            with suppress(OSError):  # còn tệp bên trong
                os.rmdir(g)
    if cu.exists():
        kho.ghi(b, "INSERT OR IGNORE INTO tep_cho(cu, moi, luc) VALUES(?,?,?)", kho.TRONG_CHAT_CU, kho.TRONG_CHAT, kho.bay_gio())
    else:
        tep.ghi_cho(b, kho.TRONG_CHAT_CU, kho.TRONG_CHAT)


def _muc_luc_may(p: Path) -> bool:
    """Mục lục lớp canh viết hồi `gui-len` còn bị coi là một việc."""
    return p.name.upper() == "_MUC-LUC.MD" and thu_muc.doc(p).startswith("<!-- Máy tự viết")


def _dua_sang(b: str, goc: Path, t: str) -> None:
    ten_cu, p, dich = f"{kho.TRONG_CHAT_CU}/{t}", goc / kho.TRONG_CHAT_CU / t, goc / kho.TRONG_CHAT / t
    if p.name.lower() in RAC_MAY or _muc_luc_may(p):
        return p.unlink()
    giong = dich.is_file() and filecmp.cmp(p, dich, shallow=False)
    den = dich if giong else luot.cho_trong(b, dich)
    da = kho.mot(b, "SELECT moi FROM tep_cho WHERE cu=?", ten_cu)
    truoc = next((x for x in (da and da["moi"], dich.relative_to(goc).as_posix()) if x and (goc / x).is_file()), "")
    if truoc:
        _tro_ve(b, ten_cu, truoc, p)
    ten_moi = den.relative_to(goc).as_posix()
    kho.ghi(
        b, "INSERT OR REPLACE INTO tep_cho(cu, moi, luc) VALUES(?,?,?)", ten_cu, ten_moi, kho.bay_gio()
    )  # trước khi dời: tắt ngang sau đó thì vẫn biết tệp đã sang tên nào
    if giong:
        p.unlink()
    else:
        den.parent.mkdir(parents=True, exist_ok=True)
        os.rename(p, den)
    tep.ghi_cho(b, ten_cu, ten_moi)


def _tro_ve(b: str, ten_cu: str, truoc: str, p: Path) -> None:
    """Hai tệp khác nhau từng mang cùng đường dẫn `ten_cu`: tệp trước nay ở `truoc`, rồi `p` được gửi lên đúng tên đó. Câu nào gửi trước lúc có `p` là nói tệp trước."""
    s = p.stat()
    co_luc = int(min(s.st_mtime, getattr(s, "st_birthtime", s.st_mtime)))  # sổ ghi giờ tới giây
    for h in kho.doc(b, "SELECT ma, tep, luc FROM tin WHERE EXISTS(SELECT 1 FROM json_each(tin.tep) WHERE value=?)", ten_cu):
        if datetime.fromisoformat(h["luc"]).timestamp() < co_luc:
            kho.sua(b, "tin", h["ma"], tep=json.dumps([truoc if x == ten_cu else x for x in json.loads(h["tep"])], ensure_ascii=False))
