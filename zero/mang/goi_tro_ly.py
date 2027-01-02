"""Đóng một trợ lý thành một tệp zip rồi mở lại ở máy khác. Khoá, mật khẩu và kết nối Telegram không đi theo."""

import io
import json
import os
import re
import shutil
import sqlite3
import time
import zipfile
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, Depends, UploadFile
from fastapi.responses import StreamingResponse

from .. import chu_kin, kho, khoa, nhat_ky
from ..duong import ai, chi_chu
from ..loi import Loi
from . import thu_muc, tro_ly, viec_toi

router = APIRouter()
DA_NEN = {
    ".zip",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".gif",
    ".mp4",
    ".mov",
    ".mp3",
    ".m4a",
    ".docx",
    ".xlsx",
    ".pptx",
    ".pdf",
    ".7z",
    ".rar",
}


class Ong(io.RawIOBase):
    """Chỗ zip ghi vào, lấy ra gửi đi từng khúc nên trợ lý nặng mấy cũng không phải nằm hết trong bộ nhớ."""

    def __init__(self):
        self.khuc = []

    def writable(self) -> bool:
        return True

    def write(self, b) -> int:
        self.khuc.append(bytes(b))
        return len(b)

    def lay(self) -> bytes:
        ra, self.khuc = b"".join(self.khuc), []
        return ra


def _cot_chu(con) -> list[tuple[str, str, bool]]:
    return [
        (b[1], c[1], bool(c[3]))
        for b in con.execute("PRAGMA table_list").fetchall()
        if b[0] == "main" and b[2] == "table" and not b[1].startswith("sqlite_")
        for c in con.execute(f'PRAGMA table_info("{b[1]}")').fetchall()
    ]


def _la_khoa(vat) -> bool:
    try:
        khoa.mo(vat)
        return True
    except Exception:
        return False


def _bo_khoa(con) -> None:
    """Bỏ mọi ô mà khoá của máy này mở được, mọi thứ của Telegram, và chỗ giống mật khẩu trong chữ. Dọn cả phần đã xoá để không ai moi lại."""
    con.create_function("la_khoa", 1, _la_khoa)
    con.create_function("che_kin", 1, chu_kin.che_kin)
    con.create_function("co_chu_kin", 1, chu_kin.chu_kin)
    for bang, cot, bat_buoc in _cot_chu(con):
        if bang.startswith("tg_"):
            con.execute(f'DELETE FROM "{bang}"')
            continue
        kin = f"""typeof("{cot}")='blob' AND la_khoa("{cot}")"""
        con.execute(f'DELETE FROM "{bang}" WHERE {kin}' if bat_buoc else f'UPDATE "{bang}" SET "{cot}"=NULL WHERE {kin}')
        con.execute(f"""UPDATE "{bang}" SET "{cot}"=che_kin("{cot}") WHERE typeof("{cot}")='text' AND co_chu_kin("{cot}")""")
    con.commit()
    con.execute("VACUUM")


