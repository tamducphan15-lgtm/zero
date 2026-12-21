"""Lối khởi động của lõi (phiếu 1.10, bước 9, gạch 9a, 9b, 9c, 9d, 9h, 9i; trang Nền kỹ thuật, bản sửa 6).

Thứ tự, không đổi được:
1. Dựng đúng MỘT nơi dữ liệu cho cả tiến trình (`dung_noi`, chỗ duy nhất của máy chủ dựng `NoiDuLieu`). Đường gốc và
   đường thư mục chìa phải đúng từng chữ như trên đĩa, trên ổ đĩa của chính máy (câu 251); sai thì dừng và nói rõ,
   không tự sửa chữ của đường.
2. Đọc cấu hình. Tệp cấu hình bị khoá hay hỏng cả ba bản thì dừng, không chạy bằng bản cũ hay cấu hình trống.
3. Lấy ĐỦ bốn khoá con của khoá của lõi, trước mọi việc khác. Không lấy được thì dừng: không dựng Chủ, không mở Sổ
   người, không dựng Sổ vết nào khi chưa có hàm ký. Khoá con đã bị code khác lấy trước thì dừng hẳn và báo to.
4. Soát kho khoá, báo to mã của khoá phải nhập lại; báo kho khoá đang dùng chìa tạm.
5. Đã có kho hệ thống thì mở Sổ người đúng một lần, luôn đưa hàm ký; trao CHÍNH lối đăng nhập cho bên nhận (tầng
   đăng nhập của lát 1.11), không cất nó ở ô nào; kiểm Sổ vết của kho hệ thống, hỏng thì không nhận lệnh ra ngoài.
   Chưa có kho hệ thống thì chạy ở trạng thái chưa có Chủ: chỉ `dung_chu` gọi được, ở cổng tại máy có chìa.

Bốn khoá con và hàm ký chỉ nằm trong bộ nhớ của lần khởi động này (biến của hàm), không ghi ra vết, tệp hay nhật ký.
`dung\\chay.py` chỉ đọc cờ rồi gọi `chay` ở đây."""

import hashlib
import hmac
import logging
import secrets
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from loi.hop_dong.chung import TuChoi
from loi.kho import chia, khoa_loi
from loi.kho.cau_hinh import doc_cau_hinh
from loi.kho.loi import CauHinhBiKhoa, ChuaCoCauHinh, LoiKho
from loi.kho.noi import NoiDuLieu
from loi.nguoi.so import dung_chu_dau_tien, mo_so_nguoi
from loi.vet.che import LocNhatKy
from loi.vet.so import SoVetThat

LENH_CAI_DAT = "uv run dung\\chay.py cai-dat"
_VE_DUONG = ("Đường gốc và đường thư mục chìa phải đúng từng chữ như trên đĩa (hoa thường, chữ ổ đĩa, không ổ gán tên, "
             "không tên ngắn), nằm trên ổ đĩa của chính máy chạy Zero; lõi không tự sửa chữ của đường.")
_TEN_NHAT_KY = ("", "uvicorn", "uvicorn.error", "uvicorn.access")
_CHU_MA = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"

_NOI = []  # nơi dữ liệu duy nhất của tiến trình này
_CHOT_NOI = threading.Lock()


class DungKhoiDong(Exception):
    """Lõi không khởi động (hay bước cài đặt không chạy tiếp). Lời của lỗi là lời nói rõ lý do cho người cài."""


def gio_may() -> int:
    """Giờ của máy, mili giây."""
    return int(time.time() * 1000)


def sinh_ma(bang: str) -> str:
    """Mã mới của một dòng bảng `bang`: tên bảng, gạch dưới, 26 chữ ULID (48 bit giờ, 80 bit ngẫu nhiên)."""
    so = (gio_may() << 80) | int.from_bytes(secrets.token_bytes(10), "big")
    return bang + "_" + "".join(_CHU_MA[(so >> (5 * i)) & 31] for i in range(25, -1, -1))


