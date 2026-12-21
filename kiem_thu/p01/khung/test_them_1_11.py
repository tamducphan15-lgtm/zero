"""Lát 1.11, phiên 1.11a: hai chỗ sửa vừa đủ ở khung (điều phối mở 21/12, mục 7 phiếu 1.11).

- Lối khởi động kiểm Sổ vết của kho hệ thống bằng hàm công khai `kiem_so_vet` của Sổ người, không đọc ô trong nữa.
- `DELETE /khoa-ai/<mã>` chỉ thu hồi cửa loại khoá AI: mã của cửa Telegram hay cửa khác thì trả như không có.
Mọi dữ liệu ở `tmp_path`."""

from pathlib import Path

from dung.phu import bai
from kiem_thu.p01.khung.test_cua_vao import goi, tg  # noqa: F401 - `tg` là đồ dùng của bài
from kiem_thu.p01.khung.test_khoa_ai import _banh_tai_may, _mang
from kiem_thu.p01.nguoi.conftest import T0

# NHÃN TẠM của phiên 1.11a: xem lời chú ở `kiem_thu\p01\dang_nhap\test_dang_nhap.py`. Phiên 1.11c đổi dòng dưới.
NHAN = dict(lat="1.10", ma=["35.73"], cau=[], nguyen_ly=["P6"])
GOC = Path(__file__).resolve().parents[3]


@bai("T1.25", **NHAN)
def test_loi_khoi_dong_kiem_so_vet_bang_ham_cong_khai_khong_doc_o_trong_cua_so_nguoi(may):
    nguon = (GOC / "loi" / "may_chu" / "khoi_dong.py").read_text(encoding="utf-8")
    assert "._so_vet" not in nguon and "so.kiem_so_vet()" in nguon
    loi = may.co_chu()
    tt = loi.tinh_trang()
    assert (tt.co_chu, tt.so_vet_lanh, tt.nhan_lenh_ra_ngoai) == (True, True, True) and not tt.ly_do_so_vet
    # sổ vết bị sửa thì lần khởi động sau báo hỏng, qua đúng hàm công khai đó
    loi.so._kho.nd.execute("UPDATE vet SET noi_dung_da_che = 'đã bị sửa sau khi ghi' WHERE rowid = 1")
    may.tat()
    tt = may.chay().tinh_trang()
    assert (tt.co_chu, tt.so_vet_lanh, tt.nhan_lenh_ra_ngoai) == (True, False, False) and tt.ly_do_so_vet
    assert any("SỔ VẾT HỎNG" in d for d in may.bao)


@bai("T1.25", **NHAN)
def test_duong_thu_hoi_khoa_ai_chi_thu_hoi_cua_loai_khoa_ai(tg):  # noqa: F811
    k = tg.dung()
    banh = _banh_tai_may(k)
    cua_tg = k.so._them_cua(k.chu, "telegram", "chu-telegram-bia", T0)
    khoa = goi(k, "POST", "/khoa-ai", cong="tai_may", headers=banh, bo_nao=k.a, json={"pham_vi": "chat"}).json()

    def con(ma):
        return k.so._kho.nd.execute("SELECT luc_thu_hoi IS NULL FROM cua_vao WHERE ma = ?", (ma,)).fetchone()[0] == 1

    tl = goi(k, "DELETE", f"/khoa-ai/{cua_tg}", cong="tai_may", headers=banh, bo_nao=k.a)
    assert tl.status_code == 403 and con(cua_tg), "cửa Telegram của Chủ không bị thu hồi qua đường của khoá AI"
    assert goi(k, "GET", "/vao/toi", headers=_mang(khoa["khoa"])).status_code == 200
    tl = goi(k, "DELETE", f"/khoa-ai/{khoa['ma']}", cong="tai_may", headers=banh, bo_nao=k.a)
    assert tl.status_code == 200 and tl.json() == {"thu_hoi": True} and not con(khoa["ma"]) and con(cua_tg)
    assert goi(k, "GET", "/vao/toi", headers=_mang(khoa["khoa"])).status_code == 403