def xuat(b: dict, nguoi_: str) -> Iterator[bytes]:
    tam = kho.goc / "tam" / f"xuat-{kho.ma_moi()}.db"
    tam.parent.mkdir(exist_ok=True)
    goc, bo_lai, ong = kho.thu_muc_tep(b["ma"]), [], Ong()
    try:
        with kho.mo(b["ma"]) as tu:
            den = sqlite3.connect(tam)
            try:
                tu.backup(den)
                viec_toi.chi_giu(den, nguoi_)
                _bo_khoa(den)
            finally:
                den.close()
        with zipfile.ZipFile(ong, "w") as z:
            for dau, ten in [
                (tam, "so.db"),
                *((Path(t.path), "tep/" + Path(t.path).relative_to(goc).as_posix()) for t in tro_ly.tai_lieu(b["ma"])),
            ]:
                try:
                    if dau != tam and (kho.chua_tai_ve(dau.stat()) or chu_kin.co_kin(dau)):
                        bo_lai.append(ten[4:])
                        continue
                    muc = zipfile.ZipInfo.from_file(dau, ten, strict_timestamps=False)
                    muc.compress_type = zipfile.ZIP_STORED if dau.suffix.lower() in DA_NEN else zipfile.ZIP_DEFLATED
                    nguon = open(dau, "rb")
                except OSError:  # chương trình khác đang giữ tệp
                    bo_lai.append(ten[4:])
                    continue
                with nguon, z.open(muc, "w", force_zip64=True) as dich:
                    while khuc := nguon.read(1 << 20):
                        dich.write(khuc)
                        yield ong.lay()
            z.writestr(
                "zero.json",
                json.dumps(
                    {
                        "kieu": "zero-bo-nao",
                        "ten": b["ten"],
                        "loai": b["loai"],
                        "hinh": b["hinh"],
                        "mau": b["mau"],
                        "luc": kho.bay_gio(),
                        "khong_kem": bo_lai,
                        "nguoi": kho.doc("", "SELECT nguoi ma, vai FROM vai WHERE bo_nao=? ORDER BY thu", b["ma"]),
                    },
                    ensure_ascii=False,
                    indent=1,
                ),
            )
        yield ong.lay()
    finally:
        tam.unlink(missing_ok=True)


# ---------- nhập ----------
def nhap(tep, n: dict) -> dict:
    """Một tệp Zero xuất ra thành một trợ lý mới. Việc theo lịch và ứng dụng để tắt: bên kia có thể vẫn đang chạy."""
    ma = kho.ma_moi()
    cho = kho.goc / "tam" / f"nhap-{ma}"  # xong hẳn mới dời vào chỗ các trợ lý
    try:
        with zipfile.ZipFile(tep) as z:
            tt = json.loads(z.read("zero.json"))
            if tt.get("kieu") != "zero-bo-nao":
                raise KeyError
            muc = [i for i in z.infolist() if i.filename == "so.db" or i.filename.startswith("tep/")]
            if sum(i.file_size for i in muc) > shutil.disk_usage(kho.goc).free - 500_000_000:
                raise Loi("Ổ đĩa không đủ chỗ cho trợ lý này.", "Dọn bớt ổ đĩa rồi thử lại.", 507)
            for i in muc:
                luc = time.mktime((*i.date_time, 0, 0, -1))
                os.utime(z.extract(i, cho), (luc, luc))
        co_san = {h["ma"] for h in kho.doc("", "SELECT ma FROM nguoi")}
        _nhan_so(cho / "so.db", co_san, n["ma"])
        ten, moi, so = tro_ly.ten_gon(tt["ten"]), "", 2
        dang = {kho.bo_dau(h["ten"]) for h in kho.doc("", "SELECT ten FROM bo_nao WHERE xoa_luc=''")}
        while kho.bo_dau(moi or ten) in dang:
            moi, so = f"{ten} {so}", so + 1
        kho.doi_cho(cho, kho.goc / "bo_nao" / ma, cho=3)
        tro_ly.vao_so(
            ma,
            moi or ten,
            "",
            [(n["ma"], "quan_ly"), *((h["ma"], h["vai"]) for h in tt.get("nguoi", []) if h["ma"] in co_san and h["ma"] != n["ma"])],
            tt.get("loai", "nha"),
            tt.get("hinh", ""),
            tt.get("mau", ""),
        )
    except (zipfile.BadZipFile, KeyError, ValueError, sqlite3.DatabaseError) as e:
        nhat_ky.log.warning("Không nhập được trợ lý: %r", e)
        raise Loi("Tệp này không phải trợ lý do Zero xuất ra, hoặc tải về chưa đủ.", "Xuất lại ở máy cũ rồi thử lại.") from None
    finally:
        shutil.rmtree(cho, ignore_errors=True)
    thu_muc.chuyen(ma, "", moi=True)
    nhat_ky.ghi(ma, "Nhập trợ lý", tt["ten"])
    return {"ma": ma, "ten": moi or ten, "khong_kem": tt.get("khong_kem", [])}


