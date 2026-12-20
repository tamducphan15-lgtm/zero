"""Khoá của lõi (trang Nền kỹ thuật, M1, đoạn "Khoá của lõi"; mục 2, "Ai mở được kho nào"; bản sửa thiết kế số 6).

Một bí mật 32 byte ngẫu nhiên, sinh đúng một lần ở bước cài đặt tại máy, cất ở kho khoá trong dòng `ket_noi` là loi
(không bộ não, không chủ tài khoản). Hàm mở và hàm cất công khai của kho khoá từ chối dòng này với mọi người; chỉ tệp
này đọc, và chỉ trả KHOÁ CON, không bao giờ trả bí mật gốc. Mỗi việc một khoá con, dẫn ra bằng HMAC-SHA-256 với một
nhãn cố định, để lộ khoá con này không kéo theo việc kia:
- bam_dinh_danh: băm định danh ở cửa vào và mã nhóm;
- ky_kiem_ngan: ký dòng `kiem_ngan`;
- ky_moc_vet: ký mốc cuối của Sổ vết;
- ma_hoa_dang_nhap: mã hoá băm mật khẩu và bí mật của mã hai lớp của tầng đăng nhập.

Ba hàm ở đây KHÔNG ĐÒI NGƯỜI, không nhận và không sinh ra ngữ cảnh người nào, vì máy chủ cần khoá băm trước khi nhận
diện được ai và lúc cài đặt chưa có người nào. Vì vậy chúng hẹp, và có bài quét giữ chỗ gọi: ngoài tầng kho, chỉ lối
khởi động và bước cài đặt tại máy dưới `loi\\may_chu\\` (lát 1.10) được gọi.
- `cai_dat_khoa_loi_lan_dau`: đường DUY NHẤT tạo kho khoá, tệp chìa và dòng khoá của lõi mà không có người. Chỉ chạy
  khi gốc chưa có kho hệ thống (chưa có Chủ), chưa có tệp chìa, và kho khoá chưa có hoặc chưa có dòng nào. Chạy lần
  hai thì từ chối; không ghi đè gì; không phải lối để thay bí mật của lõi về sau.
- `khoa_con_cua_loi`: một khoá con theo tên việc trong danh sách đóng `VIEC`. Mỗi gốc, mỗi việc chỉ trả MỘT LẦN
  trong một tiến trình (lượt kiểm an toàn thứ năm, điểm S1): lối khởi động lấy trước rồi giữ trong bộ nhớ, lời gọi
  sau bị từ chối bằng lỗi riêng `KhoaConDaLay`, nên code khác trong tiến trình tự dựng `NoiDuLieu` không lấy lại
  được. Lấy lại là việc của lần khởi động sau; tệp này không có hàm đặt lại chốt. Chốt không biết ai là lối khởi
  động: việc nào lối khởi động bỏ sót thì code khác lấy được, và ai lấy trước thì được; lối khởi động phải lấy đủ
  bốn việc trước mọi việc khác, và coi `KhoaConDaLay` là lỗi phải dừng hẳn.
- `soat_kho_khoa_luc_khoi_dong`: mã của các khoá không giải được trong cả kho, kể cả dòng loi; không giá trị nào.

Tệp này không tự nối SQLite: nó mở `khoa.sqlite` bằng lối riêng `_mo_khoa_cho_loi` của `mo.py`, qua đủ các bước xét
của mọi lối mở, đóng kho trước khi trả, và không trả kho hay kết nối ra ngoài. Giờ và mã của dòng do bên gọi đưa.
Chìa đọc qua `chia._doc_chia` kèm dấu của gốc và mã riêng của tệp kho khoá đang mở; tệp này không biết chìa được gói
bằng cách nào.
"""

import base64
import binascii
import hashlib
import hmac
import secrets
import threading

from loi.hop_dong.chung import TuChoi, kiem
from loi.hop_dong.m6_cong_cu import Khoa
from loi.kho import chia, kho_khoa
from loi.kho.kho_khoa import _COT, DAI_SO_NGAU_NHIEN, KET_NOI_LOI, _gan_voi, _giai_dong
from loi.kho.loi import KhongGiaiDuoc, LoiKho
from loi.kho.mo import _mo_khoa_cho_loi
from loi.kho.noi import NoiDuLieu

DAI_BI_MAT = 32
VIEC = ("bam_dinh_danh", "ky_kiem_ngan", "ky_moc_vet", "ma_hoa_dang_nhap")
# Nhãn cố định của từng khoá con. Đổi một nhãn là đổi khoá con đó ở mọi máy đã cài: không sửa các dòng này.
_NHAN = {
    "bam_dinh_danh": b"zero/khoa-cua-loi/1/bam-dinh-danh",
    "ky_kiem_ngan": b"zero/khoa-cua-loi/1/ky-kiem-ngan",
    "ky_moc_vet": b"zero/khoa-cua-loi/1/ky-moc-cuoi-so-vet",
    "ma_hoa_dang_nhap": b"zero/khoa-cua-loi/1/ma-hoa-dang-nhap",
}


