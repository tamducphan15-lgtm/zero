"""Giữ cho thư mục trợ lý không hỏng được vì lỡ tay: sổ đã gửi và kho bản cũ có bản thứ hai ở `<dữ liệu>/du-phong/<mã người>` (thư mục ẩn, tên không giống `tro-ly` để không ai xoá chung một lượt), và mỗi lần dùng thì soát, thiếu đâu dựng lại đó.

Sổ chỉ dài ra. Thấy sổ ngắn hơn bản thứ hai là có chuyện: gộp lại, không bao giờ chép đè. Mất sổ thì Zero quên thư đã gửi rồi gửi lần hai."""

import contextlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path

from . import cho_de, kho, kho_git, may, nhat_ky
from .loi import Loi

if os.name == "nt":
    import msvcrt
else:
    import fcntl

KHUC, SO_HET, CHO_SO = 65536, 20_000_000, 10  # byte so ở mỗi đầu sổ, byte còn so hết cả sổ; giây đợi chương trình khác nhả sổ
_khoa: dict[str, threading.Lock] = {}


def cho_giu(nha: Path) -> Path | None:
    """Chỗ để bản thứ hai. None là thư mục này không phải của người dùng nào."""
    return kho.goc / "du-phong" / nha.name if nha.parent == kho.goc / "tro-ly" else None


@contextlib.contextmanager
def _khoa_so(canh: Path) -> Iterator[None]:
    """Đúng cái khoá mà `canh.py` giữ khi ghi sổ, nên không ghi chồng lên nhau. Mỗi lần nó giữ chừng vài mili giây."""
    han = time.monotonic() + CHO_SO
    with open(canh / ".khoa-so", "a") as f:
        while True:
            try:
                if os.name == "nt":
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() > han:
                    raise Loi("Sổ đã gửi đang bị chương trình khác giữ.", "Đợi một lát rồi thử lại. Vẫn vậy thì mở lại máy.", 503) from None
                time.sleep(0.01)
        yield


def _co(p: Path) -> int:
    try:
        return p.stat().st_size
    except OSError:
        return 0


def _noi_tiep(chinh: Path, hai: Path, co: int) -> bool:
    """`co` byte đầu của sổ chính đúng là bản thứ hai. Sổ rất lớn thì chỉ so hai đầu."""
    if co <= SO_HET:
        with open(chinh, "rb") as f:
            return f.read(co) == hai.read_bytes()
    with open(chinh, "rb") as a, open(hai, "rb") as b:
        if a.read(min(KHUC, co)) != b.read(KHUC):
            return False
        for f in (a, b):
            f.seek(max(0, co - KHUC))
        return a.read(min(KHUC, co)) == b.read()


def giu_so(nha: Path) -> bool:
    """Chép phần sổ mới sang bản thứ hai. Đúng là sổ chính vừa bị mất, bị cắt hay bị sửa, và đã được gộp lại."""
    if not (giu := cho_giu(nha)) or not (nha / "canh-giu").is_dir():
        return False
    chinh, hai = nha / "canh-giu" / "so.jsonl", giu / "so.jsonl"
    if not giu.is_dir():
        giu.mkdir(parents=True)
        may.giau(giu.parent)
    with _khoa_so(nha / "canh-giu"):
        co_c, co_h = _co(chinh), _co(hai)
        if co_c >= co_h and (not co_h or _noi_tiep(chinh, hai, co_h)):
            if co_c > co_h:
                with open(chinh, "rb") as a, open(hai, "ab") as b:
                    a.seek(co_h)
                    shutil.copyfileobj(a, b)
            return False
        cu = hai.read_bytes()
        co = {
            _viec_cua(d) for d in cu.split(b"\n")
        }  # một việc chỉ có một dòng cho mỗi bước: dòng cùng việc mà khác chữ là bị sửa tay, theo bản thứ hai
        moi = [d for d in (chinh.read_bytes().split(b"\n") if co_c else []) if d.strip() and _viec_cua(d) not in co]
        het = cu + (b"" if cu.endswith(b"\n") else b"\n") + b"".join(d + b"\n" for d in moi)
        for p in (chinh, hai):
            tam = p.with_name("so.jsonl.moi")
            tam.write_bytes(het)
            kho.doi_cho(tam, p, cho=5)
        return True