def _nhan_so(duong: Path, co_san: set[str], chu: str) -> None:
    con = sqlite3.connect(duong)
    try:
        bang = {b[1] for b in con.execute("PRAGMA table_list")}
        khai = dict(kho.cac_bang())
        if con.execute("PRAGMA user_version").fetchone()[0] > len(kho.NANG_SO) or any(
            b > len(khai[t]) for t, b in con.execute("SELECT ten, buoc FROM mang") if t in khai
        ):
            raise Loi("Trợ lý này xuất từ bản Zero mới hơn bản đang chạy.", "Cập nhật Zero rồi nhập lại.", 409)
        _bo_khoa(con)
        rieng = "".join(
            f" AND nguoi NOT IN (SELECT ma FROM {b})" for b in ("chuyen_gia", "phong", "du_an") if b in bang
        )  # quy định, trí nhớ của chuyên gia và phòng Team ở nguyên chỗ
        for b in {b for b, c, _ in _cot_chu(con) if c == "nguoi"}:  # người không có trên máy này thì phần của họ về tay người nhập
            con.execute(
                f"UPDATE OR IGNORE \"{b}\" SET nguoi=? WHERE nguoi<>'' AND nguoi NOT IN ({','.join('?' * len(co_san))}) AND nguoi NOT LIKE '%:%'{rieng}",
                (chu, *co_san),
            )
        if "dieu" in bang:  # "<chuyên gia>:<người>": điều nói riêng với một chuyên gia
            for (cu,) in con.execute("SELECT DISTINCT nguoi FROM dieu WHERE nguoi LIKE '%:%'").fetchall():
                if cu.split(":")[1] not in co_san:
                    con.execute("UPDATE dieu SET nguoi=? WHERE nguoi=?", (f"{cu.split(':')[0]}:{chu}", cu))
        for b, lenh in {
            "ket_noi": "bat=0, trang_thai='loi', loi='Khoá không đi theo tệp xuất.', cach_sua='Nhập lại khoá hoặc đăng nhập lại rồi bật lên.'",
            "viec": "bat=0",
            "hoi_thoai": "phien=NULL",
            "tin": "trang_thai='dung' WHERE trang_thai='dang'",
            "the": "trang_thai='het_han' WHERE trang_thai LIKE 'cho%'",
            "viec_dai": "trang_thai='dung' WHERE trang_thai='dang'",
            "lan_chay": "trang_thai='dung' WHERE trang_thai IN ('dang', 'cho_lai')",
            "qt_buoc": "trang_thai='dung' WHERE trang_thai='dang'",
            "sk_nguon": "bat=0, khoa_bam=ma, dung_vi='Trợ lý vừa nhập từ tệp. Bật lại để nghe tiếp, địa chỉ nhận tin thì phải bấm Đổi mã.'",
        }.items():
            if b in bang:
                con.execute(f"UPDATE {b} SET {lenh}")
        for b in bang & {"tep_rac", "tep_ban"}:  # thùng rác và các bản trước nằm ngoài thư mục tệp, không đi theo
            con.execute(f"DELETE FROM {b}")
        con.commit()
    finally:
        con.close()


# ---------- đường web ----------
@router.post("/api/tro-ly/nhap")
def _nhap(tep: UploadFile, n: dict = Depends(chi_chu)):
    return nhap(tep.file, n)


@router.get("/api/tro-ly/{ma}/xuat")
def _xuat(ma: str, b: dict = Depends(tro_ly.xuat), n: dict = Depends(ai)):
    kho.thu_muc_tep(ma)
    ten = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", b["ten"]) + datetime.now().strftime(" %Y-%m-%d.zip")
    return StreamingResponse(
        xuat(b, n["ma"]), media_type="application/zip", headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(ten)}"}
    )