_DA_LAY = set()  # các cặp (dấu của gốc hay của kho, việc) đã trả khoá con trong tiến trình này
_CHOT_LAY = threading.Lock()
_CHOT_CAI = threading.Lock()  # đường tạo lần đầu chạy nối tiếp trong một tiến trình


class KhoaConDaLay(TuChoi):
    """Khoá con của việc này đã được lấy một lần trong tiến trình. Lối khởi động của lát 1.10 mà nhận lỗi này tức là
    có code khác đã lấy trước nó: phải dừng hẳn và báo to, không chạy tiếp, không thử lại."""


class ChuaCoKhoaLoi(LoiKho):
    """Kho khoá không có đúng một dòng khoá của lõi: chưa chạy bước cài đặt tại máy, hoặc dòng đã bị sửa."""


def _can_noi(noi) -> None:
    if type(noi) is not NoiDuLieu:
        raise TuChoi("khoá của lõi: nơi dữ liệu không đúng")


def _chia_cua(noi, kho) -> bytes:
    """Chìa thô, chỉ khi tệp chìa mang đúng dấu của gốc đang mở (kho thử so cả đường) và đúng mã riêng của tệp kho
    khoá đang mở."""
    return chia._doc_chia(noi.chia, kho.che_do, kho.goc, kho.ma_rieng)


def _dong_loi(kho) -> tuple:
    cac = kho.nd.execute(f"SELECT {_COT} FROM khoa WHERE ket_noi = ?", (KET_NOI_LOI,)).fetchall()
    if len(cac) != 1 or cac[0][4] is not None or cac[0][5] is not None:
        raise ChuaCoKhoaLoi("kho khoá không có đúng một dòng khoá của lõi: không dẫn khoá con nào")
    return cac[0]


def _bi_mat_goc(may, dong) -> bytes:
    """Bí mật gốc của lõi từ dòng loi. Chỉ dùng trong tệp này để dẫn khoá con; không hàm công khai nào trả nó."""
    sai = KhongGiaiDuoc(f"khoá {dong[0]} của lõi: không đúng khuôn, không dẫn khoá con nào")
    try:
        goc = base64.b64decode(_giai_dong(may, dong), validate=True)
    except (binascii.Error, ValueError):
        raise sai from None
    if len(goc) != DAI_BI_MAT:
        raise sai
    return goc


def khoa_con_cua_loi(noi, viec) -> bytes:
    """Khoá con 32 byte của một việc trong `VIEC`. Chưa có kho khoá, chưa có dòng khoá của lõi, mất chìa, lệch chìa
    hay tệp chìa lệch dấu với gốc đều ném lỗi: không bao giờ trả một khoá tạm.
    Mỗi gốc, mỗi việc chỉ trả MỘT LẦN trong một tiến trình: lần hai bị từ chối (điểm S1). Chốt đặt ở đúng lúc trả, sau
    khi đã dẫn được khoá, nên một lời gọi hỏng không tiêu mất lần lấy; hai luồng cùng xin thì chỉ một luồng được."""
    _can_noi(noi)
    if type(viec) is not str or viec not in _NHAN:
        raise TuChoi("khoá của lõi: chỉ trả khoá con của một việc trong danh sách đóng")
    kho = _mo_khoa_cho_loi(noi)
    try:
        dong = _dong_loi(kho)  # xét dòng trước khi đọc chìa
        goc = _bi_mat_goc(kho_khoa._may_ma(_chia_cua(noi, kho)), dong)
        dau = {(kho.goc, viec), ("ma_rieng:" + kho.ma_rieng, viec)}  # theo gốc, và theo chính tệp kho khoá
    finally:
        kho.dong()
    khoa_con = hmac.new(goc, _NHAN[viec], hashlib.sha256).digest()
    with _CHOT_LAY:
        if dau & _DA_LAY:
            raise KhoaConDaLay("khoá của lõi: khoá con của việc này đã được lấy một lần trong tiến trình này, không "
                               "trả lần hai; lấy lại là việc của lần khởi động sau")
        _DA_LAY.update(dau)
    return khoa_con


