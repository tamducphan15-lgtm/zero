"""Kho sao lưu: chụp trọn dữ liệu của Zero, giữ theo tầng, mở lại thử, khôi phục một trợ lý hay cả máy. Bản để ở nơi khác thì mã hoá.

Một kho là một thư mục: `khoi/` giữ nội dung tệp theo dấu sha256 nên tệp không đổi chỉ nằm đó một lần, `ban/` giữ danh sách tệp của từng lần chụp. Kho mã hoá y hệt, chỉ khác là nội dung, danh sách và cả tên khối đều không đọc được khi
không có mật khẩu. Khôi phục đọc ra và so dấu xong hết rồi mới đụng tới dữ liệu đang dùng."""

import hashlib
import hmac
import json
import os
import re
import shutil
import sqlite3
import stat
import threading
import time
import zlib
from collections.abc import Iterator
from contextlib import closing
from datetime import datetime
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import cho_de, kho, vet
from . import khoa as khoa_ung_dung
from .loi import Loi

KHUC = 4 * 2**20
BO = {
    "tam",
    "sao_luu",
    "cay_code",
    "giong",
    "thu-vien",
    "du-phong",
    "cong-cu",
    "DOC-TRUOC.txt",
}  # dưới thư mục dữ liệu: tạm, chính kho này, cây mã của phiên code, bộ giọng nói và thư viện Word, Excel tải lại được, đồ của Claude Code và uv, tờ giải thích Zero tự viết lại, bản thứ hai của sổ và kho trong `tro-ly`
BO_NAO = {"tam", "moc_code"}
CHUA_LAI = 2 * 2**30  # ổ đĩa phải còn trống ít nhất chừng này sau khi chụp
NGAY, TUAN = 7, 30  # bảy ngày gần nhất mỗi ngày một bản, rồi mỗi tuần một bản tới ba mươi ngày (câu 86: bản cũ tự hết sau 30 ngày)
khoa_kho = threading.RLock()  # chụp, dọn, khôi phục đi lần lượt


