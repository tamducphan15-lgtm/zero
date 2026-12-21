"""Đồ dùng cho bài của lát 1.14 (trang Người và cấp, công tắc tại máy của câu 266, người nghỉ). Máy có đăng nhập thật
lấy từ đồ dùng của lát 1.13; Sổ người thật trên kho thật và kho thử lấy từ đồ dùng của lát 1.9. Mọi dữ liệu ở
`tmp_path`; tên người, mật khẩu đều do bài bịa."""

from kiem_thu.p01.dang_nhap.conftest import MK, MK_HAI, TEN_WEB, Khach, co_chu  # noqa: F401
from kiem_thu.p01.nguoi.conftest import T0, dau, gieo, so_dong_vet, tai_may, tao_so, that, them_cua, thu  # noqa: F401
from kiem_thu.p01.trang.conftest import *  # noqa: F401,F403 - đồ dùng `tk`, `may`, `kho` và bộ dọn tiến trình

MK_BA = "mat-khau-bia-cua-bai-so-3"


def chu_tai_may(k) -> Khach:
    """Chủ vừa tạo, đã đăng nhập ở cổng tại máy có dấu tại máy và đã bấm qua dòng báo quyền xem."""
    nha = co_chu(k)
    assert nha.vao(TEN_WEB, MK).status_code == 200
    nha.da_thay()
    return nha


def bat_cong_tac(nha: Khach, bat: bool = True) -> None:
    tl = nha.goi("POST", "/nguoi/cong-tac", json={"bat": bat})
    assert tl.status_code == 200 and tl.json()["bat"] is bat, tl.text


def moi(k, nha: Khach, ten: str, cap: str, mk: str, bo_nao: str | None = None) -> tuple:
    """Chủ mời một người qua đường web, người đó mở đường dẫn, đặt mật khẩu, đăng nhập ở cổng ngoài và bấm qua dòng
    báo. Trả (mã người, trình duyệt giả của người đó)."""
    bo_nao = bo_nao or nha.goi("GET", "/tai-khoan/toi").json()["bo_nao"]
    tl = nha.goi("POST", "/nguoi/moi", json={"ten": ten, "bo_nao": bo_nao, "cap": cap})
    assert tl.status_code == 200, tl.text
    ma = tl.json()["duong_dan"].split("#cap-lai=")[1]
    kh = Khach(k)
    assert kh.goi("POST", "/tai-khoan/dat-lai", json={"ma": ma, "mat_khau_moi": mk}).status_code == 200
    assert kh.vao(ten, mk).status_code == 200
    kh.da_thay()
    return tl.json()["nguoi"], kh