def dung_noi(goc, thu_muc_chia) -> NoiDuLieu:
    """Nơi dữ liệu của tiến trình. Lần đầu thì dựng; gọi lại với đúng hai đường đó thì trả chính đối tượng cũ; gọi với
    đường khác thì dừng: không tiến trình nào cầm hai nơi dữ liệu, kể cả gốc thật và gốc thử."""
    with _CHOT_NOI:
        if _NOI:
            cu = _NOI[0]
            if (str(cu.goc), str(cu.thu_muc_chia)) == (str(goc), str(thu_muc_chia)):
                return cu
            raise DungKhoiDong("một tiến trình chỉ cầm một nơi dữ liệu: tiến trình này đã mở một gốc dữ liệu khác; "
                               "gốc thật và gốc thử là hai lần chạy riêng")
        try:
            noi = NoiDuLieu(goc, thu_muc_chia)
        except TuChoi as e:
            raise DungKhoiDong(f"{e}. {_VE_DUONG}") from None
        _NOI.append(noi)
        return noi


def xet_duong(noi) -> None:
    """Gốc và thư mục chìa đang có và là đường thật, viết đúng từng chữ. Sai thì dừng với lời của tầng kho."""
    try:
        noi.goc_that()
        noi.thu_muc_chia_that()
    except (TuChoi, LoiKho) as e:
        raise DungKhoiDong(f"{e}. {_VE_DUONG}") from None


def gan_loc_nhat_ky() -> None:
    """Gắn bộ lọc che (mã 30.22) vào nhật ký gốc và nhật ký, log truy cập của máy chủ, cùng mọi bộ ghi đang có của
    chúng. Gọi lại không gắn hai lần; khung máy chủ gọi lại sau khi nó thêm bộ ghi của mình."""
    for ten in _TEN_NHAT_KY:
        nk = logging.getLogger(ten)
        for vat in (nk, *nk.handlers):
            if not any(isinstance(b, LocNhatKy) for b in vat.filters):
                vat.addFilter(LocNhatKy())


@dataclass(frozen=True)
class TinhTrang:
    co_chu: bool
    so_vet_lanh: bool | None  # trống khi chưa có Chủ (chưa có sổ nào để kiểm)
    nhan_lenh_ra_ngoai: bool  # sai khi chưa có Chủ hay Sổ vết của kho hệ thống hỏng
    chia_tam: bool  # kho khoá đang dùng chìa tạm
    khoa_hong: tuple[str, ...]  # mã của các khoá không giải được, phải nhập lại
    ly_do_so_vet: str | None = None


class LoiDaKhoiDong:
    """Lõi sau khi khởi động. `noi` và `so` (Sổ người; trống khi chưa có Chủ) đưa cho mọi tầng. Lối đăng nhập, bốn
    khoá con và hàm ký không nằm ở ô nào của đối tượng này. Ô `dang_nhap` là TẦNG đăng nhập của cả tiến trình (lát
    1.11; trống khi bên gọi không nối): tầng đó giữ lối đăng nhập trong sổ kín của nó, không hàm nào trả lối ra."""

    def __init__(self, noi, ham_dung_chu, ham_so_vet, chia_tam, khoa_hong):
        self.noi, self.so, self.dang_nhap = noi, None, None
        self._ham_dung_chu, self._ham_so_vet = ham_dung_chu, ham_so_vet
        self._chia_tam, self._khoa_hong, self._kiem = chia_tam, khoa_hong, None

    def tinh_trang(self) -> TinhTrang:
        lanh = None if self._kiem is None else bool(self._kiem.lanh)
        return TinhTrang(co_chu=self.so is not None, so_vet_lanh=lanh,
                         nhan_lenh_ra_ngoai=self.so is not None and lanh is True, chia_tam=self._chia_tam,
                         khoa_hong=self._khoa_hong, ly_do_so_vet=None if self._kiem is None else self._kiem.ly_do)

    def dung_chu(self, ten, ten_bo_nao, dau_hieu, luc) -> tuple[str, str]:
        """Dựng Chủ đầu tiên rồi mở Sổ người. Chỉ gọi được ở trạng thái chưa có Chủ; tầng dưới chỉ nhận dấu hiệu
        của cổng tại máy có chìa. Trả (mã Chủ, mã bộ não đầu)."""
        if self.so is not None:
            raise TuChoi("dựng Chủ: máy chủ này đã có Chủ")
        return self._ham_dung_chu(self, ten, ten_bo_nao, dau_hieu, luc)

    def dung_so_vet(self, kho) -> SoVetThat:
        """Sổ vết trên một kho đã mở, luôn có hàm ký và hàm giờ. Mọi Sổ vết máy chủ dựng đi qua hàm này."""
        return self._ham_so_vet(kho)


