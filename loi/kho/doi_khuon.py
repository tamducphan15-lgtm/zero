"""Đổi khuôn kho bằng tệp đánh số trong `loi\\kho\\doi\\<loại kho>\\`, chạy lúc mở, sao một bản trước khi đổi (04.32).

Tên tệp: bốn chữ số, gạch dưới, tên, `.sql`; số liền nhau từ 0001. Số khuôn của kho nằm ở `PRAGMA user_version`.
Mỗi bước chạy trọn trong một giao dịch cùng với việc nâng số khuôn: hỏng thì lùi hết, không đổi nửa chừng.
Kho đã có dữ liệu mà còn bước chờ thì chép nguyên một bản `<tệp>.truoc-<số bước>` trước; bản đã có thì không ghi đè,
kho mới tinh thì không chép. Kho có số khuôn lớn hơn code biết thì không mở.
"""

import os
import re
import shutil
import sqlite3
from pathlib import Path

from loi.hop_dong.chung import TuChoi
from loi.kho.loi import DoiHong, KhongMo

_TEN_TEP = re.compile(r"(\d{4})_[a-z0-9_]+\.sql")
# Bước đổi không tự mở, đóng giao dịch, không gắn tệp khác: giao dịch là của hàm chạy.
_CAM = re.compile(r"(?im)(^|;)\s*(BEGIN\s*(TRANSACTION|IMMEDIATE|EXCLUSIVE|DEFERRED|;)|COMMIT|ROLLBACK|ATTACH|DETACH"
                  r"|VACUUM)\b")


def cac_buoc(thu_muc: Path) -> list[tuple[int, Path]]:
    """Các tệp đổi của một loại kho theo thứ tự. Tên sai khuôn, số nhảy, số trùng hay thư mục rỗng là `DoiHong`."""
    if not thu_muc.is_dir():
        raise DoiHong(f"không có thư mục đổi khuôn {thu_muc.name}")
    buoc = []
    for tep in sorted(thu_muc.glob("*.sql")):
        khop = _TEN_TEP.fullmatch(tep.name)
        if not khop:
            raise DoiHong(f"tệp đổi khuôn {tep.name}: tên phải là bốn chữ số, gạch dưới, tên, .sql")
        buoc.append((int(khop[1]), tep))
    if [so for so, _ in buoc] != list(range(1, len(buoc) + 1)) or not buoc:
        raise DoiHong(f"tệp đổi khuôn của {thu_muc.name}: số phải liền nhau từ 0001, không trùng, không nhảy")
    return buoc


def _sao(nd: sqlite3.Connection, dich: Path) -> None:
    if dich.exists():
        return
    tam = dich.with_name(dich.name + ".tam")
    tam.unlink(missing_ok=True)
    nd.execute("VACUUM INTO ?", (str(tam),))
    os.chmod(tam, 0o600)
    os.replace(tam, dich)


def doi_khuon(nd: sqlite3.Connection, duong: Path, thu_muc: Path) -> tuple[int, ...]:
    """Chạy các bước còn chờ của kho đang mở. Trả số các bước vừa chạy."""
    buoc = cac_buoc(thu_muc)
    ban = nd.execute("PRAGMA user_version").fetchone()[0]
    if ban > len(buoc):
        raise DoiHong(f"{duong.name}: kho ở khuôn {ban}, code chỉ biết tới khuôn {len(buoc)}; không mở bằng code cũ")
    cho = [(so, tep.read_text(encoding="utf-8")) for so, tep in buoc[ban:]]
    for so, chu in cho:
        if _CAM.search(chu):
            raise DoiHong(f"bước đổi khuôn {so:04d}: không được tự mở, đóng giao dịch hay gắn tệp khác")
    if cho and ban > 0:
        _sao(nd, duong.with_name(f"{duong.name}.truoc-{cho[0][0]:04d}"))
    for so, chu in cho:
        try:
            nd.executescript(f"BEGIN IMMEDIATE;\n{chu}\n;PRAGMA user_version = {so};\nCOMMIT;")
        except sqlite3.Error as e:
            if nd.in_transaction:
                nd.execute("ROLLBACK")
            raise DoiHong(f"{duong.name}: bước đổi khuôn {so:04d} hỏng, đã lùi hết ({e})") from e
    return tuple(so for so, _ in cho)


def khoi_phuc_truoc_doi(noi, nguoi, duong: Path, so: int) -> Path:
    """Công cụ khôi phục khi lõi đã tắt: đưa bản `<tệp>.truoc-<số>` về chỗ kho. Còn ai đang mở kho thì không làm.
    Bản đang có không bị xoá: đổi tên thành `<tệp>.truoc-khoi-phuc-<số>`. Trả đường của bản giữ lại đó."""
    from loi.kho import mo
    from loi.kho.noi import NoiDuLieu
    from loi.kho.quyen_tep import can_sach

    # dấu niêm của ngữ cảnh phải do Sổ người của đúng gốc này đóng (điểm M2 của lượt kiểm an toàn thứ hai)
    if mo.can_nguoi(nguoi, noi.goc_that() if type(noi) is NoiDuLieu else None).cap != "chu":
        raise TuChoi("khôi phục kho: chỉ người có cấp chu")
    if type(noi) is not NoiDuLieu or type(so) is not int or not isinstance(duong, Path):
        raise TuChoi("khôi phục kho: nơi dữ liệu, đường của tệp kho hay số bước không đúng")
    # Gỡ hết đoạn hai chấm và lối nối rồi mới so: đường viết bằng chữ bắt đầu bằng gốc vẫn có thể trỏ ra ngoài gốc.
    goc_that = Path(noi.goc_that())
    that = duong.resolve()
    if str(that) != str(duong) or that == goc_that or not that.is_relative_to(goc_that) or not that.is_file():
        raise TuChoi("khôi phục kho: tệp kho phải là đường thật nằm trong thư mục dữ liệu, không qua lối nối, không "
                     "có đoạn hai chấm")
    can_sach(noi, [duong])
    ban_sao = duong.with_name(f"{duong.name}.truoc-{so:04d}")
    giu = duong.with_name(f"{duong.name}.truoc-khoi-phuc-{so:04d}")
    if not ban_sao.is_file() or giu.exists():
        raise KhongMo(f"khôi phục kho: không có {ban_sao.name}, hoặc đã có {giu.name}")
    nd = mo._noi_tho(duong, 0)
    try:  # rời chế độ WAL chỉ được khi không còn kết nối nào khác: dùng nó để biết còn ai đang mở
        roi = nd.execute("PRAGMA journal_mode=DELETE").fetchone()[0] == "delete"
    except sqlite3.Error:
        roi = False
    finally:
        nd.close()
    if not roi:
        raise KhongMo(f"khôi phục kho: {duong.name} còn tiến trình đang mở, tắt lõi rồi làm lại")
    tam = duong.with_name(duong.name + ".khoi-phuc.tam")
    try:
        shutil.copyfile(ban_sao, tam)
        os.chmod(tam, 0o600)
        os.replace(duong, giu)
        os.replace(tam, duong)
    finally:
        tam.unlink(missing_ok=True)
    return giu
