"""Dời cả Zero, phần mềm lẫn dữ liệu, vào một thư mục (`may.goc_zero`). Zero không dời được chính nó khi đang chạy, nên tệp này chạy riêng, bằng bộ Python của bản cũ, sau khi Zero đã tắt.

Bản cũ không bị sửa một byte nào ngoài `doi-nha.json`. Đứt ở đâu thì bấm biểu tượng Zero là bản cũ mở lại, tự dọn phần dở ở chỗ mới. Chỉ một dòng `buoc: xong` trong tệp đó quyết định bản nào là thật:
có nó thì bản cũ mở lên là chuyển thẳng sang bản mới. Bản cũ nằm yên tới lần mở Zero thứ hai ở chỗ mới.

Tài liệu của từng trợ lý đã được `cho_de.doi` đưa ra thư mục Zero trước đó, từng trợ lý một, lúc Zero còn chạy."""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import traceback
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, suppress
from pathlib import Path

from . import cai_dat, canh, cho_de, goc_zero, khoa, kho, may, nhat_ky
from .loi import Loi

SO, DAU_DO, CHO_NAY = "doi-nha.json", "dang-doi.json", "cho-nay.json"
TRAN_GOC = 80  # bản cập nhật bày ra trong `du-lieu/tam` còn sâu hơn bản đang chạy chừng 170 chữ
CHO_TRA_LOI = 180  # giây: Zero ở chỗ mới phải trả lời được trong chừng này
BO_MA = (".venv", "cho-du-lieu.txt")  # `.venv` nhớ đường dẫn đầy đủ nên dựng lại, từ kho `.uv-cache` chép theo nên không cần mạng
BO_DL = (
    "tam",
    "man-hinh.log",
    SO,
    "thu-vien/python",
    "thu-vien/san-sang",
    "cong-cu/npm",
    "cong-cu/uv",
)  # tải lại được. Python cách ly phải dựng lại để Windows cấp quyền đọc ở chỗ mới
UV = "UV_PYTHON_INSTALL_DIR"