def khoi_dong(goc, thu_muc_chia, *, trao_dang_nhap, bao=print, sinh_ma=sinh_ma, gio=gio_may, tra_khach=None,
              thanh_vien_nhom=None) -> LoiDaKhoiDong:
    """Khởi động lõi trên một gốc dữ liệu đã cài đặt. `trao_dang_nhap(lối đăng nhập)` được gọi đúng một lần, lúc Sổ
    người mở (ngay, hoặc sau `dung_chu`). Dừng thì ném `DungKhoiDong` kèm lý do; không chạy bằng khoá tạm."""
    if not callable(trao_dang_nhap) or not callable(bao):
        raise TuChoi("khởi động: cần hàm nhận lối đăng nhập và hàm báo")
    gan_loc_nhat_ky()
    noi = dung_noi(goc, thu_muc_chia)
    xet_duong(noi)
    if not noi.khoa.is_file():
        raise DungKhoiDong(f"gốc dữ liệu này chưa cài đặt (chưa có kho khoá). Chạy: {LENH_CAI_DAT}")
    try:
        doc_cau_hinh(noi.cau_hinh, bao=bao)
    except ChuaCoCauHinh:
        raise DungKhoiDong(f"chưa có tệp cấu hình: bước cài đặt chưa chạy xong. Chạy lại: {LENH_CAI_DAT}") from None
    except CauHinhBiKhoa as e:
        raise DungKhoiDong(f"tệp cấu hình đang bị khoá, lõi dừng, không chạy bằng bản cũ: {e}") from None
    except LoiKho as e:
        raise DungKhoiDong(f"không đọc được cấu hình: {e}") from None

    khoa = {}
    for viec in khoa_loi.VIEC:  # đủ bốn việc, trước mọi việc khác của tiến trình
        try:
            khoa[viec] = khoa_loi.khoa_con_cua_loi(noi, viec)
        except khoa_loi.KhoaConDaLay:
            raise DungKhoiDong(f"KHOÁ CỦA LÕI: khoá con {viec} đã được lấy trước lối khởi động, trong chính tiến "
                               "trình này. Có code khác đã lấy trước: dừng hẳn, không chạy tiếp") from None
        except Exception as e:  # mất chìa, lệch chìa, quyền tệp bị nới, kho lạ, kho đang bị khoá...
            raise DungKhoiDong(f"không lấy được khoá của lõi ({type(e).__name__}: {e}). Lõi không khởi động và không "
                               "chạy bằng khoá tạm") from None
    khoa_ky = khoa["ky_moc_vet"]

    def ky(chu) -> str:
        return hmac.new(khoa_ky, str(chu).encode("utf-8"), hashlib.sha256).hexdigest()

    try:
        hong = tuple(khoa_loi.soat_kho_khoa_luc_khoi_dong(noi))
    except Exception as e:
        raise DungKhoiDong(f"không soát được kho khoá ({type(e).__name__}: {e})") from None
    if hong:
        bao(f"KHOÁ PHẢI NHẬP LẠI: {len(hong)} khoá trong kho khoá không giải được: {', '.join(hong)}")
    chia_tam = chia.dang_dung_chia_tam(noi)
    if chia_tam:
        bao("Kho khoá đang dùng chìa tạm (tệp chìa trên đĩa, chưa bọc bằng cơ chế giữ chìa của Windows).")

    def mo_so(loi) -> None:
        try:
            so, dang_nhap = mo_so_nguoi(noi, sinh_ma, khoa["bam_dinh_danh"], tra_khach=tra_khach,
                                        thanh_vien_nhom=thanh_vien_nhom, ky=ky,
                                        khoa_dang_nhap=khoa["ma_hoa_dang_nhap"])
        except Exception as e:
            raise DungKhoiDong(f"không mở được Sổ người ({type(e).__name__}: {e}). Hỏng giữa chừng thì dừng tiến "
                               "trình, không thử mở lại") from None
        loi.so = so
        trao_dang_nhap(dang_nhap)
        loi._kiem = so.kiem_so_vet()
        if not loi._kiem.lanh:
            bao(f"SỔ VẾT HỎNG: Sổ vết của kho hệ thống không lành ({loi._kiem.ly_do}). Máy chủ không nhận lệnh ra "
                "ngoài cho tới khi anh xem.")

    def ham_dung_chu(loi, ten, ten_bo_nao, dau_hieu, luc):
        ma_chu, ma_bo_nao = dung_chu_dau_tien(noi, ten, ten_bo_nao, dau_hieu, sinh_ma, luc, ky=ky)
        mo_so(loi)
        return ma_chu, ma_bo_nao

    def ham_so_vet(kho):
        return SoVetThat(kho, sinh_ma, ky=ky, gio=gio)

    loi = LoiDaKhoiDong(noi, ham_dung_chu, ham_so_vet, chia_tam, hong)
    if noi.he_thong.exists():
        mo_so(loi)
    else:
        bao("Chưa có Chủ: mọi cửa trả câu chưa mở, chỉ đường tạo tài khoản Chủ ở cổng tại máy gọi được.")
    return loi