class KhoLuu:
    def __init__(self, goc: Path, khoa: bytes | None = None):
        self.goc, self.khoa = Path(goc), khoa

    # ---------- khối ----------
    def _cho(self, dau: str) -> Path:
        ten = hmac.new(self.khoa, dau.encode(), "sha256").hexdigest() if self.khoa else dau
        return self.goc / "khoi" / ten[:2] / ten

    def _ghi(self, khuc: Iterator[bytes], den: Path) -> tuple[str, int]:
        """Ghi ra tệp tạm, trả về dấu và cỡ của nội dung."""
        dau, co = hashlib.sha256(), 0
        with open(den, "wb") as f:
            for k in khuc:
                dau.update(k)
                co += len(k)
                than = zlib.compress(k, 1)
                if self.khoa:
                    so = os.urandom(12)
                    than = so + AESGCM(self.khoa).encrypt(so, than, None)
                f.write(len(than).to_bytes(4, "big") + than)
            f.flush()
            os.fsync(f.fileno())
        return dau.hexdigest(), co

    def _doc(self, tep: Path) -> Iterator[bytes]:
        try:
            with open(tep, "rb") as f:
                while dai := f.read(4):
                    than = f.read(int.from_bytes(dai, "big"))
                    if self.khoa:
                        than = AESGCM(self.khoa).decrypt(than[:12], than[12:], None)
                    yield zlib.decompress(than)
        except InvalidTag:
            raise Loi("Mật khẩu của bản sao lưu không đúng, hoặc tệp đã hỏng.", ma=403) from None
        except (OSError, zlib.error) as e:
            raise Loi(f"Bản sao lưu bị hỏng ở {tep.name[:12]}: {e}", ma=409) from None

    def them(self, khuc: Iterator[bytes], dau_biet: str = "") -> tuple[str, int]:
        """Cất một nội dung. Đã có rồi thì thôi. `dau_biet`: dấu đã biết trước, để khỏi đọc khi đã có."""
        if dau_biet and self._cho(dau_biet).exists():
            return dau_biet, -1
        self.goc.mkdir(parents=True, exist_ok=True)
        tam = self.goc / f"{kho.ma_moi()}.dang"
        try:
            dau, co = self._ghi(khuc, tam)
            if not (cho := self._cho(dau)).exists():
                cho.parent.mkdir(parents=True, exist_ok=True)
                kho.doi_cho(tam, cho, cho=5)
            return dau, co
        finally:
            tam.unlink(missing_ok=True)

    def doc(self, dau: str) -> Iterator[bytes]:
        """Nội dung của một khối, cuối cùng so lại dấu."""
        that = hashlib.sha256()
        for k in self._doc(self._cho(dau)):
            that.update(k)
            yield k
        if that.hexdigest() != dau:
            raise Loi("Bản sao lưu bị hỏng: nội dung không khớp dấu.", ma=409)

    def ra_tep(self, dau: str, den: Path, luc: float) -> None:
        den.parent.mkdir(parents=True, exist_ok=True)
        with open(den, "wb") as f:
            for k in self.doc(dau):
                f.write(k)
        os.utime(den, (luc, luc))

    # ---------- bản ----------
    def ghi_ban(self, ten: str, d: dict) -> None:
        """`.tin` là phần tóm tắt để hiện danh sách, `.ban` là trọn danh sách tệp. Ghi `.ban` trước: có `.tin` là bản đã đủ."""
        (self.goc / "ban").mkdir(parents=True, exist_ok=True)
        tom = {k: v for k, v in d.items() if k != "tep"} | {"ten": ten, "so_tep": len(d["tep"]), "co": sum(t[1] for t in d["tep"].values())}
        for duoi, vat in ((".ban", d), (".tin", tom)):
            tam = self.goc / f"{kho.ma_moi()}.dang"
            self._ghi(iter([json.dumps(vat, ensure_ascii=False).encode()]), tam)
            kho.doi_cho(tam, self.goc / "ban" / (ten + duoi), cho=5)

    def _json(self, ten: str) -> dict:
        return json.loads(b"".join(self._doc(self.goc / "ban" / ten)))

    def cac_ban(self) -> list[dict]:
        return [self._json(p.name) for p in sorted((self.goc / "ban").glob("*.tin"), reverse=True)]

    def lay(self, ten: str) -> dict:
        if not re.fullmatch(r"[\w-]+", ten) or not (self.goc / "ban" / f"{ten}.ban").is_file():
            raise Loi("Không có bản sao lưu này.", ma=404)
        return self._json(f"{ten}.ban")

    def bot(self, giu: set[str]) -> int:
        """Bỏ các bản không nằm trong `giu`, rồi bỏ khối không bản nào còn cần."""
        bo = [p for p in (self.goc / "ban").glob("*.tin") if p.stem not in giu]
        for p in bo:
            p.unlink()
            p.with_suffix(".ban").unlink(missing_ok=True)
        if bo:
            can = {self._cho(t[0]).name for p in (self.goc / "ban").glob("*.ban") for t in self._json(p.name)["tep"].values()}
            for p in (self.goc / "khoi").glob("*/*"):
                if p.name not in can:
                    p.unlink()
        return len(bo)


def trong_may() -> KhoLuu:
    return KhoLuu(kho.goc / "sao_luu")


def khoa_tu_mat_khau(thu_muc: Path, mat_khau: str, tao: bool = False) -> bytes:
    """Chìa của kho mã hoá. Muối nằm ngay trong kho nên chỉ cần mật khẩu là mở được ở máy khác."""
    muoi = thu_muc / "muoi.bin"
    if not muoi.is_file():
        if not tao:
            raise Loi("Thư mục này không có bản sao lưu của Zero.", "Chọn đúng thư mục đã đặt lúc bật sao lưu ra ngoài.", 404)
        thu_muc.mkdir(parents=True, exist_ok=True)
        muoi.write_bytes(os.urandom(16))
    khoa = hashlib.scrypt(mat_khau.encode(), salt=muoi.read_bytes(), n=2**15, r=8, p=1, maxmem=2**26, dklen=32)
    k, thu = KhoLuu(thu_muc, khoa), thu_muc / "thu.bin"
    if thu.is_file():
        b"".join(k._doc(thu))  # mật khẩu sai thì ném lỗi ở đây
    else:
        k._ghi(iter([b"zero"]), thu)
    return khoa


