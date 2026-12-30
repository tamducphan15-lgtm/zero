"""Zero thật chạy ở một cổng trống, thư mục dữ liệu tạm, Claude giả. Bài kiểm gọi như trang web gọi."""
import json
import msvcrt
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from pathlib import Path

import httpx
import pytest
from playwright.sync_api import expect

# Mặc định trình duyệt thử đợi 5 giây. Lúc máy đông (nhiều người làm cùng lúc, mỗi lượt lại mở một Claude giả) thì các bước sau câu trả lời
# về trễ hơn thế và mỗi lượt lại trượt một bài khác nhau. Bài đạt không chậm đi; chỉ bài trượt đợi lâu hơn. Tốc độ thật đo ở bài có mốc riêng.
expect.set_options(timeout=15_000)
import uvicorn

from zero import kho, luot

GIA = Path(__file__).with_name("claude_gia.py")
os.environ["ZERO_TELEGRAM"] = "http://127.0.0.1:9"  # không có gì ở đó: bài nào cần Telegram thì dùng fixture `tg`, không bài nào tới được Telegram thật

SONG_SONG = int(os.environ.get("ZERO_SONG_SONG", 6))
CHAY_LAI = 5  # quá chừng này tệp trượt là hỏng thật, không chạy lại
TREO = 900  # giây cho một tệp bài; tệp dài nhất chừng sáu phút lúc máy đông


def _giu_duoc(tep) -> bool:
    try:
        tep.seek(0)
        msvcrt.locking(tep.fileno(), msvcrt.LK_NBLCK, 1)  # chương trình tắt ngang thì Windows tự nhả
        return True
    except OSError:
        return False


@contextmanager
def _toi_luot():
    """Cả máy một lúc chỉ chạy một bộ đủ, ai tới trước chạy trước. Hai bộ chồng nhau thì phần quét virus của Windows nghẽn, cả hai chậm gấp đôi và vài bài đo giờ trượt oan.
    Mỗi bộ giữ một phiếu, tên là giờ tới. Phiếu cũ hơn mà không ai giữ nữa là của bộ đã tắt."""
    cho = Path(tempfile.gettempdir()) / "zero-bai"
    cho.mkdir(exist_ok=True)
    phieu = cho / f"{time.time_ns():020}-{os.getpid()}"
    with open(phieu, "a+b") as tep, open(Path(tempfile.gettempdir()) / "zero-bai.khoa", "a+b") as chinh:
        assert _giu_duoc(tep)

        def toi_minh() -> bool:
            for truoc in sorted(cho.iterdir()):
                if truoc.name >= phieu.name:
                    return True
                try:
                    with open(truoc, "a+b") as t:
                        if not _giu_duoc(t):
                            return False
                    truoc.unlink()
                except OSError:
                    pass  # chủ của nó vừa xong và tự dọn
            return True
        doi = False
        while not (toi_minh() and _giu_duoc(chinh)):  # khoá chính: các cây chưa có đoạn này vẫn xếp hàng chung
            if not doi:
                doi = True
                sys.stderr.write("Đang đợi một lượt bài kiểm khác trên máy này chạy xong.\n")
            time.sleep(0.3)
        yield
    phieu.unlink(missing_ok=True)


def pytest_cmdline_main(config):
    """Chạy cả bộ thì sáu tệp một lúc, tệp nào xong thì tệp kế vào, mỗi tệp một Zero và một thư mục dữ liệu riêng: tệp này tắt việc nền hay khôi phục sổ thì tệp kia không dính.
    Nêu tên mấy tệp cũng vậy. Có `ZERO_BAI_CON` thì không xếp hàng với bộ khác và chạy từng tệp một. Chạy một tệp hay chọn bài bằng cờ thì để nguyên."""
    ds = [Path(a).resolve() for a in config.args]
    if ds == [GIA.parent]:
        ds = sorted(GIA.parent.glob("test_*.py"), key=lambda t: -t.stat().st_size)
    elif len(ds) < 2 or not all(t.is_file() for t in ds):
        return None
    if config.option.keyword or config.option.collectonly:
        return None
    rieng = "ZERO_BAI_CON" in os.environ
    co = [a for a in config.invocation_params.args if a not in config.args and a != "-q"]

    def mot(tep: Path) -> tuple[Path, int, str]:
        c = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "--color=no", *co, str(tep)], cwd=GIA.parent.parent, env={**os.environ, "ZERO_BAI_CON": "1", "PYTHONIOENCODING": "utf-8"},
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        try:
            ra, _ = c.communicate(timeout=TREO)
        except subprocess.TimeoutExpired:  # một bài chờ mãi thì cả bộ đứng im, không ai biết: 27/12/2026 mất hai mươi phút như vậy
            subprocess.run(["taskkill", "/PID", str(c.pid), "/T", "/F"], capture_output=True)
            return tep, 1, f"{tep.stem}: TREO quá {TREO // 60} phút, đã tắt.\n"
        return tep, c.returncode, ra
    hong = []
    with nullcontext() if rieng else _toi_luot(), ThreadPoolExecutor(1 if rieng else SONG_SONG) as nhom:
        for tep, ma, ra in nhom.map(mot, ds):
            hong += [tep] if ma else []
            sys.stdout.buffer.write((ra if ma else f"{tep.stem}: {[d for d in ra.splitlines() if ' passed' in d][-1]}\n").encode("utf-8"))
        if 0 < len(hong) <= CHAY_LAI:  # bài canh giờ trượt vì sáu tệp giành máy: chạy lại một mình, đạt hai lần liền mới tính là đạt. Lỗi thật thì một mình vẫn trượt
            for tep in hong[:]:
                if ma := next((ma for _ in range(2) if (ma := mot(tep)[1])), 0):
                    chu = f"{tep.stem}: chạy riêng vẫn trượt.\n"
                else:
                    hong.remove(tep)
                    chu = f"{tep.stem}: CHẬP CHỜN, chỉ trượt lúc máy bận, chạy riêng đạt hai lần.\n"
                sys.stdout.buffer.write(chu.encode("utf-8"))
    return int(bool(hong))


