"""Quét dữ liệu riêng trước khi mã ra ngoài: email, số điện thoại, khoá bí mật, đường dẫn của một máy, và tên trong danh sách của người giữ kho.

uv run --locked python dung/soi_rieng.py            quét mọi tệp sẽ công khai
uv run --locked python dung/soi_rieng.py --sap-ghi  chỉ các tệp sắp ghi vào git, hook gọi trước mỗi lần ghi

Danh sách tên nằm ở `.git/ten-rieng.txt`, mỗi dòng một tên, email hay tên khách. Git không bao giờ đưa thư mục đó đi, nên danh sách chỉ có trên máy này; GitHub quét lại thì không có phần tên."""
import hashlib
import io
import re
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
CHO = (".github", ".githooks/pre-commit", "dung/soi_rieng.py", "dung/anh-da-xem.txt", "zero", "harness", "nen", "web", "gioi-thieu", "Zero.cmd", "zero.sh", "cai.ps1", "cai.sh", "pyproject.toml", "uv.lock", ".gitignore", ".gitattributes", "LICENSE", "README.md")
TRU = ("web/trang-cu.md",)
NGUOI_KHAC = re.compile(r"/ngoai/|^web/3d/|^uv\.lock$")  # thư viện của người khác, có tên và email của chính họ
ANH, ANH_MAY_VE = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"}, "web/anh/nv/"  # linh vật do máy vẽ hàng loạt, không phải ảnh chụp
NEN = {".zip", ".docx", ".xlsx", ".pptx", ".xlsm"}
BI_MAT = (re.compile(r"(?<![\w/])\d{6,10}:[\w-]{35}\b|\bsk-[\w-]{20,}|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bxox[abprs]-[\w-]{20,}|\bAIza[\w-]{35}|\bAKIA[0-9A-Z]{16}\b|\bya29\.[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY"), "khoá bí mật")
MAU = ((re.compile(r"[\w.+-]+@(?!2x)[\w-]+(?:\.[\w-]+)*\.(?!example\b)[a-z]{2,}", re.I), "địa chỉ email"),
       (re.compile(r"\b[C-Z]:[\\/]+(?!Program Files|Windows|x[\\/]|Tài liệu|\\?\\?\?)[\w-]+"), "đường dẫn của một máy"),
       (re.compile(r"(?<!\w)/(?:home|Users)/(?!runner\b|\{|\$|<|you\b|ten\b|lan\b)[\w.-]+"), "thư mục nhà của một người"),
       (re.compile(r"(?<![\w.+/-])(?:0|\+?84[ .]?)[35789](?:[ .-]?\d){8}(?![\w-])"), "số điện thoại"),
       (re.compile(r"\(câu \d{3}\)|\bcâu \d{3}\b"), "số câu trong sổ phỏng vấn"))
DUOC = re.compile(r"@(?:users\.noreply\.github\.com|anthropic\.com|example\.|claude|playwright|types|modelcontextprotocol)|^(?:git|name|ten|user|you|email|abc|a|x|shop|cskh|hotro|support|info|contact|sales|noreply|no-reply)@", re.I)
SO_MAU = re.compile(r"(?:123|456|678|000|111|222|333|777|999)$|^(?:0|84)900|^\D*(?:0|84)\D*9\D*0\D*3\D*1\D*2\D*3")  # số ai nhìn cũng biết là ví dụ


def git(*a: str, goc: Path = GOC) -> bytes:
    return subprocess.run(["git", *a], cwd=goc, capture_output=True, check=True).stdout


def ten_rieng(goc: Path = GOC) -> list[str] | None:
    """None là máy này chưa có danh sách."""
    p = goc / git("rev-parse", "--git-common-dir", goc=goc).decode().strip() / "ten-rieng.txt"
    return [d for x in p.read_text("utf-8-sig").splitlines() if (d := x.strip())] if p.is_file() else None