# ---------- chụp ----------
def _nguon(chi_so: bool) -> Iterator[tuple[str, Path, bool]]:
    """(tên trong bản, tệp thật, là sổ SQLite của Zero)"""
    for p in (kho.goc / "he_thong.db", *kho.goc.glob("bo_nao/*/so.db")):
        if p.exists():
            yield p.relative_to(kho.goc).as_posix(), p, True
    if (kho.goc / "khoa.bin").exists():
        yield "khoa.bin", kho.goc / "khoa.bin", False
    if chi_so:
        return
    for m in kho.goc.iterdir():
        if m.name in BO | {"bo_nao", "khoa.bin"} or m.name.startswith(("zero.log", "he_thong.db")):
            continue
        for t in kho.cac_tep(m) if m.is_dir() else [m]:
            yield Path(t).relative_to(kho.goc).as_posix(), Path(t), False
    for nao in kho.goc.glob("bo_nao/*"):
        for m in nao.iterdir():
            if m.name in BO_NAO or m.name.startswith(("so.db", "tim.db")) or m.is_file():
                continue
            for t in kho.cac_tep(m):
                yield Path(t.path).relative_to(kho.goc).as_posix(), Path(t.path), False
    for (
        nha
    ) in _nha_ngoai():  # đi qua lối nối nên tên trong bản y như khi tài liệu nằm trong thư mục dữ liệu, và khôi phục về đúng chỗ đang để
        for t in kho.cac_tep(nha / "cong-viec") if cho_de.con_do(nha) else []:
            if t.name != cho_de.DAU:  # dấu là của chỗ đang để, không lùi theo bản sao lưu
                yield Path(t.path).relative_to(kho.goc).as_posix(), Path(t.path), False
    for b in _nao_ngoai():
        for t in kho.cac_tep(Path(b["thu_muc"])):
            yield f"ngoai/{b['ma']}/{Path(t.path).relative_to(b['thu_muc']).as_posix()}", Path(t.path), False


def _nao_ngoai() -> list[dict]:
    """Trợ lý mở từ một thư mục có sẵn trên máy."""
    return [
        b for b in kho.doc("", "SELECT ma, thu_muc FROM bo_nao WHERE thu_muc<>''") if not Path(b["thu_muc"]).is_relative_to(kho.goc)
    ]  # thư mục trợ lý nằm trong thư mục dữ liệu, đã có trong bản chụp rồi


def _nha_ngoai() -> list[Path]:
    """Trợ lý có tài liệu ở chỗ người dùng thấy."""
    return [p for p in (kho.goc / "tro-ly").glob("*") if cho_de.thu_muc_that(p)]


def _khuc(p: Path) -> Iterator[bytes]:
    with open(p, "rb") as f:
        while k := f.read(KHUC):
            yield k


