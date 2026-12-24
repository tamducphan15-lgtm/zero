"""Việc nhiều mục: tự làm tới hết qua nhiều phiên, một thanh tiến độ, một câu trả lời, dừng tắt hết lượt đều làm tiếp mà không làm lại mục đã xong."""
import asyncio
import json
import time

import pytest
from test_telegram import _may, may, tg  # noqa: F401

from zero import dong_co, kho, luot, viec_dai


@pytest.fixture(autouse=True)
def nhanh(monkeypatch):
    monkeypatch.setattr(viec_dai, "DOT", 3)
    monkeypatch.setattr(viec_dai, "NGHI", (0.05, 0.05))


def cau(muc: list[str]) -> str:
    return "zero chia_muc " + json.dumps({"ten": "Đọc hoá đơn", "muc": muc, "cach_lam": "ghi số tiền"}, ensure_ascii=False)


def muc_so(khach, dai: dict) -> list[str]:
    return [m["trang_thai"] for m in khach.goi("GET", f"/api/viec-dai/{dai['ma']}/muc")]


def tep(khach, ten: str) -> int:
    """Mục này đã được làm (ghi tệp) mấy lần, tính theo bước thật của mọi câu trả lời."""
    bo = khach.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    return sum(b["nhan"] == f"Ghi {ten}.txt" and b["trang_thai"] == "xong" for t in kho.doc(bo, "SELECT cac_buoc FROM tin") for b in json.loads(t["cac_buoc"]))


def test_lam_het_qua_nhieu_phien_mot_cau_tra_loi_so_dem_dung_so(nhi):
    ten = [f"het {i}" for i in range(1, 8)] + ["het hỏng 8", "het lười 9"]
    ht, ma = nhi.gui(cau(ten))
    sk = nhi.nghe(ma)
    tin = sk[-1]["tin"]
    assert tin["trang_thai"] == "loi" and "Hai phiên liền" in tin["loi"]  # mục lười không bao giờ có bước thật nên không bao giờ được tính là xong
    assert tin["chu"].startswith("**Xong 7 trên 9 mục.** Bỏ qua 1 mục:\n- het hỏng 8: kết quả het hỏng 8") and "Còn 1 mục" in tin["chu"]
    assert tin["dai"]["xong"] == 7 and muc_so(nhi, tin["dai"]) == ["xong"] * 7 + ["bo", "cho"]
    assert all(tep(nhi, t) == 1 for t in ten[:7])
    tien = [s["dai"]["xong"] for s in sk if s["kieu"] == "dai"]
    assert tien == sorted(tien) and tien[0] == 0 and len(nhi.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]) == 2
    bao = nhi.goi("GET", "/api/bao")["ds"][0]
    assert bao["loai"] == "hong" and bao["tin"] == ma


def test_bao_cao_cuoi_doc_ket_qua_trong_so_va_quy_uoc_theo_sang_phien_sau(nhi):
    ten = [f"cuối {i}" for i in range(1, 7)]
    ht, ma = nhi.gui(cau(ten))
    tin = nhi.nghe(ma)[-1]["tin"]
    assert tin["trang_thai"] == "xong" and tin["chu"].startswith("**Xong 6 trên 6 mục.**\n\nBáo cáo cuối.") and "[6] cuối 6 (xong): kết quả cuối 6" in tin["chu"]
    assert "Hết đợt" not in tin["chu"]
    phien = [p.read_text("utf-8") for p in (kho.goc / "phien-gia").glob("*") if len(p.name) == 16]
    dot2 = [p for p in phien if "[4] cuối 4" in p and "# Các mục của phiên này" in p]
    assert "viết hoa tên" in dot2[0] and "[1] cuối 1" not in dot2[0] and "ghi số tiền" in dot2[0]  # phiên mới, chỉ mang mục còn lại, cách làm và quy ước
    assert "Báo cáo cuối" in nhi.hoi("nhac lai", ht)["chu"] or "# Kết quả từng mục" in nhi.hoi("nhac lai", ht)["chu"]  # hỏi tiếp thì vẫn nhớ việc vừa xong