def khoi_dong_co_dang_nhap(goc, thu_muc_chia, *, bao=print, tham_so_bam=None, **kw) -> LoiDaKhoiDong:
    """Khởi động lõi và nối ĐÚNG MỘT tầng đăng nhập cho cả tiến trình (phiếu 1.11, bước 6): lối đăng nhập mà lối khởi
    động trao đi thẳng vào tầng đó, ngay (máy đã có Chủ) hoặc lúc Chủ đầu tiên được dựng. Tầng nằm ở ô `dang_nhap`
    của lõi trả về: đường tài khoản và cửa vào dùng chung đúng đối tượng này. `tham_so_bam` là cho bài (băm nhẹ)."""
    from loi.nguoi.dang_nhap import TangDangNhap

    cho, tang = [], []

    def trao(loi_dang_nhap) -> None:
        if tang:
            tang[0].nhan_loi(loi_dang_nhap)
        else:  # máy đã có Chủ: lối được trao ngay trong lúc khởi động, khi tầng chưa dựng xong
            cho.append(loi_dang_nhap)

    loi = khoi_dong(goc, thu_muc_chia, trao_dang_nhap=trao, bao=bao, **kw)
    goc_that = loi.noi.goc_that()
    tang.append(TangDangNhap(goc_that) if tham_so_bam is None else TangDangNhap(goc_that, tham_so_bam=tham_so_bam))
    if cho:
        tang[0].nhan_loi(cho.pop())
    loi.dang_nhap = tang[0]
    return loi


LENH_CUU = {"cuu-mat-khau": "cứu mật khẩu", "cuu-hai-lop": "cứu hai lớp"}


def cuu(goc: Path, thu_muc_chia: Path, viec: str, ten, in_ra=print, *, hoi_mat_khau=None, da_xong=None) -> int:
    """Cho `dung\\chay.py cuu-mat-khau <tên>` và `cuu-hai-lop <tên>`: hai lệnh cứu chạy tại máy (phiếu 1.11, bước
    4). Ai chạy được lệnh này là người ngồi ở chính máy, đọc được gốc dữ liệu và thư mục chìa: lệnh mang dấu hiệu của
    cổng tại máy có chìa. Mật khẩu mới hỏi hai lần bằng `getpass` (không hiện khi gõ, không nhận qua tham số, không
    in ra). Trả 0 khi làm được, 2 khi không. `da_xong(lõi)` là cho bài."""
    import getpass

    from loi.hop_dong.m1_nguoi import DauHieu
    from loi.nguoi.dang_nhap import CAU_MAT_KHAU_NGAN, MatKhauYeu

    if viec not in LENH_CUU or type(ten) is not str or not ten.strip():
        in_ra("Thiếu tên đăng nhập. Ví dụ: uv run dung\\chay.py cuu-mat-khau \"Tên đăng nhập\"")
        return 2
    try:
        loi = khoi_dong_co_dang_nhap(goc, thu_muc_chia, bao=in_ra)
    except DungKhoiDong as e:
        in_ra(f"KHÔNG CỨU ĐƯỢC: {e}")
        return 2
    try:
        if loi.so is None:
            in_ra("Máy này chưa có Chủ: chưa có tài khoản nào để cứu. Mở Zero rồi tạo tài khoản Chủ trước.")
            return 2
        dau = DauHieu(dinh_danh="lenh-cuu-tai-may", cong="tai_may", co_chia_tai_may=True)
        if viec == "cuu-hai-lop":
            if not loi.dang_nhap.cuu_hai_lop(ten, dau, gio_may()):
                in_ra("Không có ai mang tên đăng nhập này. Chưa đổi gì.")
                return 2
            in_ra("Đã tắt xác thực hai lớp của người này. Mật khẩu giữ nguyên; vào Zero rồi bật lại hai lớp nếu muốn.")
            return 0
        hoi = hoi_mat_khau or getpass.getpass
        mat_khau = hoi("Mật khẩu mới (không hiện khi gõ): ")
        if mat_khau != hoi("Gõ lại mật khẩu mới: "):
            in_ra("Hai lần gõ không giống nhau. Chưa đổi gì.")
            return 2
        try:
            if not loi.dang_nhap.cuu_mat_khau(ten, mat_khau, dau, gio_may()):
                in_ra("Không có ai mang tên đăng nhập này. Chưa đổi gì.")
                return 2
        except MatKhauYeu:
            in_ra(CAU_MAT_KHAU_NGAN + " Chưa đổi gì.")
            return 2
        in_ra("Đã đặt mật khẩu mới. Mọi thiết bị của người này phải đăng nhập lại; xác thực hai lớp, nếu đang bật, "
              "vẫn hỏi mã.")
        return 0
    finally:
        if da_xong is not None:
            da_xong(loi)