def chup(vi: str, chi_so: bool = False) -> dict:
    """Chụp mọi thứ vào kho trong máy. Tệp có cỡ và giờ sửa như bản trước thì không đọc lại. Trả về phần tóm tắt."""
    with khoa_kho:
        k, luc = trong_may(), datetime.now().astimezone()
        cu = next((k.lay(b["ten"])["tep"] for b in k.cac_ban() if not b["chi_so"]), {})
        tep, bo_lai, moi = {}, [], 0
        for b in _nao_ngoai() if not chi_so else []:
            if not Path(b["thu_muc"]).is_dir():  # ổ đĩa chưa cắm: mang nguyên phần đã chụp lần trước sang, kẻo bản sao hết hạn mất theo
                tep |= {t: v for t, v in cu.items() if t.startswith(f"ngoai/{b['ma']}/")}
                bo_lai.append([b["thu_muc"], "không thấy thư mục, giữ phần đã chụp lần trước"])
        for nha in _nha_ngoai() if not chi_so else []:
            if not cho_de.con_do(nha):
                tep |= {t: v for t, v in cu.items() if t.startswith(f"tro-ly/{nha.name}/cong-viec/")}
                bo_lai.append([str(cho_de.thu_muc_that(nha)), "không thấy thư mục, giữ phần đã chụp lần trước"])
        tam = kho.goc / "tam" / f"chup-{kho.ma_moi()}.db"
        for ten, p, la_so in _nguon(chi_so):
            try:
                m = p.stat()
                if kho.chua_tai_ve(m):
                    bo_lai.append([ten, "còn nằm trên OneDrive, chưa tải về máy"])
                    continue
                c = cu.get(ten)
                if not la_so and c and c[1:] == [m.st_size, m.st_mtime_ns] and k._cho(c[0]).exists():
                    tep[ten] = c
                    continue
                if shutil.disk_usage(kho.goc).free < m.st_size + CHUA_LAI:
                    raise Loi(f"Ổ {kho.goc.drive} còn quá ít chỗ nên chưa sao lưu được.", "Dọn bớt ở trang Máy này rồi thử lại.", 507)
                if la_so:
                    tam.parent.mkdir(parents=True, exist_ok=True)
                    tam.unlink(missing_ok=True)
                    with closing(sqlite3.connect(p, timeout=15)) as tu, closing(sqlite3.connect(tam)) as den:
                        tu.backup(den)
                dau, co = k.them(_khuc(tam if la_so else p))
                tep[ten], moi = [dau, co, m.st_mtime_ns], moi + co
            except (OSError, sqlite3.Error) as e:
                if la_so:
                    raise Loi(f"Không chụp được sổ {ten}: {e}", "Thử lại sau vài phút.", 503) from e
                bo_lai.append([ten, "đang bị chương trình khác giữ"])
            finally:
                if la_so:
                    tam.unlink(missing_ok=True)
        ten = f"{luc:%Y-%m-%d_%H%M%S-%f}"  # tới phần triệu giây: hai lần chụp liền nhau vẫn xếp đúng thứ tự
        k.ghi_ban(
            ten,
            {
                "luc": luc.isoformat(timespec="seconds"),
                "vi": vi,
                "ban_code": vet.ban(),
                "chi_so": chi_so,
                "bo_lai": bo_lai[:500],
                "bo_nao": kho.doc("", "SELECT ma, ten, thu_muc FROM bo_nao") if tep else [],
                "tep": tep,
            },
        )
        return next(b for b in k.cac_ban() if b["ten"] == ten) | {"moi": moi}


def giu_lai(ds: list[dict], nay: datetime) -> set[str]:
    """Bản nào ở lại: bản hằng đêm theo tầng, bản người bấm hay bản trước khi khôi phục, cập nhật thì đủ 30 ngày, bản lúc mở máy thì ba bản. Bản đầy đủ mới nhất luôn ở lại."""
    giu, da, mo = set(), set(), 0
    for b in sorted(ds, key=lambda b: b["luc"], reverse=True):
        luc = datetime.fromisoformat(b["luc"])
        tuoi = (nay.date() - luc.date()).days
        if b["vi"] == "mo":
            mo += 1
            if mo <= 3 and tuoi <= NGAY:
                giu.add(b["ten"])
        elif b["vi"] == "dem":
            o = luc.date().isoformat() if tuoi < NGAY else f"{luc:%G-%V}"
            if tuoi <= TUAN and o not in da:
                da.add(o)
                giu.add(b["ten"])
        elif tuoi <= TUAN:
            giu.add(b["ten"])
    return giu | {b["ten"] for b in ds if not b["chi_so"] and b["luc"] == max(x["luc"] for x in ds if not x["chi_so"])}


