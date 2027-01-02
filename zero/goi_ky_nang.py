"""Đọc một gói cách làm dạng zip theo chuẩn SKILL.md. Đọc bằng code, không chạy gì trong gói."""

import io
import re
import zipfile
from pathlib import PurePosixPath

import yaml

from . import kho
from .loi import Loi

TRAN_CHU, TRAN_GOI, TRAN_TEP = 60_000, 15_000_000, 400
KICH_BAN = {".py", ".js", ".mjs", ".ts", ".sh", ".bash", ".ps1", ".bat", ".cmd", ".exe", ".rb"}


def slug(ten: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", kho.bo_dau(ten)).strip("-")[:60].strip("-")


def tach_dau(chu: str) -> tuple[dict, str]:
    """Phần khai báo giữa hai dòng --- và thân bài."""
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*(?:\n|$)", chu.replace("\r\n", "\n"), re.S)
    if not m:
        return {}, chu
    try:
        dau = yaml.safe_load(m[1])
    except yaml.YAMLError:  # hay gặp: mô tả có dấu hai chấm mà không để trong ngoặc kép
        dau = {a[1]: a[2].strip().strip("\"'") for d in m[1].splitlines() if (a := re.match(r"([\w-]+):\s*(.+)", d))}
    return (dau if isinstance(dau, dict) else {}), chu.replace("\r\n", "\n")[m.end() :]


def la_kich_ban(duong: str) -> bool:
    return PurePosixPath(duong).suffix.lower() in KICH_BAN


def soi(tep: dict[str, bytes], chu: str = "") -> dict:
    """Điều người cài cần biết: kịch bản nào, gọi ra đâu. Đọc bằng code, không chạy gì."""
    van = {d: b.decode("utf-8", "replace") for d, b in tep.items() if la_kich_ban(d) and b.strip()}
    het = "\n".join([chu, *van.values()])
    return {
        "kich_ban": sorted(van),
        "ra_ngoai": sorted(
            {m.lower() for m in re.findall(r"https?://([\w.-]+\.[a-z]{2,})", het, re.I)}
            - {"www.w3.org", "schemas.openxmlformats.org", "schemas.microsoft.com", "example.com"}
        )[:20],
    }


def doc_goi(tep: dict[str, bytes]) -> list[dict]:
    """Mọi kỹ năng trong một thư mục đã đọc vào: {đường dẫn: nội dung}."""
    goc = sorted({str(PurePosixPath(d).parent) for d in tep if PurePosixPath(d).name.lower() == "skill.md"}, key=len, reverse=True)
    ra, da = [], set()
    for g in goc:  # thư mục sâu nhất trước, để kỹ năng nằm trong kỹ năng không bị tính hai lần
        cua = {d: d if g == "." else d[len(g) + 1 :] for d in tep if d not in da and (g == "." or d.startswith(g + "/"))}
        da |= set(cua)
        chinh = next(d for d, n in cua.items() if n.lower() == "skill.md")
        dau, chu = tach_dau(tep[chinh].decode("utf-8-sig", "replace"))
        kem = {n: tep[d] for d, n in cua.items() if d != chinh}
        rieng = dau.get("metadata") if isinstance(dau.get("metadata"), dict) else {}
        ten = str(rieng.get("ten") or dau.get("name") or PurePosixPath(g).name or "Kỹ năng").strip()
        loi = (
            "Bài trống."
            if not chu.strip()
            else "Bài dài quá."
            if len(chu) > TRAN_CHU
            else "Nặng quá 15 MB."
            if sum(map(len, kem.values())) > TRAN_GOI
            else "Quá 400 tệp."
            if len(kem) > TRAN_TEP
            else ""
        )
        ra.append(
            {
                "duong": "" if g == "." else g,
                "ten": ten,
                "ma": slug(str(dau.get("name") or ten)),
                "khi_nao": " ".join(str(dau.get("description") or "").split())[:1024],
                "chu": chu.strip(),
                "tep": kem,
                "loi": loi,
                **soi(kem, chu),
            }
        )
    return sorted(ra, key=lambda k: k["duong"])


def giai_nen(du: bytes) -> dict[str, bytes]:
    try:
        with zipfile.ZipFile(io.BytesIO(du)) as z:
            muc = [m for m in z.infolist() if not m.is_dir()]
            if sum(m.file_size for m in muc) > 200_000_000 or len(muc) > 20_000:
                raise Loi("Gói này to quá: quá 200 MB hoặc quá 20.000 tệp.")
            return sach({m.filename: z.read(m) for m in muc})
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError):
        raise Loi("Tệp này không mở được như một tệp zip.") from None


def sach(tep: dict[str, bytes]) -> dict[str, bytes]:
    """Chỉ giữ đường dẫn nằm trong thư mục, bỏ thứ máy tự sinh."""
    ra = {}
    for d, b in tep.items():
        phan = [p for p in d.replace("\\", "/").split("/") if p not in ("", ".")]
        if (
            phan
            and ".." not in phan
            and not re.search(r'[:<>"|?*\x00-\x1f]', "".join(phan))
            and not {"__MACOSX", ".git", "node_modules", "__pycache__", ".DS_Store"} & set(phan)
        ):
            ra["/".join(phan)] = b
    return ra