def test_dung_roi_noi_lam_tiep(nhi):
    ten = [f"dừng {i}" for i in range(1, 5)] + ["dừng tắt 5", "dừng 6"]
    ht, ma = nhi.gui(cau(ten))
    doi(lambda: tien(ma) == 4 and co_buoc(ma, "dừng tắt 5"))  # đã làm mục 5 mà chưa kịp ghi sổ: làm tiếp thì không làm lần nữa
    t0 = time.monotonic()
    nhi.goi("POST", f"/api/tin/{ma}/dung")
    assert time.monotonic() - t0 < 3
    tin = nhi.nghe(ma)[-1]["tin"]
    assert tin["trang_thai"] == "dung" and tin["dai"]["trang_thai"] == "dung" and tin["chu"].startswith("**Xong 4 trên 6 mục.**") and "Còn 2 mục" in tin["chu"]
    nhi.hoi("câu khác", ht)
    assert "đang dừng ở 4 trên 6" in nhi.hoi("nhac lai", ht)["chu"]  # Claude được kể là có việc đang dừng, nên nói kiểu gì cũng hiểu
    tin = nhi.hoi('zero lam_tiep {"dan_them": "làm tròn nghìn"}', ht)
    assert tin["trang_thai"] == "xong" and tin["chu"].startswith("**Xong 6 trên 6 mục.**") and all(tep(nhi, t) == 1 for t in ten)
    assert "đang dừng" not in nhi.hoi("nhac lai", ht)["chu"].rsplit("\n", 3)[-1]


def test_bam_lam_tiep_tren_trang(nhi):
    ht, ma = nhi.gui(cau([f"bấm {i}" for i in range(1, 5)] + ["bấm tắt 5"]))
    doi(lambda: tien(ma) == 4)
    nhi.goi("POST", f"/api/tin/{ma}/dung")
    moi = nhi.goi("POST", f"/api/tin/{ma}/thu-lai")["tin_zero"]["ma"]
    tin = nhi.nghe(moi)[-1]["tin"]
    assert tin["chu"].startswith("**Xong 5 trên 5 mục.**") and tep(nhi, "bấm 1") == 1


def test_zero_tat_giua_chung_thi_mo_lai_lam_tiep_trong_cung_cau_tra_loi(nhi):
    ten = [f"mở {i}" for i in range(1, 5)] + ["mở tắt 5", "mở 6"]
    ht, ma = nhi.gui(cau(ten))
    doi(lambda: tien(ma) == 4 and co_buoc(ma, "mở tắt 5"))
    may_ = luot.dang_chay[ma].viec.get_loop()
    asyncio.run_coroutine_threadsafe(luot.dung_het(luot.BI_TAT), may_).result(10)
    luot.don_sau_khi_tat()
    assert [t["trang_thai"] for t in nhi.goi("GET", f"/api/hoi-thoai/{ht}")["tin"]] == ["xong", "dang"]
    asyncio.run_coroutine_threadsafe(viec_dai.mo_lai(), may_).result(10)
    tin = nhi.nghe(ma)[-1]["tin"]
    assert tin["trang_thai"] == "xong" and tin["chu"].startswith("**Xong 6 trên 6 mục.**") and all(tep(nhi, t) == 1 for t in ten)


def test_het_luot_thi_doi_roi_lam_tiep_khong_bao_loi(nhi):
    sk = nhi.nghe(nhi.gui(cau(["lượt 1", "lượt 2", "lượt hết lượt 3", "lượt 4", "lượt 5"]))[1])
    cho = [s["dai"]["cho"] for s in sk if s["kieu"] == "dai" and s["dai"]["cho"]]
    assert "hết lượt" in cho[0] and "thử lại lúc" in cho[0]
    assert sk[-1]["tin"]["chu"].startswith("**Xong 5 trên 5 mục.**") and tep(nhi, "lượt 1") == 1