def don(k: KhoLuu) -> int:
    with khoa_kho:
        return k.bot(giu_lai(k.cac_ban(), datetime.now().astimezone()))


def chep_ra(ten: str, ngoai: KhoLuu) -> int:
    """Chép một bản từ máy sang kho mã hoá, chỉ chép khối chưa có. Trả về số khối đã chép."""
    with khoa_kho:
        trong, so = trong_may(), 0
        d = trong.lay(ten)
        for dau, *_ in d["tep"].values():
            if not ngoai._cho(dau).exists():
                ngoai.them(trong.doc(dau))
                so += 1
        ngoai.ghi_ban(ten, d)
        return so


def nhan_ban_cu() -> int:
    """Bản kiểu cũ (`sao_luu/<ngày>/` chép thẳng tệp) đưa vào kho mới để cũng khôi phục được bằng nút."""
    k, so = trong_may(), 0
    for m in sorted(k.goc.glob("????-??-??")):
        if not (m / "he_thong.db").is_file():
            continue
        tep = {}
        for p in (p for p in m.rglob("*") if p.is_file()):
            dau, co = k.them(_khuc(p))
            tep[p.relative_to(m).as_posix()] = [dau, co, p.stat().st_mtime_ns]
        with closing(sqlite3.connect(f"file:{(m / 'he_thong.db').as_posix()}?mode=ro", uri=True)) as con:
            nao = [dict(zip(("ma", "ten", "thu_muc"), (*h, ""))) for h in con.execute("SELECT ma, ten FROM bo_nao")]
        k.ghi_ban(
            f"{m.name}_020000-cu",
            {
                "luc": datetime.fromisoformat(f"{m.name}T02:00:00").astimezone().isoformat(timespec="seconds"),
                "vi": "dem",
                "ban_code": "",
                "chi_so": True,
                "bo_lai": [],
                "bo_nao": nao,
                "tep": tep,
            },
        )
        shutil.rmtree(m)
        so += 1
    return so


# ---------- mở lại thử ----------
def _so_lanh(p: Path) -> None:
    with closing(sqlite3.connect(p)) as con:
        if (kq := con.execute("PRAGMA integrity_check").fetchone()[0]) != "ok":
            raise Loi(f"Sổ trong bản sao lưu bị hỏng: {kq[:200]}", ma=409)


def thu_mo(k: KhoLuu, ten: str) -> dict:
    """Đọc lại trọn một bản, so dấu từng tệp, mở thật từng sổ. Không đụng dữ liệu đang dùng."""
    d, dau_ = k.lay(ten), time.monotonic()
    cho = kho.goc / "tam" / f"thu-{kho.ma_moi()}"
    try:
        for t, (dau, _, luc) in d["tep"].items():
            if t == "he_thong.db" or re.fullmatch(r"bo_nao/\w+/so\.db", t):
                k.ra_tep(dau, cho / t, luc / 1e9)
                _so_lanh(cho / t)
            else:
                for _ in k.doc(dau):
                    pass
    finally:
        shutil.rmtree(cho, ignore_errors=True)
    return {"so_tep": len(d["tep"]), "giay": round(time.monotonic() - dau_, 1)}