def chay(goc: Path, thu_muc_chia: Path, in_ra=print, *, cong=None, thu_muc_duong=None, da_mo=None) -> int:
    """Cho `dung\\chay.py`: khởi động lõi, in tình trạng, rồi đứng chờ ở hai cổng (khung của `may_chu\\khung\\`) tới
    khi có người dừng. Trả 0 khi đã chạy rồi dừng êm, 2 khi không khởi động được.
    `cong` (cổng tại máy, cổng ngoài), `thu_muc_duong` và `da_mo` (được gọi với khung đã chiếm cổng, ngay trước khi
    đứng chờ) là cho bài; lệnh thật không đưa. Tầng đăng nhập (lát 1.11) nối ở đây: một đối tượng cho cả máy chủ,
    ở ô `dang_nhap` của lõi."""
    try:
        loi = khoi_dong_co_dang_nhap(goc, thu_muc_chia, bao=in_ra)
        from loi.may_chu import mo_tai_may
        from loi.may_chu.cua_vao import CuaVao
        from may_chu.khung.hai_cong import HaiCong
        from may_chu.khung.ung_dung import cua_vao_web

        loi_mo = mo_tai_may.LoiMoTaiMay(mo_tai_may.chia_tai_may(loi.noi, bao=in_ra))
        may = HaiCong(loi, loi_mo, cong=cong or (mo_tai_may.CONG_TAI_MAY, mo_tai_may.CONG_NGOAI),
                      thu_muc_duong=thu_muc_duong, cua_vao=cua_vao_web(CuaVao(loi)))
        cac_cong = may.mo()
    except DungKhoiDong as e:
        in_ra(f"ZERO KHÔNG KHỞI ĐỘNG: {e}")
        return 2
    tt = loi.tinh_trang()
    in_ra(f"Lõi của Zero đã khởi động trên {goc}.")
    in_ra("Đã có Chủ, Sổ người đã mở." if tt.co_chu else "Trạng thái: chưa có Chủ.")
    if tt.co_chu:
        in_ra("Sổ vết của kho hệ thống: lành." if tt.so_vet_lanh else "Sổ vết của kho hệ thống: HỎNG, không nhận "
              "lệnh ra ngoài.")
    in_ra(f"Zero đang chạy. Cổng tại máy: http://127.0.0.1:{cac_cong['tai_may']}/  Cổng ngoài: "
          f"http://127.0.0.1:{cac_cong['ngoai']}/")
    in_ra(f"Mở Zero trên máy này, ở một cửa sổ lệnh khác: {mo_tai_may.LENH_MO}. Dừng: Ctrl+C.")
    if da_mo is None:
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
        gan_loc_nhat_ky()
    else:
        da_mo(may)
    try:
        may.phuc_vu()
    except KeyboardInterrupt:
        pass
    in_ra("Zero đã dừng.")
    return 0
