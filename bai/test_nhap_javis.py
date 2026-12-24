"""Nhập từ Javis: quét đủ, nhập xong Zero biết, nhập lại không nhân đôi, hoàn tác sạch mà không đụng thứ đã sửa, bản gốc không đổi một byte, khoá không lọt sang."""
import hashlib
import json
import os
import time
from pathlib import Path

import javis_gia
import pytest

from zero import kho, luot
from zero.mang import nhap_javis as nj
from zero.mang import tri_nho


@pytest.fixture
def javis(tmp_path) -> Path:
    return javis_gia.dung(tmp_path / "Cửa hàng áo")


@pytest.fixture
def chu(vao):
    """Chủ, trong một bộ não mới."""
    k = vao("Tâm")
    k.bo = k.goi("POST", "/api/bo-nao", ten=f"Mới {kho.ma_moi()}")["ma"]
    k.http.headers["X-Bo-Nao"] = k.bo
    k.tep = kho.thu_muc_tep(k.bo)
    return k


def dau(goc: Path) -> dict:
    return {p.relative_to(goc).as_posix(): (hashlib.md5(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns, p.stat().st_file_attributes) for p in goc.rglob("*") if p.is_file()}


def quet(k, goc) -> dict[str, dict[str, dict]]:
    return {n["ma"]: {m["ten"]: m for m in n["muc"]} for n in k.goi("POST", "/api/nhap-javis/quet", thu_muc=str(goc))["nhom"]}


def tat_ca(k, goc, *bo) -> list[str]:
    return [m["khoa"] for n, ds in quet(k, goc).items() if n not in bo for m in ds.values() if not m["xa"]]


def doi(k) -> dict:
    het = time.monotonic() + 20
    while (l := k.goi("GET", "/api/nhap-javis")[0])["trang_thai"] in ("dang", "dang_bo"):
        assert time.monotonic() < het
        time.sleep(0.02)
    return l


def nhap(k, goc, chon) -> dict:
    k.goi("POST", "/api/nhap-javis", thu_muc=str(goc), chon=chon)
    return doi(k)


def dem(bo: str) -> dict:
    return {b: kho.mot(bo, f"SELECT count(*) n FROM {b} WHERE {x} IN (0, '')")["n"] for b, x in nj.XOA.items()}


def test_quet_ra_du_nhom_va_noi_ro_cai_nao_khong_mang(chu, javis):
    r = chu.goi("POST", "/api/nhap-javis/quet", thu_muc=str(javis))
    n = {x["ma"]: {m["ten"]: m for m in x["muc"]} for x in r["nhom"]}
    assert {k: len(v) for k, v in n.items()} == {"tri_nho": 8, "bai_hoc": 3, "ghi_chu": 7, "tep": 4, "cach_lam": 2, "chuyen_gia": 1, "quy_trinh": 1, "viec": 5, "hoi_thoai": 1}
    assert n["tri_nho"]["Xưởng Đại Cát"]["mo_ta"] == "Công việc, 20/11/2026. nơi may áo thun"
    assert "thứ Hai tới thứ Sáu" in n["viec"]["Báo sáng"]["mo_ta"] and "ngày 5 mỗi tháng" in n["viec"]["Trả tiền xưởng"]["mo_ta"] and "90 phút" in n["viec"]["Dọn email"]["mo_ta"]
    assert "0 8,17 * * *" in n["viec"]["Xem tồn kho (lịch cũ 0 8,17 * * *)"]["mo_ta"]  # lịch Zero chưa có thì nói ra, không im lặng đổi
    assert n["ghi_chu"]["07 - Wiki/Trên mây.md"]["xa"] and n["tri_nho"]["trên mây"]["xa"]
    assert [t for x in n.values() for t, m in x.items() if m["kin"]] == ["bot", ".mcp.json", "Mật khẩu wifi.txt", "khoa/may-chu.pem"]
    khong = {x["vi_sao"]: x["ten"] for x in r["khong"]}
    assert khong["Điều nhớ đã có điều mới thay"] == ["cu-roi"] and khong["Việc chạy tệp lệnh riêng của Javis"] == ["Chạy script"] and khong["Lời nhắc một lần đã qua giờ"] == ["Đã qua"]
    assert khong["Kỹ năng có sẵn của Javis, Zero tự làm được"] == ["notes"] and khong["Hội thoại không đọc được sạch"] == ["memory/conversations/2026-12-11.md"]
    assert khong[nj.CHUA_DOC] == ["memory/agents/cham-khach/MEMORY.md"]
    assert khong["Plugin, chỉ chạy được trong Javis"] == ["tinh-thue"]


def test_nhap_xong_zero_biet_ngay_va_ban_goc_khong_doi_mot_byte(chu, javis):
    truoc = dau(javis)
    l = nhap(chu, javis, tat_ca(chu, javis))
    assert l["trang_thai"] == "xong" and l["xong"] == l["tong"] and dau(javis) == truoc
    assert sorted(l["kq"]["kin"]) == [".mcp.json", "Mật khẩu wifi.txt", "ghi nhanh.md", "khoa/may-chu.pem", "memory/facts/bot.md"] and l["kq"]["hong"] == []
    kho_chu = b"".join(p.read_bytes() for p in (kho.goc / "bo_nao" / chu.bo).rglob("*") if p.is_file())
    assert javis_gia.TOKEN.encode() not in kho_chu and b"quangoc2026" not in kho_chu

    nho = {d["chu"][:20]: d for d in chu.goi("GET", "/api/tri-nho")["dieu"]}
    d = next(d for c, d in nho.items() if c.startswith("Xưởng Đại Cát"))
    assert "giao vải thứ Năm" in d["chu"] and (d["loai"], d["luc"][:10], d["soat"], d["qua_han"]) == ("kinh_doanh", "2026-11-20", "2027-02-18", False)
    assert [d["loai"] for d in nho.values() if d["chu"] == "Khách Lan sỉ: Chị Lan ở Gò Vấp mua sỉ mỗi tháng 40 áo."] == ["ban_than"]
    dai = next(d for d in nho.values() if "trả hàng" in d["chu"])
    assert len(dai["chu"]) <= 600 and "Từ Javis/Trí nhớ/dai.md" in dai["chu"] and "bắt đầu bằng TH" in (chu.tep / "Từ Javis/Trí nhớ/dai.md").read_text("utf-8")
    assert "Đại Cát" in chu.hoi("Xưởng Đại Cát giao vải ngày nào? nhac lai")["chu"]  # điều vừa nhập đi kèm ngay câu hỏi đầu

    assert (chu.tep / "07 - Wiki/Chất vải cotton.md").read_bytes() == (javis / "07 - Wiki/Chất vải cotton.md").read_bytes()
    assert int((chu.tep / "01 - Daily Log/2026-12-10.md").stat().st_mtime) == int((javis / "01 - Daily Log/2026-12-10.md").stat().st_mtime)
    assert not (chu.tep / "CLAUDE.md").exists() and (chu.tep / "Từ Javis/Chỉ dẫn/CLAUDE.md").exists()
    assert (chu.tep / "Từ Javis/Chuyên gia/viet-bai.md").exists() and (chu.tep / "Từ Javis/Quy trình/dang-bai.md").exists()
    assert {h["nhom"] for h in kho.doc(chu.bo, "SELECT nhom FROM nhap_muc WHERE nhom IN ('chuyen_gia','quy_trinh')")} == {"chuyen_gia", "quy_trinh"}
    cach = {c["ten"]: c for c in chu.goi("GET", "/api/cach-lam")}
    assert cach["Tính giá sỉ"]["bat"] and cach["Tính giá sỉ"]["khi_nao"] == "Tính giá sỉ từ giá vốn khi khách hỏi mua từ 20 cái trở lên." and not cach["Báo tồn"]["bat"]
    assert "Tính giá sỉ" in chu.hoi("loi dan")["chu"] and "siêu phẩm" in chu.hoi("loi dan")["chu"]
    assert {b["dung_la"]: b["bat"] for b in chu.goi("GET", "/api/bai-hoc")} == {"Không dùng chữ 'siêu phẩm'": True, "Bài dưới 80 chữ được chia sẻ nhiều hơn": False, "Bài có ảnh người thật bán tốt hơn": False}


def test_viec_theo_lich_de_tat_bat_len_duoc_va_hoi_thoai_cu_tim_duoc(chu, javis):
    nhap(chu, javis, tat_ca(chu, javis))
    viec = {v["ten"]: v for v in chu.goi("GET", "/api/viec")}
    assert len(viec) == 5 and not any(v["bat"] for v in viec.values())
    assert viec["Trả tiền xưởng"]["kieu"] == "nhac" and viec["Báo sáng"]["lich"] == {"kieu": "tuan", "thu": [0, 1, 2, 3, 4], "gio": "07:00"}
    v = chu.goi("PATCH", f"/api/viec/{viec['Báo sáng']['ma']}", bat=True)
    assert v["bat"] and v["lan_toi"]
    ht = next(h for h in chu.goi("GET", "/api/hoi-thoai") if h["ten"] == "Javis ngày 10/12/2026")
    tin = chu.goi("GET", f"/api/hoi-thoai/{ht['ma']}")["tin"]
    assert [t["chu"] for t in tin][:2] == ["Áo thun còn bao nhiêu?", "Còn 42 cái ở kho Gò Vấp.\n\nChi tiết theo cỡ: M 20, L 22."] and tin[2]["luc"][:16] == "2026-12-10T10:02"
    assert "42 cái" in chu.hoi('zero tim_hoi_thoai_cu {"tu_khoa": "kho gò vấp"}')["chu"]
    assert sum(t["tra_loi"] for t in chu.goi("GET", "/api/hoc")["tuan"]) == 1  # câu của Javis không tính vào điểm của Zero


def test_nhap_lai_khong_nhan_doi_ke_ca_khi_thu_muc_da_doi_cho(chu, javis):
    chon = tat_ca(chu, javis)
    nhap(chu, javis, chon)
    truoc, tep = dem(chu.bo), dau(chu.tep)
    assert {m["la"] for n in quet(chu, javis).values() for m in n.values() if not m["kin"] and not m["xa"]} <= {"co", "moi"}
    l = nhap(chu, javis, chon)
    assert l["kq"]["moi"] == {} and dem(chu.bo) == truoc and dau(chu.tep) == tep
    moi = javis.rename(javis.with_name("Chỗ khác"))
    assert nhap(chu, moi, chon)["kq"]["moi"] == {} and dem(chu.bo) == truoc and dau(chu.tep) == tep


def test_ben_javis_sua_thi_cap_nhat_da_sua_o_zero_thi_giu(chu, javis):
    chon = tat_ca(chu, javis)
    nhap(chu, javis, chon)
    (javis / "07 - Wiki/Bảng cỡ áo.md").write_text("M: 48 tới 56 kg. Bản mới.\n", "utf-8")
    (javis / "memory/facts/xuong-dai-cat.md").write_text("---\ntype: business\nupdated: 2026-12-20\n---\nXưởng Đại Cát nay giao vải thứ Sáu.\n", "utf-8")
    (chu.tep / "07 - Wiki/Chất vải cotton.md").write_text("Tôi đã viết lại ở Zero", "utf-8")
    (javis / "07 - Wiki/Chất vải cotton.md").write_text("Javis cũng sửa", "utf-8")
    truoc = dem(chu.bo)
    assert quet(chu, javis)["ghi_chu"]["07 - Wiki/Bảng cỡ áo.md"]["la"] == "doi"
    l = nhap(chu, javis, chon)
    assert l["kq"]["cap_nhat"] == 2 and l["kq"]["giu"] == ["07 - Wiki/Chất vải cotton.md"] and dem(chu.bo) == truoc
    assert "Bản mới" in (chu.tep / "07 - Wiki/Bảng cỡ áo.md").read_text("utf-8") and (chu.tep / "07 - Wiki/Chất vải cotton.md").read_text("utf-8") == "Tôi đã viết lại ở Zero"
    assert [d["chu"] for d in chu.goi("GET", "/api/tri-nho")["dieu"] if "Đại Cát" in d["chu"]] == ["Xưởng Đại Cát nay giao vải thứ Sáu."]


def test_hoan_tac_sach_ca_lan_nhung_giu_thu_da_sua_roi_nhap_lai_duoc(chu, javis):
    (chu.tep / "07 - Wiki").mkdir()
    (chu.tep / "07 - Wiki/Bảng cỡ áo.md").write_text("của tôi", "utf-8")
    co_san = tri_nho.them(chu.bo, chu.goi("GET", "/api/toi")["nguoi"]["ma"], "kinh_doanh", "Kho ở Quận 7")["ma"]
    truoc = dem(chu.bo)
    chon = tat_ca(chu, javis)
    l = nhap(chu, javis, chon)
    assert (chu.tep / "07 - Wiki/Bảng cỡ áo.md").read_text("utf-8") == "của tôi" and (chu.tep / "07 - Wiki/Bảng cỡ áo (Javis).md").exists()
    sua = next(d for d in chu.goi("GET", "/api/tri-nho")["dieu"] if "Shopee" in d["chu"])
    chu.goi("PATCH", f"/api/tri-nho/{sua['ma']}", chu="Quay lại Shopee từ 2027")
    chu.goi("DELETE", f"/api/nhap-javis/{l['ma']}")
    xong = doi(chu)
    assert xong["trang_thai"] == "bo" and xong["kq"]["giu"] == ["Bỏ kênh Shopee"]
    assert dem(chu.bo) == {**truoc, "dieu": 2} and {d["ma"] for d in chu.goi("GET", "/api/tri-nho")["dieu"]} == {co_san, sua["ma"]}
    assert [p.relative_to(chu.tep).as_posix() for p in chu.tep.rglob("*")] == ["07 - Wiki", "07 - Wiki/Bảng cỡ áo.md"]  # không còn tệp hay thư mục rỗng nào
    chu.goi("DELETE", f"/api/nhap-javis/{l['ma']}", ma=409)
    lai = nhap(chu, javis, chon)
    assert sum(lai["kq"]["moi"].values()) == sum(l["kq"]["moi"].values()) - 1  # điều đã sửa không bị nhân đôi


def test_tat_giua_chung_thi_nhap_lai_lam_tiep_khong_trung(chu, javis, monkeypatch):
    chon, that, so = tat_ca(chu, javis), nj._mot, []

    def mot(*a):
        so.append(1)
        if len(so) == 12:
            nj._dung.set()
        return that(*a)
    monkeypatch.setattr(nj, "_mot", mot)
    chu.goi("POST", "/api/nhap-javis", thu_muc=str(javis), chon=chon)
    het = time.monotonic() + 10
    while nj._song and time.monotonic() < het:
        time.sleep(0.02)
    nj._dung.clear()
    monkeypatch.undo()
    kho.ghi(chu.bo, "UPDATE nhap_lan SET trang_thai='dut'")  # như lúc mở lại
    kho.ghi(chu.bo, "DELETE FROM nhap_muc WHERE rowid IN (SELECT rowid FROM nhap_muc WHERE nhom='ghi_chu' LIMIT 1)")  # chép xong tệp thì mất điện, chưa kịp ghi sổ
    nhap(chu, javis, chon)
    assert dem(chu.bo) == {"dieu": 6, "bai_hoc": 3, "cach_lam": 2, "viec": 5, "hoi_thoai": 1} and not list(chu.tep.rglob("*(Javis*"))


def test_xem_truoc_dung_noi_dung_khoa_thi_khong_hien(chu, javis):
    xem = lambda khoa: chu.goi("POST", "/api/nhap-javis/xem", thu_muc=str(javis), khoa=khoa)["chu"]
    assert "co 3 phần trăm" in xem("07 - Wiki/Chất vải cotton.md") and "giao vải thứ Năm" in xem("memory/facts/xuong-dai-cat.md") and "Còn 42 cái" in xem("memory/conversations/2026-12-10.md")
    for khoa in ("ghi nhanh.md", "memory/facts/bot.md", "Mật khẩu wifi.txt"):
        assert "không mang sang" in xem(khoa) and "2026" not in xem(khoa)
    assert "OneDrive" in xem("07 - Wiki/Trên mây.md")
    chu.goi("POST", "/api/nhap-javis/xem", ma=404, thu_muc=str(javis), khoa="../ngoai.txt")


def test_tep_onedrive_chi_mang_khi_nguoi_dung_tich(chu, javis, monkeypatch):
    mo, that = [], Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda p: mo.append(p.name) or that(p))
    chon = tat_ca(chu, javis)
    assert "trên-mây.md" not in mo and "Trên mây.md" not in mo  # mở ra là máy tải về
    monkeypatch.undo()
    nhap(chu, javis, chon)
    assert not (chu.tep / "07 - Wiki/Trên mây.md").exists()
    l = nhap(chu, javis, ["07 - Wiki/Trên mây.md", "memory/facts/trên-mây.md"])
    assert l["kq"]["moi"].get("ghi_chu") == 1 and (chu.tep / "07 - Wiki/Trên mây.md").exists()
    assert l["kq"]["moi"].get("tri_nho") == 1 and any("nằm trên OneDrive" in d["chu"] for d in chu.goi("GET", "/api/tri-nho")["dieu"])