def pytest_sessionstart(session):
    """Chạy một tệp hay chọn vài bài cũng xếp hàng như chạy cả bộ: một lượt lẻ chen vào giữa lúc cả bộ đang chạy là các bài canh giờ của cả hai bên trượt oan.
    Cả bộ thì `pytest_cmdline_main` đã xếp hàng, các tệp con của nó mang `ZERO_BAI_CON` nên không xếp lần nữa."""
    if "ZERO_BAI_CON" in os.environ or session.config.option.collectonly:
        return
    session.config._zero_hang = hang = _toi_luot()
    hang.__enter__()
    os.environ["ZERO_BAI_CON"] = "1"  # bài nào tự gọi pytest thì lượt con không đứng đợi chính lượt mẹ


def pytest_sessionfinish(session):
    if hang := getattr(session.config, "_zero_hang", None):
        hang.__exit__(None, None, None)


def _khong_mang(*a):
    raise AssertionError("Bài kiểm không được ra mạng")


async def _khong_co_mang(*a):
    raise OSError("Bài kiểm không ra mạng")


class Khach:
    def __init__(self, goc: str, ten: str = "", mat_khau: str = "mat khau"):
        self.http = httpx.Client(base_url=goc, timeout=30, verify=False, limits=httpx.Limits(keepalive_expiry=2))  # uvicorn đóng kết nối rảnh sau 5 giây, bằng đúng mức sẵn của httpx nên thỉnh thoảng vấp nhau
        if ten:
            self.goi("POST", "/api/dang-nhap", ten=ten, mat_khau=mat_khau)

    def goi(self, cach: str, duong: str, ma: int = 200, **than):
        tra = self.http.request(cach, duong, json=than if cach != "GET" else None)
        assert tra.status_code == ma, tra.text
        return tra.json()

    def gui(self, chu: str, ht: str = "", tep=()) -> tuple[str, str]:
        ht = ht or self.goi("POST", "/api/hoi-thoai")["ma"]
        return ht, self.goi("POST", f"/api/hoi-thoai/{ht}/tin", chu=chu, tep=list(tep))["tin_zero"]["ma"]

    def gui_khach(self, cuoc: str, chu: str = "", ma: int = 200, **them) -> dict:
        """Như trang Khách: mở cuộc chat ra đọc rồi bấm Gửi."""
        moc = self.goi("GET", f"/api/khach/cuoc/{cuoc}?xem_truoc=true")["moc"]
        return self.goi("POST", f"/api/khach/cuoc/{cuoc}/gui", ma, **{"chu": chu, "moc": moc, **them})

    def bao_don(self, don: str, viec: str = "chot", ma: int = 200, **them) -> dict:
        """Như trang Đơn: xem tin sẽ gửi khách rồi bấm Gửi. Đơn chưa xem tin được thì bấm thẳng, để thấy máy chủ nói gì."""
        tin = self.http.get(f"/api/don-khach/{don}/tin-xac-nhan")
        return self.goi("POST", f"/api/don-khach/{don}/{viec}", ma, **{"bao": True, **(tin.json() if tin.status_code == 200 else {}), **them})

    def nghe(self, tin: str, tu: int = 1, bam: bool | None = None) -> list[dict]:
        sk = []
        with self.http.stream("GET", f"/api/tin/{tin}/dong?tu={tu}") as r:
            for dong in r.iter_lines():
                sk.append(json.loads(dong))
                if sk[-1]["kieu"] == "the" and sk[-1]["the"]["trang_thai"] == "cho" and bam is not None:
                    self.goi("POST", f"/api/the/{sk[-1]['the']['ma']}", dong_y=bam)
        return sk

    def hoi(self, chu: str, ht: str = "", bam: bool | None = None) -> dict:
        """Hỏi và đợi: trả về tin cuối của Zero."""
        return self.nghe(self.gui(chu, ht)[1], bam=bam)[-1]["tin"]