# ---------- khôi phục ----------
def khoi_phuc(k: KhoLuu, ten: str, bo_nao: str = "") -> dict:
    """Đưa một trợ lý, hay cả máy khi `bo_nao` trống, về đúng một bản. Lúc này được chụp lại trước. Trả về {truoc, ghi, bo}.
    Chỉ tệp khác nhau mới bị ghi, tệp có sau bản đó bị bỏ. Tệp không vào được bản chụp trước khi khôi phục thì không bao giờ bị bỏ."""
    with khoa_kho:
        d = k.lay(ten)
        if bo_nao and f"bo_nao/{bo_nao}/so.db" not in d["tep"]:
            raise Loi("Bản sao lưu này không có trợ lý đó.", ma=404)
        if bo_nao and any(b["ma"] == bo_nao and not Path(b["thu_muc"]).is_dir() for b in _nao_ngoai()):
            raise Loi("Không thấy thư mục có sẵn của trợ lý này.", "Cắm lại ổ đĩa rồi khôi phục.", 409)
        if cho := next(
            (
                cho_de.thu_muc_that(p)
                for p in _nha_ngoai()
                if not cho_de.con_do(p) and (not bo_nao or kho.mot("", "SELECT 1 FROM tl_nha WHERE bo_nao=? AND cho=?", bo_nao, p.name))
            ),
            None,
        ):
            raise Loi(
                f"Không thấy thư mục tài liệu {cho}.",
                "Cắm lại ổ đĩa, hoặc vào Cài đặt, mục Tài liệu của Zero, chỉ lại chỗ mới. Rồi khôi phục.",
                409,
            )
        truoc = chup("truoc_khoi_phuc")
        cu = trong_may().lay(truoc["ten"])["tep"]
        tl = (
            next(
                (
                    f"tro-ly/{p.parent.name}/cong-viec/"
                    for b in d["bo_nao"]
                    if b["ma"] == bo_nao and (p := Path(b["thu_muc"])).parent.parent.name == "tro-ly"
                ),
                "",
            )
            if bo_nao
            else ""
        )  # tài liệu của trợ lý này nằm trong thư mục trợ lý
        nay = kho.mot("", "SELECT thu_muc FROM bo_nao WHERE ma=?", bo_nao) if tl else None
        tl_nay = (
            f"{Path(nay['thu_muc']).relative_to(kho.goc).as_posix()}/"
            if nay and nay["thu_muc"] and Path(nay["thu_muc"]).is_relative_to(kho.goc)
            else f"bo_nao/{bo_nao}/tep/"
        )  # đã tắt cách mới, hay sang máy khác: tệp về chỗ trợ lý đang mở
        cua = (lambda t: t.startswith((f"bo_nao/{bo_nao}/", f"ngoai/{bo_nao}/", *([tl] if tl else [])))) if bo_nao else (lambda t: True)
        so_gui = lambda t: (
            bool(re.match(r"tro-ly/[^/]+/canh-giu/", t)) and (kho.goc / "/".join(t.split("/")[:3]) / "so.jsonl").is_file()
        )  # sổ đã gửi chỉ dài ra: lùi về bản cũ thì thư đã gửi thành chưa gửi, rồi gửi hai lần
        noi = {
            b["ma"]: Path(b["thu_muc"])
            for b in [*d["bo_nao"], *kho.doc("", "SELECT ma, thu_muc FROM bo_nao")]
            if b["thu_muc"] and Path(b["thu_muc"]).is_dir()
        }

        def that(t: str) -> Path:
            if tl and t.startswith(tl):
                t = tl_nay + t.removeprefix(tl)
            _, ma, con = t.split("/", 2) if t.startswith("ngoai/") else ("", "", "")
            p = noi[ma] / con if ma in noi else kho.goc / "bo_nao" / ma / "tep" / con if ma else kho.goc / t
            if ".." in Path(t).parts or Path(t).is_absolute():
                raise Loi("Bản sao lưu có đường dẫn lạ.", ma=409)
            return p

        la_so = lambda t: t == "he_thong.db" or bool(re.fullmatch(r"bo_nao/\w+/so\.db", t))
        cho = kho.goc / "tam" / f"khoi-phuc-{kho.ma_moi()}"
        can = {
            t: v
            for t, v in d["tep"].items()
            if cua(t) and not so_gui(t) and (la_so(t) or cu.get(t, [""])[0] != v[0] or not that(t).exists())
        }
        if sum(v[1] for v in can.values()) > min(shutil.disk_usage(p).free for p in (kho.goc, *kho.viec_that())) - CHUA_LAI:
            raise Loi(f"Ổ {kho.goc.drive} không đủ chỗ để khôi phục.", "Dọn bớt ở trang Máy này rồi thử lại.", 507)
        try:
            for i, (t, v) in enumerate(can.items()):  # đọc ra hết, so dấu hết, rồi mới đụng dữ liệu đang dùng
                k.ra_tep(v[0], cho / str(i), v[2] / 1e9)
                if la_so(t):
                    _so_lanh(cho / str(i))
            ra = {t: cho / str(i) for i, t in enumerate(can)}
            if bo_nao and "he_thong.db" in d["tep"]:
                k.ra_tep(d["tep"]["he_thong.db"][0], cho / "he_thong", 0)
                _nhan_bo_nao(cho / "he_thong", bo_nao)
                for t in d["tep"]:  # sang máy mới: khoá ứng dụng của trợ lý này do chìa của các máy cũ giữ
                    if t == "khoa.bin" or t.startswith("khoa-cu/"):
                        k.ra_tep(d["tep"][t][0], cho / "chia", 0)
                        khoa_ung_dung.nhan_chia((cho / "chia").read_bytes())
            for t, p in ra.items():
                if la_so(t):
                    _truoc_khi_dung(p, t, noi)
            kho.thay_so({t.split("/")[1] if "/" in t else "": p for t, p in ra.items() if la_so(t)})
            for t, p in ra.items():
                if not la_so(t):
                    that(t).parent.mkdir(parents=True, exist_ok=True)
                    _dua(p, _mo_ghi(that(t)))
            for t in cu if not bo_nao else []:  # trợ lý tạo sau bản này
                if la_so(t) and t not in d["tep"]:
                    kho.thay_so({t.split("/")[1]: None})
            bo = (
                []
                if d["chi_so"]
                else [t for t in cu if cua(t) and not so_gui(t) and t not in d["tep"] and not la_so(t) and t != "khoa.bin"]
            )
            for t in bo:
                _mo_ghi(that(t)).unlink(missing_ok=True)
        finally:
            shutil.rmtree(cho, ignore_errors=True)
        return {"truoc": truoc["ten"], "ghi": len(ra), "bo": len(bo)}