def _chu(tho: bytes) -> str | None:
    """Chữ của tệp, None là tệp nhị phân."""
    for dau, ma in ((b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"), (b"\xef\xbb\xbf", "utf-8-sig")):
        if tho.startswith(dau):
            return tho.decode(ma, "replace")
    return None if b"\0" in tho[:8000] else tho.decode("utf-8", "replace")


def soi_tep(ten: str, tho: bytes, rieng: list[str], anh_da_xem: set[str], sau: int = 0) -> list[str]:
    """Các chỗ còn dấu riêng trong một tệp, mỗi chỗ một dòng."""
    mau_ten = re.compile("|".join(rf"(?<!\w){re.escape(unicodedata.normalize('NFC', x))}(?!\w)" for x in rieng) or r"(?!)", re.I)
    ra = [f"{ten}: tên trong danh sách riêng nằm ở tên tệp"] if not sau and mau_ten.search(unicodedata.normalize("NFC", ten)) else []
    duoi, nguoi_khac = Path(ten.split("!")[-1]).suffix.lower(), bool(NGUOI_KHAC.search(ten))
    if duoi in NEN and sau < 3:
        try:
            with zipfile.ZipFile(io.BytesIO(tho)) as z:
                for m in z.infolist():
                    if not m.is_dir():
                        ra += soi_tep(f"{ten}!{m.filename}", z.read(m) if m.file_size < 50_000_000 else b"", rieng, anh_da_xem, sau + 1)
        except (zipfile.BadZipFile, RuntimeError):
            ra.append(f"{ten}: tệp nén không mở ra soi được")
        return ra
    if duoi in ANH and not ten.startswith(ANH_MAY_VE) and hashlib.sha256(tho).hexdigest()[:16] not in anh_da_xem:
        ra.append(f"{ten}: ảnh chưa ai mở ra xem. Xem xong, không có gì riêng thì thêm {hashlib.sha256(tho).hexdigest()[:16]} vào dung/anh-da-xem.txt")
    if duoi == ".pdf":
        ra.append(f"{ten}: tệp PDF không soi được bằng máy, đừng để trong kho công khai")
    chu = _chu(tho)
    nhi_phan = chu is None
    if nhi_phan:  # ảnh, phông: chỉ xem các đoạn chữ dài, như tên người chụp nằm trong ảnh
        chu = "\n".join(d for x in re.findall(rb"[\x20-\x7e\x80-\xff]{12,}", tho) if (d := x.decode("utf-8", "ignore")).isprintable() and len(d) > len(x) * 0.6)
    mau = [BI_MAT, *(() if nguoi_khac or nhi_phan else MAU)]
    for so, dong in enumerate(unicodedata.normalize("NFC", chu).splitlines(), 1):
        ra += [f"{ten}:{so}: {ten_mau}: {m[0][:60]}" for r, ten_mau in mau for m in r.finditer(dong) if not (ten_mau == "địa chỉ email" and DUOC.search(m[0]) or ten_mau == "số điện thoại" and SO_MAU.search(re.sub(r"\D", "", m[0])))]
        ra += [f"{ten}:{so}: tên trong danh sách riêng: {m[0][:60]}" for m in mau_ten.finditer(dong)]
    return ra


def tep_cong_khai() -> list[str]:
    return [d for d in git("ls-files", "-z", "--", *CHO).decode().split("\0") if d and d not in TRU]


def anh_da_xem(goc: Path = GOC) -> set[str]:
    p = goc / "dung/anh-da-xem.txt"
    return {d.split()[0] for d in p.read_text("utf-8").splitlines() if d.strip() and d[0] != "#"} if p.is_file() else set()


def soi(ds: list[str], goc: Path = GOC, rieng: list[str] | None = None) -> list[str]:
    rieng = (ten_rieng() or []) if rieng is None else rieng
    da = anh_da_xem()
    return [x for d in ds for x in soi_tep(d, (goc / d).read_bytes(), rieng, da)]


def soi_sap_ghi(goc: Path) -> list[str]:
    """Đọc đúng bản nằm trong git, không phải bản trên đĩa."""
    ds = [d for d in git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMRT", "--", *CHO, goc=goc).decode().split("\0") if d and d not in TRU]
    if not ds:
        return []
    ra = subprocess.run(["git", "cat-file", "--batch"], cwd=goc, input="".join(f":{d}\n" for d in ds).encode(), capture_output=True, check=True).stdout
    rieng, da, vt, loi = ten_rieng(goc) or [], anh_da_xem(goc), 0, []
    for d in ds:
        het = ra.index(b"\n", vt)
        co = int(ra[vt:het].split()[-1])
        loi += soi_tep(d, ra[het + 1:het + 1 + co], rieng, da)
        vt = het + co + 2
    return loi


def main() -> int:
    if "--sap-ghi" in sys.argv:
        con = soi_sap_ghi(Path(git("rev-parse", "--show-toplevel", goc=Path.cwd()).decode().strip()))
    else:
        con = soi(tep_cong_khai())
    if con:
        print(f"Còn {len(con)} chỗ có thể là dữ liệu riêng, chưa ghi được:", *con[:60], sep="\n")
    return bool(con)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