@pytest.fixture(scope="session")
def dia_chi(tmp_path_factory):
    goc = tmp_path_factory.mktemp("goc")
    moi = pytest.MonkeyPatch()
    (goc / "phien-gia").mkdir()
    moi.setenv("ZERO_CLAUDE", json.dumps([sys._base_executable, "-S", str(GIA)]))
    moi.setenv("GIA_SO", str(goc / "phien-gia"))
    moi.setenv("ZERO_CODEX", json.dumps([sys._base_executable, "-S", str(GIA.with_name("codex_gia.py"))]))  # không bài nào chạm tới ChatGPT thật
    moi.setattr("zero.nguoi.CHO_KHI_SAI", 0)
    moi.setattr("zero.theo_lich.NHIP", 0.03)
    for ten, gia in {"NHIP": 0.02, "GOM": 0.06, "CHO_TIEN_DO": 0.3, "CACH_SUA": 0.1, "CHO_BI_DA": 0.05}.items():
        moi.setattr(f"zero.tg_bot.{ten}", gia)
    moi.setattr("zero.telegram.DO_GIANH", 0.12)
    moi.setattr("zero.mang.tro_chuyen.DAT_TEN", False)  # mỗi cuộc mới lại gọi thêm một model thì cả bộ chậm đi; bài nào kiểm tên thì tự bật
    moi.setattr("zero.may_tieng.tai", _khong_mang)  # không bài nào tải bộ giọng nói thật hay gọi giọng đọc của Microsoft
    moi.setattr("zero.may_tieng._doc_microsoft", _khong_mang)
    moi.setattr("zero.hinh_ung_dung._phan_giai", _khong_co_mang)  # logo của ứng dụng nối thử: không bài nào hỏi trang thật của hãng, hay mở thêm phiên để hỏi biểu tượng
    moi.setattr("zero.hinh_ung_dung._hoi_may_chu", _khong_co_mang)
    (goc / "startup").mkdir()
    moi.setenv("ZERO_KHOI_DONG", str(goc / "startup"))
    moi.setenv("ZERO_KHONG_TAI", "1")  # không bài nào tải thư viện Word, Excel thật cho thư mục trợ lý
    kho.dat_goc(goc)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        luot.cong = s.getsockname()[1]
    from zero.may_chu import app
    may = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=luot.cong, log_level="warning", timeout_graceful_shutdown=1))
    luong = threading.Thread(target=may.run, daemon=True)  # bài hỏng lúc dựng thì pytest vẫn thoát được
    luong.start()
    while luong.is_alive() and not may.started:
        time.sleep(0.02)
    dc = f"http://127.0.0.1:{luot.cong}"
    Khach(dc).goi("POST", "/api/lan-dau", ten="Tâm", mat_khau="mat khau", ten_bo_nao="Nhà")
    yield dc
    may.should_exit = True
    luong.join(15)
    moi.undo()


@pytest.fixture(scope="session")
def vao(dia_chi):
    return lambda ten, mat_khau="mat khau": Khach(dia_chi, ten, mat_khau)


@pytest.fixture(scope="session")
def tam(vao) -> Khach:
    return vao("Tâm")


@pytest.fixture(scope="session")
def nhi(tam, vao) -> Khach:
    tam.goi("POST", "/api/nguoi", ten="Nhi", mat_khau="mat khau", ten_bo_nao="Cửa hàng")
    return vao("Nhi")


@pytest.fixture(scope="session")
def _telegram_gia():
    import telegram_gia
    tg, dia_chi, may = telegram_gia.mo()
    os.environ["ZERO_TELEGRAM"] = dia_chi
    yield tg
    may.should_exit = True


def nhieu_buoc(ten: str, xong: int) -> str:
    """Câu hỏi mà Claude giả ghi `xong` tệp rồi đứng ở một bước đợi nửa phút: có một lượt đang chạy dở để xem."""
    return "nhieu " + json.dumps([*(f"goi Write {json.dumps({'file_path': f'{ten} {i}.txt', 'content': 'x'}, ensure_ascii=False)}" for i in range(1, xong + 1)), 'treo read_file {"path": "sổ dài.txt"}'], ensure_ascii=False)


def doi(dieu, han: float = 60) -> None:
    het = time.monotonic() + han
    while not dieu():
        assert time.monotonic() < het, "đợi mãi không thấy"
        time.sleep(0.01)


def dang_doi(ma: str, xong: int) -> bool:
    """Lượt này đã làm xong chừng ấy bước và đang đứng ở bước kế."""
    l = luot.dang_chay.get(ma)
    return bool(l) and [b["trang_thai"] for b in list(l.buoc.values())] == ["xong"] * xong + ["dang"]