def _mo_ghi(p: Path) -> Path:
    """Kho bản cũ của thư mục trợ lý là kho git, tệp trong đó chỉ đọc: Windows không cho xoá hay đè."""
    if p.is_file():
        p.chmod(stat.S_IWRITE | stat.S_IREAD)
    return p


def _dua(tu: Path, den: Path) -> None:
    """Đổi chỗ một nhát. Trợ lý ở ổ khác thì chép sang cạnh chỗ đến trước."""
    den = kho.that(den)  # `cong-viec` có khi là lối nối sang ổ khác
    if tu.drive.lower() == den.drive.lower():
        return kho.doi_cho(tu, den, cho=5)
    ben = den.with_name(f"~${kho.ma_moi()}")
    shutil.copy2(tu, ben)
    kho.doi_cho(ben, den, cho=5)


def _truoc_khi_dung(p: Path, t: str, noi: dict[str, Path]) -> None:
    """Sổ cũ sắp đưa vào dùng: việc tự chạy tắt, tin Telegram chưa gửi coi như đã gửi, kẻo làm lại việc đã làm sau lúc chụp."""
    with closing(sqlite3.connect(p)) as con:
        co = {h[0] for h in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if t == "he_thong.db":
            if "thu_muc" in {h[1] for h in con.execute("PRAGMA table_info(bo_nao)")}:
                for (ma,) in con.execute("SELECT ma FROM bo_nao WHERE thu_muc<>''").fetchall():
                    if ma not in noi:  # máy mới không có thư mục đó: tệp về nằm trong thư mục dữ liệu
                        con.execute("UPDATE bo_nao SET thu_muc='' WHERE ma=?", (ma,))
            for bang, cho in (
                ("tl_moi", "nguoi"),
                ("tl_nha", "cho"),
            ):  # thư mục trợ lý luôn nằm trong thư mục dữ liệu của máy đang chạy. Bản sao lưu cũ chỉ có bảng đầu
                if bang in co:
                    for ten, ma in con.execute(f"SELECT {cho}, bo_nao FROM {bang} WHERE bat>0").fetchall():
                        con.execute("UPDATE bo_nao SET thu_muc=? WHERE ma=?", (str(kho.goc / "tro-ly" / ten / "cong-viec"), ma))
            if "tl_cho" in co:
                for (cho,) in con.execute("SELECT cho FROM tl_cho").fetchall():
                    if not Path(cho).is_dir():  # chỗ để tài liệu của máy cũ
                        con.execute("DELETE FROM tl_cho")
        else:
            if "tg_di" in co:
                con.execute("UPDATE tg_di SET xong=1 WHERE xong=0")
            if "bv_dat" in co:
                con.execute(
                    "INSERT OR REPLACE INTO bv_dat(ten, gia) SELECT 'che_do_cu', ifnull((SELECT gia FROM bv_dat WHERE ten='che_do'), 'chay')"
                )  # để Bật lại đưa về đúng nấc cũ
                con.execute("INSERT INTO bv_dat(ten, gia) VALUES('che_do', 'tat') ON CONFLICT(ten) DO UPDATE SET gia='tat'")
        con.commit()


def _nhan_bo_nao(he_thong: Path, ma: str) -> None:
    """Trợ lý đã bị xoá hẳn hay đang ở thùng rác thì có lại trong danh sách, kèm những người còn đó."""
    if kho.ghi("", "UPDATE bo_nao SET xoa_luc='', cat=0 WHERE ma=?", ma):
        kho.ghi("", "UPDATE tl_nha SET doi_ten=1 WHERE bo_nao=?", ma)  # thư mục đang ở thùng rác thì `thu_muc.chay_nen` đưa về
        return
    with closing(sqlite3.connect(he_thong)) as con:
        con.row_factory = sqlite3.Row
        cu = dict(con.execute("SELECT * FROM bo_nao WHERE ma=?", (ma,)).fetchone())  # bản sao lưu cũ chưa có loại, hình, màu
        vai = con.execute("SELECT nguoi, vai FROM vai WHERE bo_nao=?", (ma,)).fetchall()
    kho.them("", "bo_nao", **{c: cu[c] for c in ("ma", "ten", "luc", "loai", "hinh", "mau") if c in cu})
    for n, v in vai:
        if kho.mot("", "SELECT 1 FROM nguoi WHERE ma=?", n):
            kho.ghi("", "INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,?)", n, ma, v)
    if not kho.mot("", "SELECT 1 FROM vai WHERE bo_nao=?", ma) and (chu := kho.mot("", "SELECT ma FROM nguoi WHERE la_chu=1")):
        kho.ghi(
            "", "INSERT INTO vai(nguoi, bo_nao, vai) VALUES(?,?,'quan_ly')", chu["ma"], ma
        )  # máy mới, người của máy cũ không có ở đây: Chủ nhận, không thì chẳng ai thấy trợ lý này


def tra_so(ten: str) -> None:
    """Chỉ trả các sổ về một bản trong máy, dùng lúc chưa nơi nào mở sổ: bản mới của Zero không chạy được nên về bản cũ."""
    k, cho = trong_may(), kho.goc / "tam" / f"tra-{kho.ma_moi()}"
    ra = {}
    for i, (t, v) in enumerate(k.lay(ten)["tep"].items()):
        if t == "he_thong.db" or re.fullmatch(r"bo_nao/\w+/so\.db", t):
            k.ra_tep(v[0], cho / str(i), v[2] / 1e9)
            ra[t.split("/")[1] if "/" in t else ""] = cho / str(i)
    kho.thay_so(ra)
    shutil.rmtree(cho, ignore_errors=True)


def trai_so(ten: str, den: Path) -> None:
    """Đặt các sổ và chìa của một bản trong máy vào một thư mục khác, để bản mới của Zero mở thử."""
    k = trong_may()
    for t, v in k.lay(ten)["tep"].items():
        if t in ("he_thong.db", "khoa.bin") or re.fullmatch(r"bo_nao/\w+/so\.db", t):
            k.ra_tep(v[0], den / t, v[2] / 1e9)