def soat_kho_khoa_luc_khoi_dong(noi) -> tuple[str, ...]:
    """Mã của mọi khoá đang không giải được trong cả kho, kể cả dòng khoá của lõi và khoá riêng của từng người, để
    lúc khởi động báo to là phải nhập lại (30.20). Mất chìa hay lệch chìa thì kê mọi mã. Không trả giá trị nào.
    Hàm `soat` công khai của kho khoá vẫn chỉ kê khoá người gọi mở được."""
    _can_noi(noi)
    kho = _mo_khoa_cho_loi(noi)
    try:
        cac = kho.nd.execute(f"SELECT {_COT} FROM khoa ORDER BY ma").fetchall()
        try:
            may = kho_khoa._may_ma(_chia_cua(noi, kho))
        except LoiKho:
            return tuple(d[0] for d in cac)
        hong = []
        for dong in cac:
            try:
                if dong[3] == KET_NOI_LOI:
                    _bi_mat_goc(may, dong)
                else:
                    _giai_dong(may, dong)
            except KhongGiaiDuoc:
                hong.append(dong[0])
        return tuple(hong)
    finally:
        kho.dong()


def cai_dat_khoa_loi_lan_dau(noi, *, ma, luc) -> None:
    """Đường tạo lần đầu, của bước cài đặt tại máy: tạo `khoa.sqlite` nếu chưa có, tạo tệp chìa, sinh bí mật 32 byte
    rồi ghi dòng khoá của lõi. `ma` là mã `khoa_` của dòng, `luc` là giờ, đều do bên gọi đưa.
    Từ chối, không đổi gì, khi: gốc đã có kho hệ thống; đã có tệp chìa; kho khoá đã có dòng nào (kể cả khi tệp chìa
    đã mất: không lặng lẽ làm chìa mới, các khoá cũ sẽ không bao giờ giải được nữa). Hai điều đầu `mo.py` xét trước
    khi tạo tệp; điều thứ ba xét trong giao dịch ghi. Trong một tiến trình, các lần gọi chạy nối tiếp (khoá luồng),
    nên nhiều luồng cùng gọi thì đúng một lần ghi được, các lần sau bị từ chối. Hai TIẾN TRÌNH cài đặt cùng lúc thì
    không được: việc tạo tệp kho không nguyên tử giữa hai tiến trình; bước cài đặt tại máy chỉ chạy một tiến trình.
    Hỏng giữa chừng (chưa có cách giữ chìa, thiếu thư viện mã hoá, mã sai khuôn) thì không để lại dòng nào và bỏ
    đúng tệp chìa mà lần gọi này vừa tạo; một kho khoá trống có thể còn lại, lần chạy sau dùng tiếp."""
    _can_noi(noi)
    with _CHOT_CAI:
        _cai_dat(noi, ma, luc)


def _cai_dat(noi, ma, luc) -> None:
    kho = _mo_khoa_cho_loi(noi, tao=True)
    da_tao_chia = False
    try:
        kho.nd.execute("BEGIN IMMEDIATE")
        try:
            if kho.nd.execute("SELECT count(*) FROM khoa").fetchone()[0]:
                raise TuChoi("cài đặt khoá của lõi: kho khoá đã có dòng; đường tạo lần đầu không chạy lại, không ghi "
                             "đè, không làm chìa mới cho kho đã có khoá")
            kiem(Khoa(ma=ma, luc_tao=luc, ban=Khoa.BAN, ket_noi=KET_NOI_LOI, ban_ma_hoa="AAAA"))  # mã, giờ đúng khuôn
            kho_khoa._may_ma(bytes(chia.DAI_CHIA))  # thiếu thư viện mã hoá thì dừng ở đây, trước khi tạo tệp chìa
            try:
                chia._tao_chia_tep(noi.chia, kho.che_do, kho.goc, kho.ma_rieng)
            except FileExistsError:
                raise TuChoi("cài đặt khoá của lõi: đã có tệp chìa, không ghi đè") from None
            da_tao_chia = True
            may = kho_khoa._may_ma(_chia_cua(noi, kho))
            so = secrets.token_bytes(DAI_SO_NGAU_NHIEN)
            goc = base64.b64encode(secrets.token_bytes(DAI_BI_MAT))
            ban_ma = so + may.encrypt(so, goc, _gan_voi(ma, KET_NOI_LOI, None, None))
            dong = kiem(Khoa(ma=ma, luc_tao=luc, ban=Khoa.BAN, ket_noi=KET_NOI_LOI,
                             ban_ma_hoa=base64.b64encode(ban_ma).decode("ascii")))
            kho.nd.execute(f"INSERT INTO khoa ({_COT}) VALUES (?, ?, ?, ?, NULL, NULL, ?)",
                           (dong.ma, dong.luc_tao, dong.ban, KET_NOI_LOI, dong.ban_ma_hoa))
            kho.nd.execute("COMMIT")
        except BaseException:
            if kho.nd.in_transaction:
                kho.nd.execute("ROLLBACK")
            if da_tao_chia:
                noi.chia.unlink(missing_ok=True)  # chỉ tệp chìa lần gọi này vừa tạo, chưa dòng nào mã hoá bằng nó
            raise
    finally:
        kho.dong()