def _viec_cua(dong: bytes) -> object:
    """Dòng này nói về bước nào của việc nào. Dòng không đọc được thì là chính nó."""
    try:
        d = json.loads(dong)
        return (d["ma"], d["buoc"]) if d.get("ma") else (d.get("luc"), d.get("phien"), d["buoc"])
    except (ValueError, KeyError, TypeError, AttributeError):
        return dong


DA_XOA = "(đã xoá theo yêu cầu)"


def xoa_loi_khach(nha: Path, trung: Callable[[dict], bool]) -> None:
    """Khách xin xoá dữ liệu: ở các dòng của họ trong sổ, tên, lời nhắn, tệp thành `DA_XOA`, còn giờ, ai bấm, mã thì giữ. Sửa cả bản thứ hai trong một lần khoá, bản đó trước: đứt giữa chừng thì `giu_so` gộp theo nó, lời cũ không về được. `trung`: dòng nào phải xoá, chỉ được hỏi về dòng của khách."""
    if not (nha / "canh-giu" / "so.jsonl").is_file():
        return

    def sach(dong: bytes) -> bytes:
        try:
            d = json.loads(dong)
            if not d["phien"].startswith("khach-") or not trung(d):
                return dong
        except (ValueError, KeyError, TypeError, AttributeError):
            return dong
        if "vao" in d:
            d |= {
                "vao": {"to": DA_XOA, "kenh": d["vao"].get("kenh", ""), "body": DA_XOA, "files": [DA_XOA] if d["vao"].get("files") else []},
                "nho": "",
            }
        elif "chu" in d:
            d["chu"] = DA_XOA
        return json.dumps(d, ensure_ascii=False).encode()

    with _khoa.setdefault(nha.name, threading.Lock()):
        giu_so(nha)
        with _khoa_so(nha / "canh-giu"):
            for p in filter(None, ((giu := cho_giu(nha)) and giu / "so.jsonl", nha / "canh-giu" / "so.jsonl")):
                tam = p.with_name("so.jsonl.moi")
                tam.write_bytes(b"\n".join(map(sach, p.read_bytes().split(b"\n"))))
                kho.doi_cho(tam, p, cho=5)


def so_bi_ngan(nha: Path) -> bool:
    giu = cho_giu(nha)
    return bool(giu) and _co(nha / "canh-giu" / "so.jsonl") < _co(giu / "so.jsonl")


# ---------- kho bản cũ ----------
def _dau_kho(g: Path) -> str:
    """Mã của lần chụp mới nhất, trống là kho không dùng được."""
    try:
        nhanh = (g / "HEAD").read_text("utf-8").strip().removeprefix("ref: ")
        if (g / nhanh).is_file():
            ma = (g / nhanh).read_text("utf-8").strip()
        else:
            ma = next((d.split()[0] for d in (g / "packed-refs").read_text("utf-8").splitlines() if d.endswith(" " + nhanh)), "")
        return ma if re.fullmatch(r"[0-9a-f]{40}", ma) else ""
    except OSError:
        return ""