def doc(goc: Path, ten: str = SO) -> dict:
    try:
        return json.loads((goc / ten).read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def ghi(goc: Path, d: dict, ten: str = SO) -> None:
    tam = goc / f"{ten}.dang"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    kho.doi_cho(tam, goc / ten, cho=5)


# ---------- chỗ mới dùng được không ----------
def _bo(t: str, bo: tuple[str, ...]) -> bool:
    return any(t == b or t.startswith(b + "/") for b in bo) or "__pycache__" in t.split("/")


def _ke(goc: Path, bo: tuple[str, ...]) -> dict[str, int]:
    """{đường dẫn: cỡ} của những gì sẽ chép."""
    return {t: e.stat().st_size for t, e, loai in cho_de._di(goc) if loai == "tep" and not _bo(t, bo)}


def _noi_duoc(goc: Path) -> bool:
    """Tạo được thư mục khi đi qua lối nối. Ổ FAT không có lối nối, còn trong AppData thì có lúc nối được mà Windows không cho tạo gì qua đó."""
    dich, noi = (goc / f".thu-{kho.ma_moi()}" for _ in range(2))
    dich.mkdir()
    try:
        may.noi_thu_muc(noi, dich)
        (noi / "x").mkdir()
        return True
    except OSError:
        return False
    finally:
        if may.la_loi_noi(noi):
            may.go_loi_noi(noi)
        cho_de.xoa_cay(dich)


def xem_cho(goc: Path, ma: Path, dl: Path) -> int:
    """Chỗ này nhận được cả Zero không. Không thì ném lỗi nói vì sao, được thì trả về số phút Zero sẽ nghỉ."""
    ht = goc / may.HE_THONG
    if may.goc_zero() == goc:
        raise Loi("Zero đang ở đúng chỗ này rồi.", ma=409)
    if dv := may.dam_may(goc):
        raise Loi(
            f"{goc} đang tự tải lên {dv}. Sổ của Zero để ở đó dễ hỏng.", "Chọn chỗ khác, như ngay trong ổ D hay thư mục tên bạn.", 409
        )
    if ht.exists() and doc(ht, DAU_DO).get("tu") != str(dl) and any(ht.iterdir()):
        raise Loi(f"Ở {goc} đã có một thư mục {may.HE_THONG} khác.", "Chọn chỗ khác, hoặc xem thư mục đó còn cần không rồi xoá đi.", 409)
    if len(str(goc)) > TRAN_GOC:
        raise Loi("Đường dẫn chỗ này dài quá, Windows không mở được các tệp nằm sâu bên trong.", "Chọn chỗ ngắn hơn, như D:\\.", 409)
    ma_, dl_ = _ke(ma, BO_MA[1:]), _ke(dl, BO_DL)
    for x, ke in ((ht / "ma", ma_), (ht / "du-lieu", dl_)):
        if may.WIN and ke and (sau := max(ke, key=len)) and len(str(x)) + 1 + len(sau) > may.TRAN_DUONG:
            raise Loi(
                f"Để ở đây thì có tệp dài quá {may.TRAN_DUONG} chữ, Windows không mở được: {Path(sau).name}.",
                "Chọn chỗ ngắn hơn, như D:\\.",
                409,
            )
    if not _noi_duoc(goc):
        raise Loi(
            f"Windows không cho nối thư mục ở {goc} nên không để Zero ở đó được.", "Chọn một ổ trong máy, đừng chọn trong AppData.", 409
        )
    tong = sum(ma_.values()) + sum(dl_.values())
    if (con := cho_de.cho_trong(goc)) < tong + cho_de.CHUA_LAI:
        raise Loi(
            f"Ổ {goc.drive or goc} không đủ chỗ: cần {cho_de.gb(tong + cho_de.CHUA_LAI)}, còn {cho_de.gb(con)}.",
            "Dọn bớt ổ đó hoặc chọn ổ khác.",
            507,
        )
    return 2 + (len(ma_) + len(dl_)) // 15000 + tong // (40 * 2**20 * 60)


# ---------- chép ----------
def _chep(tu: Path, den: Path, bo: tuple[str, ...]) -> None:
    """Chép rồi đọc lại bản chép, so từng dấu nội dung. Lối nối giữ nguyên là lối nối."""
    tep, truoc = [], _ke(tu, bo)
    den.mkdir(parents=True, exist_ok=True)
    for t, e, loai in cho_de._di(tu):
        if _bo(t, bo):
            continue
        if loai == "thu_muc":
            (den / t).mkdir(parents=True, exist_ok=True)
        elif loai == "noi":
            may.noi_thu_muc(den / t, may.dau_kia(Path(e.path)))
        else:
            tep.append(t)

    def mot(t: str) -> str:
        """Trống là bản chép đúng như gốc."""
        dau = cho_de._bam(tu / t, lambda n: None, den / t)
        shutil.copystat(tu / t, den / t)
        return "" if (den / t).stat().st_size == truoc.get(t) and cho_de._bam(den / t, lambda n: None) == dau else t

    with ThreadPoolExecutor(8) as nhom:  # hàng chục nghìn tệp nhỏ: phần lớn thời gian là đợi ổ đĩa
        sai = [*filter(None, nhom.map(mot, tep)), *(truoc.keys() - set(tep))]
    if sai:
        raise Loi(f"Chép xong mà {sai[0]} không khớp bản gốc.")


# ---------- sửa đường dẫn ----------
def _thay(chu: str, cap: list[tuple[str, str]]) -> str:
    """Đường dẫn nằm trong thư mục cũ thành đường dẫn ở chỗ mới, giữ nguyên kiểu gạch chéo. Chữ khác thì để yên."""
    thap = os.path.normcase(chu)
    for cu, moi in cap:
        if (thap + os.sep).startswith(os.path.normcase(cu) + os.sep):
            ra = moi + chu[len(cu) :]
            return ra.replace("\\", "/") if "/" in chu[: len(cu)] else ra
    return chu


def _sau(vat, cap: list[tuple[str, str]]):
    if isinstance(vat, dict):
        return {k: _sau(v, cap) for k, v in vat.items()}
    if isinstance(vat, list):
        return [_sau(v, cap) for v in vat]
    if not isinstance(vat, str):
        return vat
    if vat[:1] in ("{", "["):
        with suppress(ValueError):
            moi = _sau(cu := json.loads(vat), cap)
            return vat if moi == cu else json.dumps(moi, ensure_ascii=False)
    return _thay(vat, cap)


def _sua_so(so: Path, cap: list[tuple[str, str]]) -> None:
    """Mọi ô trong một sổ, kể cả ô mã hoá: thư mục trợ lý, cây mã của phiên code, chỗ đăng nhập của Zalo..."""

    def o(v):
        if isinstance(v, bytes):
            with suppress(Exception):  # hình, tệp, dấu: không phải thứ `khoa` mã hoá
                moi = _sau(cu := khoa.mo(v), cap)
                return v if moi == cu else khoa.ma_hoa(moi)
            return v
        return _sau(v, cap)

    with closing(sqlite3.connect(so)) as con:
        for _, bang, loai, *_ in con.execute("PRAGMA main.table_list").fetchall():
            for cot in (
                [c[1] for c in con.execute(f'PRAGMA table_info("{bang}")')] if loai == "table" and not bang.startswith("sqlite_") else []
            ):
                for (v,) in con.execute(f"""SELECT DISTINCT "{cot}" FROM "{bang}" WHERE typeof("{cot}") IN ('text', 'blob')""").fetchall():
                    if (m := o(v)) != v:
                        con.execute(f'UPDATE "{bang}" SET "{cot}"=? WHERE "{cot}"=?', (m, v))
        if so.name == "he_thong.db":
            con.execute(
                "UPDATE tl_nha SET ban=''"
            )  # mở lên là bộ cài chạy lại cho từng trợ lý: `.claude/settings.json` và lệnh của lớp canh ghi đường dẫn đầy đủ
        con.commit()


def sua_duong(dl: Path, cap: list[tuple[str, str]]) -> None:
    """Đưa mọi đường dẫn đầy đủ trong dữ liệu ở `dl` sang chỗ mới. Chạy lại bao nhiêu lần cũng vậy."""
    for so in (dl / "he_thong.db", *dl.glob("bo_nao/*/so.db")):
        _sua_so(so, cap)
    for so in dl.glob("du-phong/*/noi.json"):
        so.write_text(json.dumps(_sau(json.loads(so.read_text("utf-8")), cap), ensure_ascii=False), "utf-8")
    for t, e, loai in list(cho_de._di(dl)):
        if loai == "noi" and str(moi := Path(_thay(str(cu := may.dau_kia(Path(e.path))), cap))) != str(cu):
            may.go_loi_noi(Path(e.path))
            may.noi_thu_muc(Path(e.path), moi)
    for g in dl.glob("cay_code/*/.git"):  # cây mã của phiên code: kho của người dùng nhớ nó nằm đâu
        subprocess.run(["git", "worktree", "repair"], cwd=g.parent, capture_output=True, creationflags=may.AN)
    ghi(dl, {"goc": str(dl)}, CHO_NAY)


# ---------- chương trình đứng ngoài ----------
def _bien(ma: Path) -> dict:
    """Biến môi trường như khi bấm `Zero.cmd` ở `ma`, bỏ những gì của bản đang chạy."""
    ra = {k: v for k, v in os.environ.items() if k not in ("ZERO_GOC", "ZERO_CMD", "ZERO_TU_MO", "VIRTUAL_ENV", "UV_CACHE_DIR", UV)}
    return ra | {UV: str(ma.parent / "du-lieu/cong-cu/python")} if ma.parent.name == may.HE_THONG else ra


def _uv(ma: Path) -> str:
    return next(
        (
            str(p)
            for p in (ma.with_name("du-lieu") / "cong-cu" / ("uv.exe" if may.WIN else "uv"), Path(os.environ.get("UV", "?")))
            if p.is_file()
        ),
        "uv",
    )


def _dung_venv(ma: Path) -> None:
    for mang in (["--offline"], []):
        r = subprocess.run(
            [_uv(ma), "sync", "--locked", "-q", "--no-dev", *mang],
            cwd=ma,
            env=_bien(ma),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            creationflags=may.AN,
            timeout=1800,
        )
        if not r.returncode:
            return
    raise Loi(f"Chưa chuẩn bị được thư viện ở chỗ mới: {r.stderr.decode('utf-8', 'replace').strip()[-300:]}")


def thu(dl: Path) -> int:
    """Chạy bằng bộ Python ở chỗ mới: mở mọi sổ, dựng trang, từng trợ lý thấy tài liệu và lớp canh. Không chạy việc nào."""
    from starlette.testclient import TestClient

    from . import chu_nha

    if not Path(sys.executable).is_relative_to(may.MA):
        raise SystemExit("Không chạy bằng bộ thư viện ở chỗ mới.")
    kho.dat_goc(dl)
    for b in ["", *kho.moi_bo_nao()]:
        kho.doc(b, "SELECT count(*) FROM sqlite_master")
    from .may_chu import app

    if (ma := TestClient(app, base_url=f"http://127.0.0.1:{may.cong()}", client=("127.0.0.1", 1)).get("/").status_code) != 200:
        raise SystemExit(f"Trang chủ trả lời {ma}.")
    for b in kho.doc("", "SELECT b.ten, n.cho FROM bo_nao b JOIN tl_nha n ON n.bo_nao=b.ma WHERE b.xoa_luc='' AND n.bat>0"):
        nha = dl / "tro-ly" / b["cho"]
        if not cho_de.con_do(nha) or not any((nha / "cong-viec").iterdir()):
            raise SystemExit(f"Không thấy tài liệu của {b['ten']}.")
        chu_nha.cua(nha).xem_so("")
    return 0


def _thu_o_cho_moi(ma: Path, dl: Path) -> None:
    py = ma / ".venv" / ("Scripts/python.exe" if may.WIN else "bin/python")
    r = subprocess.run(
        [str(py), "-m", "zero.doi_nha", "thu", str(dl)],
        cwd=ma,
        env=_bien(ma) | {"PYTHONUTF8": "1"},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        creationflags=may.AN,
        timeout=300,
    )
    if r.returncode:
        raise Loi(f"Zero ở chỗ mới chưa chạy được: {(r.stderr or r.stdout).decode('utf-8', 'replace').strip()[-400:]}")


def _don_do(ht: Path, dl: Path) -> None:
    """Bỏ phần chép dở. Chỉ đụng thư mục mang đúng dấu của lần dời này."""
    if doc(ht, DAU_DO).get("tu") == str(dl):
        for x in ("ma", "du-lieu", "tam"):
            if (ht / x).is_dir():
                cho_de.xoa_cay(ht / x)
        if not any((ht / x).exists() for x in ("ma", "du-lieu")):
            (ht / DAU_DO).unlink()
            with suppress(OSError):
                ht.rmdir()


def dung(ma: Path, dl: Path, goc: Path, buoc: Callable[[str], None]) -> None:
    """Dựng bản mới ở `goc` cho tới khi chạy thử được. Bản cũ còn nguyên, chưa ai chuyển sang."""
    ht = goc / may.HE_THONG
    ma_moi, dl_moi = ht / "ma", ht / "du-lieu"
    buoc("chep")
    _don_do(ht, dl)
    ht.mkdir(parents=True, exist_ok=True)
    ghi(ht, {"tu": str(dl)}, DAU_DO)
    _chep(ma, ma_moi, (*BO_MA, may.TEP_MO))  # chưa có tệp mở thì không ai mở nhầm bản chép dở
    _chep(dl, dl_moi, BO_DL)
    (ht / "tam").mkdir(exist_ok=True)
    buoc("sua")
    kho.goc = dl_moi  # `khoa` đọc chìa ở đây
    sua_duong(dl_moi, [(str(dl), str(dl_moi)), (str(ma), str(ma_moi))])
    kho.goc = dl
    buoc("thu")
    _dung_venv(ma_moi)
    _thu_o_cho_moi(ma_moi, dl_moi)


def chot(ma: Path, dl: Path, goc: Path) -> None:
    """Từ dòng cuối ở đây, bản mới là bản thật."""
    ht = goc / may.HE_THONG
    shutil.copy2(ma / may.TEP_MO, ht / "ma" / may.TEP_MO)
    ghi(ht / "du-lieu", {"tu_ma": str(ma), "tu_dl": str(dl), "lan": 0})
    ghi(dl, {"buoc": "xong", "den": str(ht / "ma"), "luc": time.time()})
    (ht / DAU_DO).unlink(missing_ok=True)


def _tat_ban_moi(ma: Path) -> None:
    """Chỉ tắt chương trình đang chạy từ đúng thư mục phần mềm mới."""
    import psutil

    for p in psutil.process_iter():
        with suppress(psutil.Error, OSError, ValueError):
            if p.pid != os.getpid() and (Path(p.exe()).is_relative_to(ma) or Path(p.cwd()).is_relative_to(ma)):
                p.kill()


def chay(ma: Path, dl: Path, goc: Path, cong: int, pid: int) -> None:
    """Đợi Zero tắt, dời, mở Zero ở chỗ mới. Hỏng ở đâu thì ghi vì sao rồi mở lại bản cũ."""

    def buoc(ten: str) -> None:
        ghi(dl, {"buoc": ten, "den": str(goc / may.HE_THONG / "ma"), "luc": time.time()})

    khoa_, han = None, time.monotonic() + 90
    while (
        not (khoa_ := may.khoa_mot(dl)) and time.monotonic() < han
    ):  # giữ chỗ này thì bấm biểu tượng cũng không mở bản cũ giữa lúc đang chép
        time.sleep(0.3)
    if cu := may.TienTrinh.nam(pid):
        cu.doi(60)
    tham, ma_moi = ["--khong-mo", "--cong", str(cong)], goc / may.HE_THONG / "ma"
    try:
        if not khoa_:
            raise Loi("Zero chưa tắt hẳn nên chưa dời.")
        dung(ma, dl, goc, buoc)
        chot(ma, dl, goc)
        may.mo_lai_tu_dia(tham, ma_moi, _bien(ma_moi))
        han = time.monotonic() + CHO_TRA_LOI
        while not canh.dang_mo(cong):
            if time.monotonic() > han:
                raise Loi("Zero ở chỗ mới mở lên mà không trả lời.")
            time.sleep(1)
        return
    except Exception as e:
        _tat_ban_moi(ma_moi)
        if doc(ma_moi.with_name("du-lieu")).get("tu_dl") == str(dl):  # đã chốt rồi mới hỏng: đánh dấu lại để lần mở này dọn đi
            ghi(ma_moi.parent, {"tu": str(dl)}, DAU_DO)
        ghi(
            dl,
            {
                "buoc": "hong",
                "den": str(ma_moi),
                "vi_sao": e.loi if isinstance(e, Loi) else "Gặp lỗi lạ giữa chừng, chi tiết nằm trong zero.log.",
                "chi_tiet": traceback.format_exc()[-4000:],
                "luc": time.time(),
            },
        )
    finally:
        if khoa_:
            may.nha_khoa(khoa_)
    may.mo_lai_tu_dia([*tham, "--goc", str(dl)], ma, _bien(ma))


def bat_dau(goc: Path, cong: int) -> None:
    """Thả chương trình đứng ngoài. Nơi gọi phải tắt Zero ngay sau đó."""
    ghi(kho.goc, {"buoc": "cho", "den": str(goc / may.HE_THONG / "ma"), "luc": time.time()})
    subprocess.Popen(
        [sys.executable, "-m", "zero.doi_nha", "chay", str(may.MA), str(kho.goc), str(goc), str(cong), str(os.getpid())],
        cwd=may.MA,
        env=os.environ | {"PYTHONUTF8": "1"},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=may.AN,
        **may.NHOM,
    )


# ---------- mỗi lần mở Zero ----------
def _doi_loi_tat(ma_cu: Path, cong: int) -> None:
    for t in cai_dat.bieu_tuong(ma_cu) if may.WIN else []:
        may.loi_tat(t, [], 7)
    if not may.WIN:
        cai_dat.dat_bieu_tuong()
    if may.dang_mo_cung():
        may.dat_mo_cung(True, cong, kho.goc)


def _bo_ban_cu(d: dict) -> bool:
    """Lần mở thứ hai ở chỗ mới: bỏ bản cũ. Đúng là đã sạch."""
    ma, dl = Path(d["tu_ma"]), Path(d["tu_dl"])
    if dl.is_dir() and doc(dl).get("den") != str(may.MA):
        return False  # ổ cũ chưa cắm lại, hay thư mục đó giờ là của Zero khác
    trong = [ma.parent, ma.parent.parent] if ma.parent.name == may.HE_THONG else [ma.parent]
    for p in (dl / "tro-ly").glob("*/cong-viec"):
        if may.la_loi_noi(p):
            may.go_loi_noi(p)
    for x in (
        ma,
        *([ma.with_name("tam")] if len(trong) == 2 else []),
        dl,
    ):  # `doi-nha.json` nằm trong `dl` nên bỏ sau cùng: đứt giữa chừng thì bản cũ vẫn biết mình đã dời
        if x.is_dir():
            cho_de.xoa_cay(x)
    if len(trong) == 2:
        (trong[1] / goc_zero.DOC_TRUOC).unlink(missing_ok=True)
    for x in trong:
        with suppress(OSError):
            x.rmdir()
    return not ma.exists() and not dl.exists()


def luc_mo(cong: int) -> str:
    """Gọi khi Zero vừa mở, trước khi làm gì với dữ liệu. Trả về lời kể cho người dùng, trống là không có gì mới."""
    goc, noi, d = kho.goc, doc(kho.goc, CHO_NAY).get("goc", ""), doc(kho.goc)
    if d.get("buoc") and d["buoc"] != "xong":  # đây là bản cũ, lần dời vừa rồi không thành
        _don_do(Path(d["den"]).parent, goc)
        kho.ghi("", "UPDATE tl_nha SET ban=''")  # bản mới có thể đã kịp ghi đường dẫn của nó vào thư mục tài liệu
        vi = d.get("vi_sao") or "Máy tắt giữa lúc đang dời."
        ghi(goc, {"loi": vi})
        nhat_ky.ghi("", "Chưa dời được Zero", d.get("chi_tiet") or f"đứt ở bước {d['buoc']}", loi=True)
        return f"Chưa dời được Zero, mọi thứ vẫn ở chỗ cũ. {vi}"
    if d.get("tu_dl"):
        ghi(goc, d := d | {"lan": d["lan"] + 1})
        if d["lan"] > 1:
            if _bo_ban_cu(d):
                (goc / SO).unlink()
            return ""
        _doi_loi_tat(Path(d["tu_ma"]), cong)
        return f"Zero nay nằm trọn trong {may.goc_zero()}. Bản cũ tự bỏ ở lần mở Zero sau."
    if goc_zero.ban_cai() and may.goc_zero():
        if noi and noi != str(goc) and not Path(noi).exists():  # người dùng kéo cả thư mục Zero sang chỗ khác
            cu, moi = Path(noi).parents[1], may.goc_zero()
            kho.dong()
            sua_duong(goc, [(str(cu), str(moi))])
            _doi_loi_tat(cu / may.HE_THONG / "ma", cong)
            return f"Zero đã theo thư mục Zero sang {moi}."
        if noi != str(goc):
            ghi(goc, {"goc": str(goc)}, CHO_NAY)
    return ""


if __name__ == "__main__":
    viec, *ts = sys.argv[1:]
    if viec == "thu":
        sys.exit(thu(Path(ts[0])))
    kho.goc = Path(ts[1])
    chay(*map(Path, ts[:3]), *map(int, ts[3:]))