def test_chi_chu_va_chon_sai_thu_muc_thi_noi_cach_sua(chu, nhi, javis, tmp_path):
    for cach, duong, than in (("GET", "", {}), ("POST", "", {"thu_muc": str(javis), "chon": ["x"]}), ("POST", "/quet", {"thu_muc": str(javis)}), ("DELETE", "/x", {})):
        nhi.goi(cach, "/api/nhap-javis" + duong, ma=403, **than)
    assert "Cửa hàng áo" in chu.goi("POST", "/api/nhap-javis/quet", ma=400, thu_muc=str(tmp_path))["cach_sua"]  # chọn nhầm thư mục cha
    tai_cho = chu.goi("POST", "/api/bo-nao", thu_muc=str(javis))["ma"]
    chu.http.headers["X-Bo-Nao"] = tai_cho
    chu.goi("POST", "/api/nhap-javis/quet", ma=409, thu_muc=str(javis))  # chép vào chính nó là sửa bản gốc
    chu.goi("DELETE", f"/api/bo-nao/{tai_cho}", ma=200)


def test_lich_cron_ra_dung_lich():
    dung = {"0 7 * * *": {"kieu": "ngay", "gio": "07:00"}, "5 21 * * 0": {"kieu": "tuan", "thu": [6], "gio": "21:05"}, "0 9 * * 1,3": {"kieu": "tuan", "thu": [0, 2], "gio": "09:00"},
            "0 9 * * 5-7": {"kieu": "tuan", "thu": [4, 5, 6], "gio": "09:00"}, "*/15 * * * *": {"kieu": "moi", "phut": 15}, "0 */2 * * *": {"kieu": "moi", "phut": 120}, "@weekly": {"kieu": "tuan", "thu": [6], "gio": "00:00"}}
    assert {c: nj._cron(c) for c in dung} == dung
    assert [nj._cron(c) for c in ("0 7 1 1 *", "0 7 1 * 1", "0 8,17 * * *", "hỏng", "0 7 * * 9")] == [None] * 5