def _git(g: Path, *a: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--git-dir", str(g), *a], capture_output=True, timeout=120, env=kho_git.bien_sach(), creationflags=may.AN)


def _co_lan_chup(g: Path, ma: str) -> bool:
    return bool(ma) and not _git(g, "cat-file", "-e", ma + "^{tree}").returncode


def _dem(g: Path) -> int:
    return sum(1 for m in kho.cac_tep(g / "objects") if not m.name.startswith("tmp_"))


def _lanh(g: Path) -> bool:
    """Từ lần chụp mới nhất đi ngược về, không thiếu mảnh nào."""
    return bool(_dau_kho(g)) and not _git(g, "fsck", "--connectivity-only", "--no-dangling", "--no-progress").returncode


def _chep_kho(tu: Path, den: Path) -> None:
    """Đưa mọi thứ `den` còn thiếu từ `tu` sang, đầu nhánh sau cùng: đứt giữa chừng thì `den` vẫn trỏ tới lần chụp cũ còn đủ."""
    ma, nhanh = (
        _dau_kho(tu),
        (tu / "HEAD").read_text("utf-8").strip().removeprefix("ref: "),
    )  # đọc trước khi chép: harness chụp xen vào thì lần chụp đó để lần sau
    for m in kho.cac_tep(tu / "objects"):
        dich = den / Path(m.path).relative_to(tu)
        if not dich.exists() and not m.name.startswith("tmp_"):
            dich.parent.mkdir(parents=True, exist_ok=True)
            tam = dich.with_name("tmp_" + kho.ma_moi())
            shutil.copyfile(m.path, tam)
            tam.replace(dich)
    (den / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    for ten in ("config", "description", "info/exclude", "packed-refs", "HEAD"):
        if (tu / ten).is_file():
            (den / ten).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(tu / ten, den / ten)
    for p in (tu / "refs" / "heads").glob("truoc-*"):
        shutil.copyfile(p, den / "refs" / "heads" / p.name)
    (den / nhanh).parent.mkdir(parents=True, exist_ok=True)
    (den / nhanh).write_text(ma + "\n", "utf-8", newline="\n")


def giu_kho(nha: Path) -> bool:
    """Chép lần chụp mới sang bản thứ hai. Đúng là kho chính vừa bị mất hay hỏng, và đã được dựng lại từ bản thứ hai."""
    if not (giu := cho_giu(nha)) or not (nha / "canh-giu").is_dir():
        return False
    chinh, hai, so = (
        nha / "canh-giu" / "kho.git",
        giu / "kho.git",
        giu / "so-manh",
    )  # so-manh: lần chép trước mỗi kho có mấy mảnh. Ít đi là có người xoá, hay git vừa dồn lại
    a, b = _dau_kho(chinh), _dau_kho(hai)
    da_a, da_b = map(int, so.read_text("utf-8").split()) if so.is_file() else (0, 0)
    dem_a, dem_b = _dem(chinh), _dem(hai)
    if a and a == b and dem_a >= da_a and dem_b >= da_b:
        return False
    hai_lanh = bool(b) and (dem_b >= da_b or _lanh(hai))
    if hai_lanh and (
        not _co_lan_chup(chinh, a) or not _co_lan_chup(chinh, b) or dem_a < da_a and not _lanh(chinh)
    ):  # kho chính hỏng, hay là một kho mới tinh không có lịch sử cũ
        (chinh / "index").unlink(missing_ok=True)
        if a and a != b and _lanh(chinh):  # các lần chụp từ lúc mất tới giờ vẫn phải tra được
            (chinh / "refs" / "heads" / f"truoc-{a[:12]}").write_text(a + "\n", "utf-8", newline="\n")
        _chep_kho(hai, chinh)
        so.write_text(f"{_dem(chinh)} {_dem(hai)}", "utf-8")
        return True
    if a and _co_lan_chup(chinh, a):
        _chep_kho(chinh, hai)
        so.write_text(f"{_dem(chinh)} {_dem(hai)}", "utf-8")
    return False


def chep(nha: Path, chi_so: bool = False) -> None:
    """Hỏng thì vào nhật ký, câu trả lời đã xong không mất vì chuyện này. `chi_so`: vừa gửi xong một thứ, chép ngay phần sổ."""
    try:
        with _khoa.setdefault(nha.name, threading.Lock()):
            giu_so(nha)
            if not chi_so:
                giu_kho(nha)
    except (OSError, Loi, subprocess.SubprocessError):
        nhat_ky.log.exception("Chưa chép được bản thứ hai của thư mục trợ lý")


# ---------- soát, dựng lại ----------
def _la_nha_nay(p: Path, giu: Path) -> bool:
    """Thư mục này chính là thư mục trợ lý đó bị đổi tên. Một bản sao người dùng chép ra từ trước thì sổ và kho của nó cũ hơn bản thứ hai."""
    so = p / "canh-giu" / "so.jsonl"
    try:
        co = _co(giu / "so.jsonl")
        return (
            0 < co <= _co(so)
            and _noi_tiep(so, giu / "so.jsonl", co)
            and _dau_kho(p / "canh-giu" / "kho.git") == _dau_kho(giu / "kho.git")
            and (p / "cong-viec").is_dir()
            and _la_ban_moi_nhat(p / "cong-viec", giu / "kho.git")
        )
    except OSError:
        return False


def _la_ban_moi_nhat(viec: Path, g: Path) -> bool:
    """Thư mục tài liệu này không cũ hơn lần chụp cuối: đủ mọi tệp, chỗ nào khác thì sửa sau lần chụp đó."""
    tam = kho.goc / "tam" / f"chi-muc-{kho.ma_moi()}"
    tam.parent.mkdir(exist_ok=True)
    git = lambda *a: subprocess.run(
        [
            "git",
            "--git-dir",
            str(g),
            "--work-tree",
            str(viec),
            "-c",
            "core.quotepath=off",
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.longpaths=true",
            *a,
        ],
        cwd=viec,
        capture_output=True,
        timeout=120,  # noqa: E731
        env=kho_git.bien_sach() | {"GIT_INDEX_FILE": str(tam)},
        creationflags=may.AN,
    )
    try:
        luc = git("log", "-1", "--format=%ct").stdout
        if git("read-tree", "HEAD").returncode or not luc.strip():
            return False
        git("update-index", "-q", "--refresh")
        for d in git("diff-files", "--name-status").stdout.decode("utf-8", "replace").split("\n"):
            if d and (
                d[0] == "D" or (viec / d.split("\t", 1)[1]).stat().st_mtime < int(luc) + 2
            ):  # git ghi giờ tròn giây. Không chắc thì coi là bản cũ: dựng từ kho và để nguyên thư mục kia, không mất gì
                return False
        return True
    finally:
        tam.unlink(missing_ok=True)


def canh_con_nguyen(canh: Path) -> bool:
    """Đủ tệp, đúng bản, và cài đặt của Claude Code gọi đúng lớp canh ở đây chứ không phải của trợ lý khác hay máy khác."""
    from .mang.thu_muc import NEN

    goc = NEN / "cong-viec" / "_skill" / "mac-dinh"
    try:
        goi = re.findall(r'"([^"]*canh\.py)"', (canh.parent / "cong-viec" / ".claude" / "settings.json").read_text("utf-8"))
        return (
            set(goi) == {(canh.resolve() / "canh.py").as_posix()}
            and (canh / "canh.py").read_bytes() == (NEN / "canh-giu" / "canh.py").read_bytes()
            and (canh / "ban-goc" / "CLAUDE.md").is_file()
            and all((canh / f"{x}{'.py' if os.name == 'nt' else ''}").is_file() for x in ("so", "lay-lai"))
            and all(
                _co(canh / "ban-goc" / "_skill" / "mac-dinh" / Path(m.path).relative_to(goc)) == m.stat().st_size for m in kho.cac_tep(goc)
            )
        )
    except OSError:
        return False


def _trong_tron(viec: Path, ngoai: bool) -> bool:
    """Tài liệu đã bị xoá hết. Ở chỗ người dùng thấy thì xoá bằng Explorer vẫn sót các thư mục ẩn của máy."""
    return not (any(m.name not in cho_de.AN for m in viec.iterdir()) if ngoai else any(True for _ in kho.cac_tep(viec)))


def tra_tai_lieu(nha: Path) -> int:
    """Cả `cong-viec/` không còn: đưa mọi tệp về theo lần chụp cuối. Trả về số tệp."""
    viec, g = nha / "cong-viec", nha / "canh-giu" / "kho.git"
    viec.mkdir(parents=True, exist_ok=True)
    if not _co_lan_chup(g, _dau_kho(g)):
        return 0
    (g / "index").unlink(missing_ok=True)
    subprocess.run(
        [
            "git",
            "--git-dir",
            str(g),
            "--work-tree",
            str(viec),
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.longpaths=true",
            "checkout",
            "-f",
            "HEAD",
            "--",
            ".",
        ],
        cwd=viec,
        capture_output=True,
        timeout=300,
        env=kho_git.bien_sach(),
        creationflags=may.AN,
    )
    return sum(1 for m in kho.cac_tep(viec) if not kho.cua_nha(Path(m.path)))


def _tra_quy_dinh(nha: Path) -> bool:
    """Quy định chung thì không ai xoá được trong Zero. Mất là lỡ tay, và để bộ cài đặt bản mẫu vào đó là mất hẳn."""
    p, g = nha / "cong-viec" / "QUY-DINH.md", nha / "canh-giu" / "kho.git"
    if p.exists() or not (nha / "cong-viec").is_dir():
        return False
    for ma in (
        _git(g, "log", "-n", "2", "--format=%H", "--", "QUY-DINH.md").stdout.decode().split()
    ):  # lần chụp mới nhất có khi đã ghi là mất
        if not (r := _git(g, "cat-file", "blob", f"{ma}:QUY-DINH.md")).returncode:
            p.write_bytes(r.stdout)
            return True
    return False


def soat(ma: str, cai) -> list[str]:
    """Thư mục trợ lý của người này thiếu gì thì dựng lại, trả về lời kể cho người dùng. `cai()`: chạy bộ cài, trả về đúng khi đó là do Zero vừa lên bản mới. Còn đủ thì mất vài mili giây."""
    try:
        return _soat(ma, cai)
    except OSError as e:
        nhat_ky.log.exception("Chưa dựng lại được thư mục trợ lý")
        raise Loi(
            "Thư mục trợ lý vừa bị đổi tên hay xoá, mà còn tệp trong đó đang mở nên Zero chưa đặt lại được.",
            "Đóng Word, Excel hay cửa sổ đang mở thư mục đó rồi thử lại.",
            409,
        ) from e


def _soat(ma: str, cai) -> list[str]:
    nha = kho.goc / "tro-ly" / ma
    giu, viec, canh = cho_giu(nha), nha / "cong-viec", nha / "canh-giu"
    with _khoa.setdefault(ma, threading.Lock()):
        ke, can_cai = [], False
        if not (giu / "so.jsonl").is_file():  # chưa từng dùng
            return []
        if not viec.is_dir() and not canh.is_dir():
            anh_em = [p for p in nha.parent.iterdir() if p.is_dir() and p != nha and _la_nha_nay(p, giu)] if nha.parent.is_dir() else []
            if len(anh_em) == 1:
                if nha.exists():  # còn sót vài tệp lẻ như desktop.ini
                    kho.doi_cho(nha, nha.with_name(f"{ma}-sot-{kho.ma_moi()}"), cho=5)
                kho.doi_cho(anh_em[0], nha, cho=5)
                ke.append(f"Thư mục trợ lý bị đổi tên thành {anh_em[0].name}, Zero đã đặt lại tên cũ")
        if not canh.is_dir():
            canh.mkdir(parents=True)
            can_cai = True
            ke.append("Phần Zero tự giữ bị xoá, đã dựng lại")
        kho_hong, so_hong = giu_kho(nha), giu_so(nha)
        if so_hong and not can_cai:
            ke.append("Sổ đã gửi bị mất một phần, đã lấy lại đủ")
        if kho_hong and not can_cai:
            ke.append("Kho bản cũ bị xoá, đã lấy lại")
        ngoai = may.la_loi_noi(viec)
        if (trong := viec.is_dir() and _trong_tron(viec, ngoai)) and not ngoai:  # đang mở lúc bị xoá: Windows để lại mấy thư mục rỗng
            shutil.rmtree(viec, ignore_errors=True)
        if trong or not viec.is_dir():
            can_cai = True
            doi = (
                None
                if ngoai
                else next(
                    (
                        p
                        for p in nha.iterdir()
                        if p.is_dir() and p != canh and (p / "_skill").is_dir() and _la_ban_moi_nhat(p, canh / "kho.git")
                    ),
                    None,
                )
            )
            if doi:
                kho.doi_cho(doi, viec, cho=5)
                ke.append(f"Thư mục tài liệu bị đổi tên thành {doi.name}, Zero đã đặt lại tên cũ")
            else:
                ke.append(f"Thư mục tài liệu bị xoá, Zero đã lấy lại {tra_tai_lieu(nha)} tệp")
        if _tra_quy_dinh(nha):
            ke.append("Tệp quy định chung bị xoá, đã lấy lại")
        if can_cai or not canh_con_nguyen(canh):
            if not cai() and not can_cai:
                ke.append("Phần Zero tự giữ bị sửa, đã trả lại như cũ")
        return ke


def can_nguyen(nha: Path) -> None:
    """Ngay trước khi hỏi cổng gửi: sổ mà ngắn đi giữa chừng thì gộp lại đã, không thì không gửi."""
    if so_bi_ngan(nha):
        try:
            giu_so(nha)
        except OSError as e:
            raise Loi("Sổ đã gửi đang hỏng nên Zero chưa gửi gì.", "Mở lại Zero để nó tự sửa.", 503) from e
