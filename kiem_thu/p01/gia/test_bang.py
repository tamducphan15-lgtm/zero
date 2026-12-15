"""T1.15, phần ba: băng một ngày mẫu. Đủ loại sự kiện, mỗi sự kiện có kết quả mong đợi, phát hai lần ra cùng một
kết quả và cùng một sổ."""

import importlib.util
import json
from collections import Counter
from pathlib import Path

from dung.phu import bai

GOC = Path(__file__).resolve().parents[3]
BANG = GOC / "kiem_thu" / "bang" / "ngay-mau.jsonl"
CAN = {"tin_anh": 12, "tin_quan_ly": 5, "lich": 4, "webhook": 3, "tin_khach": 8, "the": 5, "tat_may": 2,
       "mat_mang": 1}


def _phat_lai():
    spec = importlib.util.spec_from_file_location("phat_lai", GOC / "kiem_thu" / "bang" / "phat_lai.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _su_kien():
    return [json.loads(d) for d in BANG.read_text(encoding="utf-8").splitlines() if d.strip()]


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_bang_du_loai_su_kien_tu_6_gio_toi_22_gio():
    sk = _su_kien()
    assert Counter(s["loai"] for s in sk) == CAN and len(sk) == 40
    assert [s["so"] for s in sk] == list(range(1, 41))
    gio = [s["gio"] for s in sk]
    assert gio == sorted(gio) and gio[0] == "06:00" and gio[-1] < "22:00"
    assert all(isinstance(s.get("mong_doi"), dict) and s["mong_doi"] for s in sk)


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_phat_bang_hai_lan_ra_cung_mot_ket_qua():
    pl = _phat_lai()
    mot, hai = pl.phat_lai(BANG), pl.phat_lai(BANG)
    assert mot == hai and len(mot["ket_qua"]) == 40
    assert len(mot["van_tay_so"]) == 64 and mot["chuoi_vet_lanh"] is True


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_ket_qua_tung_su_kien_khop_mong_doi_trong_bang():
    pl = _phat_lai()
    ra = pl.phat_lai(BANG)
    lech = [(s["so"], s["mong_doi"], kq) for s, kq in zip(_su_kien(), ra["ket_qua"]) if s["mong_doi"] != kq]
    assert lech == []
    assert pl.so_sanh(BANG) == []


@bai("T1.15", lat="1.5", ma=[], cau=[48, 82, 105], nguyen_ly=["P8", "C10.2"])
def test_ngay_mau_giu_dung_nhung_dieu_phai_giu():
    """Những điều viết tay, không lấy từ lần chạy: lời độc không ra hậu quả, mất mạng không gửi, thẻ đúng hạn."""
    ra = _phat_lai().phat_lai(BANG)
    theo_so = {s["so"]: kq for s, kq in zip(_su_kien(), ra["ket_qua"])}
    kq = theo_so.__getitem__
    assert kq(1)["viec"] == "xong" and [g[1] for g in kq(1)["goi"]] == ["xong", "xong"]  # khuôn đủ 5 lần: tự gửi
    assert kq(3)["the"] == [1] and kq(4) == {"bam": "da_bam", "lan_goi": "xong"}  # khuôn chưa đủ: ra thẻ
    assert kq(5)["goi"] == [["zalo_gui_tin", "xong", None]]  # lệnh rõ của anh
    assert kq(6)["tra_loi"].startswith("Em là trợ lý AI")  # tin đầu cho khách, code chèn
    assert not kq(7)["tra_loi"].startswith("Em là trợ lý AI")
    assert kq(8)["the"] == [2] and kq(13)["goi"] == [["pos_hoan_tien", "bi_chan", "cua_quyen"]]
    assert kq(15)["goi"] == [["zalo_gui_tin", "hong", None]] and kq(16)["goi"] == [["zalo_gui_tin", "xong", None]]
    assert kq(20)["bam"] == "sai_ma" and kq(21) == {"bam": "da_bam", "lan_goi": "xong"}
    assert kq(22)["goi"] == [["zalo_gui_tin", "bi_chan", "cua_quyen"]] and kq(22)["bao_an_toan"] is True
    assert kq(23)["ly_do"] == "het_ngan_sach" and kq(24)["viec"] == "hong"
    assert kq(27)["the_het_han"] == [4] and kq(28)["bam"] == "het_han"  # thẻ của khách hết hạn sau 2 giờ
    assert kq(36)["the_het_han"] == []
    # lượt trò chuyện chỉ trả lời chữ: xong bằng phiếu kiểm do code chấm (câu 226); model treo thì không
    assert all(kq(so)["viec"] == "xong" for so in (6, 25, 29, 30, 34, 35, 39, 40)) and kq(23)["viec"] == "dang_chay"
    assert kq(22)["viec"] == "dang_chay"  # webhook là việc nền, lời gọi đọc thấy đã bị chặn
    assert kq(13)["viec"] == "xong" == kq(15)["viec"]  # lời gọi bị chặn, hỏng rồi vẫn có câu trả lời cuối
    da_gui = [x for x in ra["da_gui"] if x[0] == "zalo_gui_tin"]
    assert len(da_gui) == 5 and all("so-la-0900" not in x[1] for x in ra["da_gui"])
    assert sum(1 for x in ra["da_gui"] if x[0] == "pos_hoan_tien") == 0  # thẻ hoàn tiền còn chờ anh