def test_khong_tien_them_thi_dung_lai_bao(nhi):
    tin = nhi.nghe(nhi.gui(cau([f"kẹt {i}" for i in range(6)]))[1])[-1]["tin"]
    assert tin["trang_thai"] == "loi" and "không xong thêm mục nào" in tin["loi"] and tin["chu"].startswith("**Xong 0 trên 6 mục.**")


def test_the_cho_bam_trong_viec_dai_nhu_thuong(nhi, monkeypatch):
    """Không ai bấm thì mục đó không được tính là xong, phiên sau không gọi lại lần nữa, thẻ vẫn bấm muộn được."""
    monkeypatch.setattr(dong_co, "DOI_NGUOI_BAM", 0.05)
    ht, ma = nhi.gui(cau(["thẻ 1", "thẻ đợi bấm 2", "thẻ 3", "thẻ 4", "thẻ 5"]))
    tin = nhi.nghe(ma)[-1]["tin"]
    assert tin["chu"].startswith("**Xong 4 trên 5 mục.** Bỏ qua 1 mục:\n- thẻ đợi bấm 2")
    the, = nhi.goi("GET", f"/api/hoi-thoai/{ht}")["the"]
    assert the["trang_thai"] == "cho_muon"
    assert nhi.nghe(nhi.goi("POST", f"/api/the/{the['ma']}", dong_y=True)["tin_zero"]["ma"])[-1]["tin"]["buoc"][0]["trang_thai"] == "xong"


def test_viec_it_muc_thi_khong_chia_va_cau_thuong_khong_co_thanh_tien_do(nhi):
    tin = nhi.hoi(cau(["a", "b", "c"]))
    assert "không cần chia" in tin["chu"] and tin["dai"] is None and tin["trang_thai"] == "xong"
    assert "Chưa có việc nào chia mục" in nhi.hoi('zero xong_muc {"muc": [{"so": 1, "ket": "xong", "ket_qua": "x"}]}')["chu"]


def test_nguoi_khac_khong_xem_duoc(tam, nhi):
    dai = nhi.nghe(nhi.gui(cau([f"riêng {i}" for i in range(5)]))[1])[-1]["tin"]["dai"]
    tam.goi("GET", f"/api/viec-dai/{dai['ma']}/muc", 404)


def test_cau_khac_trong_cuoc_van_duoc_tra_loi_xen_vao(nhi):
    ht, ma = nhi.gui(cau([f"xen {i}" for i in range(1, 13)]))
    doi(lambda: tien(ma) >= 1)
    _, ma2 = nhi.gui("đang làm tới đâu", ht)
    assert nhi.nghe(ma2)[-1]["tin"]["trang_thai"] == "xong"
    assert ma in luot.dang_chay
    assert nhi.nghe(ma)[-1]["tin"]["chu"].startswith("**Xong 12 trên 12 mục.**")


def test_telegram_mot_tin_tien_do_duoc_sua_dan_va_mot_bao_cao(may, monkeypatch):  # noqa: F811
    may.nhan(cau([f"tele {i}" for i in range(1, 6)] + ["tele tắt 6"]))
    doi(lambda: any("5/6 mục" in t["chu"] for t in may.tin()))
    tien_do = [t for t in may.tin() if t["message_id"] > may.da_xem]
    assert len(tien_do) == 1 and "Đọc hoá đơn" in tien_do[0]["chu"]
    may.nhan("/dung")
    assert "Xong 5 trên 6 mục." in may.tra("Xong 5")["chu"]


# ---------- giúp bài ----------
def tien(ma: str) -> int:
    l = luot.dang_chay.get(ma)
    return l.dai["xong"] if l and l.dai else -1


def co_buoc(ma: str, ten: str) -> bool:
    return any(ten in b["nhan"] and b["trang_thai"] == "xong" for b in list(luot.dang_chay[ma].buoc.values()))


def doi(dieu, han: float = 60):  # chỉ là hạn bỏ cuộc: bài việc dài qua Telegram mất 6 giây lúc máy rảnh, gần 20 giây lúc máy bận
    het = time.monotonic() + han
    while time.monotonic() < het:
        if dieu():
            return
        time.sleep(0.01)
    raise AssertionError("đợi mãi không thấy")
