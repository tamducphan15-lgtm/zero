"""Ứng dụng hỏng mà việc theo lịch sắp cần tới: một thẻ ở "Cần anh chị" và một tiếng chuông cho mỗi lần hỏng, để người ta sửa trước giờ thay vì sáng ra mới biết báo cáo không có."""

import asyncio
from datetime import datetime, timedelta

from .. import bao, ket_noi, kho, lich, nguoi, nhat_ky, theo_lich
from . import bang_viec

# Mỗi dòng: lần hỏng này của ứng dụng, việc này sẽ cần tới nó. Còn dòng là đã báo rồi
BANG = [
    """CREATE TABLE ud_hong(ket_noi TEXT NOT NULL REFERENCES ket_noi(ma) ON DELETE CASCADE, trang_thai TEXT NOT NULL, viec TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL,
    PRIMARY KEY(ket_noi, trang_thai, viec))"""
]
NHIP = 60  # giây giữa hai lần ngó
SAP = timedelta(days=1)  # việc tới giờ trong chừng này thì là sắp cần


def _can(bo_nao: str, h: dict, v: dict) -> bool:
    """Việc này dùng ứng dụng này: lời giao gọi đúng tên nó, hay các lần chạy gần đây có gọi nó. Người đặt việc không được dùng ứng dụng đó thì thôi."""
    slug, n = ket_noi.slug_cua(h["ten"]), nguoi.theo_ma(v["nguoi"])
    if not n or not ket_noi.duoc_dung(bo_nao, h, n):
        return False
    return (
        len(slug) > 3
        and f"-{slug}-" in f"-{ket_noi.slug_cua(v['loi_giao'])}-"
        or bool(
            kho.mot(
                bo_nao,
                "SELECT 1 FROM (SELECT t.cac_buoc FROM lan_chay c JOIN tin t ON t.ma=c.tin WHERE c.viec=? ORDER BY c.rowid DESC LIMIT 50) WHERE instr(cac_buoc, ?)",
                v["ma"],
                f'"mcp__{slug}__',
            )
        )
    )


async def ngo(bo_nao: str) -> None:
    nay = theo_lich.dong_ho()
    # Đã chạy lại thì quên lần hỏng đó, lần sau hỏng là báo mới. Riêng nối chập chờn, tự đứt tự nối, thì một ngày chỉ báo một lần
    kho.ghi(
        bo_nao,
        "DELETE FROM ud_hong WHERE ket_noi IN (SELECT ma FROM ket_noi WHERE trang_thai='tot') AND (trang_thai<>'loi' OR luc<?)",
        (nay - SAP).isoformat(),
    )
    if bang_viec.dang_tat(bo_nao):
        return
    for h in kho.doc(bo_nao, "SELECT * FROM ket_noi WHERE bat=1 AND trang_thai IN ('loi', 'dang_nhap', 'can_khoa')"):
        cac = [
            v
            for v in kho.doc(
                bo_nao,
                "SELECT * FROM viec WHERE bat=1 AND xoa=0 AND kieu='lam' AND lan_toi>=? AND lan_toi<=? ORDER BY lan_toi",
                nay.isoformat(),
                (nay + SAP).isoformat(),
            )
            if _can(bo_nao, h, v)
        ]
        if (
            cac
            and h["trang_thai"] == "loi"
            and ket_noi.nen_thu_lai(h["ma"])
            and (await ket_noi.thu(bo_nao, h["ma"]))["trang_thai"] == "tot"
        ):
            continue
        h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", h["ma"])
        if not cac or not h or not (hong := ket_noi.hong(h)):
            continue
        da = {x["nguoi"] for x in kho.doc(bo_nao, "SELECT nguoi FROM ud_hong WHERE ket_noi=? AND trang_thai=?", h["ma"], h["trang_thai"])}
        for v in cac:
            kho.ghi(
                bo_nao,
                "INSERT OR IGNORE INTO ud_hong(ket_noi, trang_thai, viec, nguoi, luc) VALUES(?,?,?,?,?)",
                h["ma"],
                h["trang_thai"],
                v["ma"],
                v["nguoi"],
                nay.isoformat(),
            )
        for n in {v["nguoi"] for v in cac} - da:
            bao.gui(bo_nao, n, "hong", *_loi(h, hong, [v for v in cac if v["nguoi"] == n]), viec=f"ung-dung/{h['ma']}")


def _loi(h: dict, hong: dict, cac: list[dict]) -> tuple[str, str]:
    """(câu chính, câu phụ). `cac`: việc sẽ cần tới, sớm nhất đứng đầu."""
    toi, tu = datetime.fromisoformat(cac[0]["lan_toi"]), h["trang_thai"] == "loi"
    viec = f'"{cac[0]["ten"]}" lúc {lich.noi_gio(f"{toi:%H:%M}")} {lich.THU[toi.weekday()]}' + (
        f" và {len(cac) - 1} việc nữa" if len(cac) > 1 else ""
    )
    return (
        f"{h['ten']} {hong['sao']}, {viec} {'có thể' if tu else 'sẽ'} không chạy được",
        "Zero vẫn tự thử lại. Nối được trước giờ đó thì việc chạy như thường."
        if tu
        else f"{hong['nut']} trước giờ đó thì việc vẫn chạy như thường.",
    )


def can_ra(bo_nao: str, nguoi_: str) -> list[dict]:
    """Phần ở "Cần anh chị": mỗi ứng dụng đang hỏng một thẻ, sửa xong hay tắt việc đi là hết."""
    cac: dict[str, list[dict]] = {}
    for x in kho.doc(
        bo_nao,
        """SELECT u.ket_noi, v.ma, v.ten, v.lan_toi FROM ud_hong u JOIN ket_noi k ON k.ma=u.ket_noi AND k.trang_thai=u.trang_thai JOIN viec v ON v.ma=u.viec
            WHERE u.nguoi=? AND k.bat=1 AND v.bat=1 AND v.xoa=0 AND v.lan_toi IS NOT NULL ORDER BY v.lan_toi""",
        nguoi_,
    ):
        cac.setdefault(x["ket_noi"], []).append(x)
    ra = []
    for ma, ds in cac.items():
        h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", ma)
        if hong := ket_noi.hong(h):
            ten, chu = _loi(h, hong, ds)
            ra.append(
                {
                    "kieu": "ung_dung",
                    "viec": "",
                    "ten": ten,
                    "chu": chu,
                    "ung_dung": {"ma": ma, "ten": h["ten"], "trang_thai": h["trang_thai"], "hong": hong},
                }
            )
    return ra


def chuong_hien(bo_nao: str, ds: list[dict]) -> None:
    """Dòng chuông về một ứng dụng hỏng: còn hỏng thì kèm thứ cần cho nút sửa, chạy lại rồi thì dòng đó đã xong."""
    for d in ds:
        if d["loai"] == "hong" and d["viec"].startswith("ung-dung/"):
            h = kho.mot(bo_nao, "SELECT * FROM ket_noi WHERE ma=?", d["viec"][9:])
            hong = h and ket_noi.hong(h)
            d |= (
                {"ung_dung": {"ma": h["ma"], "ten": h["ten"], "trang_thai": h["trang_thai"], "hong": hong}}
                if hong
                else {"loai": "da_xong", "da_doc": True}
            )


async def chay_nen() -> None:
    while True:
        for b in kho.moi_bo_nao():
            try:
                await ngo(b)
            except Exception:
                nhat_ky.log.exception("Ngó ứng dụng hỏng không xong")
        await asyncio.sleep(NHIP)
