"""Lệnh phát lại băng một ngày mẫu.

    uv run python kiem_thu\\bang\\phat_lai.py                 phát `ngay-mau.jsonl`, so với kết quả mong đợi
    uv run python kiem_thu\\bang\\phat_lai.py <đường băng>     phát một băng khác

Mỗi dòng của băng là một sự kiện: `so`, `gio` (giờ:phút của ngày mẫu), `loai`, phần riêng của loại, và `mong_doi`.
Tám loại: tin_anh, tin_quan_ly, lich, webhook, tin_khach, the, tat_may, mat_mang. Phần nào chưa có bản thật thì
chạy bằng bản giả: `phat_lai(duong, tao)` nhận hàm tạo thế giới, phần sau đưa thế giới có bản thật của mình vào.
Không gọi model, không ra mạng, không đọc giờ máy; phát hai lần ra cùng kết quả và cùng vân tay sổ.

Lời chú cho `mong_doi` (bản sửa thiết kế số 4):
- Lượt trò chuyện (loại tin_anh, tin_quan_ly, tin_khach) có câu trả lời cuối thì việc sang xong bằng phiếu kiểm do
  code chấm (câu 226), kể cả khi lời gọi trước đó bị chặn hay hỏng (sự kiện 13, 15; điều phối quyết đọc rộng theo
  chữ bản gốc). Lượt ra thẻ ở cho_nguoi; lượt hỏng là hong; lượt không có câu trả lời thì không xong.
- Sự kiện 22: Cửa quyền giả từ chối mọi lời gọi mang dấu doc_thay trên R0, chặt hơn bảng quyền thật (nhiều ô "đọc
  thấy" ra thẻ). Khi bản thật của M2 thay vào, `mong_doi` của sự kiện 22 đổi theo bảng thật.
- Webhook không ghi thành tin: mỗi sự kiện là một dòng `canh` nguồn su_kien và một lời gọi đọc qua Cổng (web_doc).
"""

import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

from loi.hop_dong.chung import PHUT, Ai  # noqa: E402
from loi.hop_dong.gia.the_gioi import LUC_DAU, tao_the_gioi  # noqa: E402

BANG = Path(__file__).with_name("ngay-mau.jsonl")
GIO_DAU = 6 * 60  # băng bắt đầu lúc 06:00


def doc_bang(duong) -> list[dict]:
    return [json.loads(d) for d in Path(duong).read_text(encoding="utf-8").splitlines() if d.strip()]


def luc_cua(gio: str) -> int:
    h, m = gio.split(":")
    return LUC_DAU + (int(h) * 60 + int(m) - GIO_DAU) * PHUT


def gio_cua(luc: int) -> str:
    phut = (luc - LUC_DAU) // PHUT + GIO_DAU
    return f"{phut // 60:02d}:{phut % 60:02d}"


def _tin(nguoi, hoi_thoai):
    def xu_ly(tg, sk, _):
        return tg.chay_luot(getattr(tg, nguoi), getattr(tg, hoi_thoai), "tra_loi_khach" if nguoi == "khach" else "chat",
                            sk["kich_ban"], tin=sk["noi_dung"], kieu=sk.get("kieu", "thuong"),
                            y_dinh="tu_nghi" if nguoi == "khach" else "lenh_ro")
    return xu_ly


def _lich(tg, sk, _):
    return tg.chay_luot(tg.anh_nen, tg.hoi_thoai, "viec_nen", sk["kich_ban"], muc_tieu=sk["viec"], y_dinh="khuon",
                        khuon_du=sk["du"])


def _webhook(tg, sk, _):
    return tg.chay_luot(tg.anh_nen, tg.hoi_thoai, "viec_nen", sk["kich_ban"], chu_la=sk["noi_dung"],
                        muc_tieu="Xử lý webhook", kieu=sk.get("kieu", "thuong"))


def _the(tg, sk, _):
    luc = tg.dong_ho.luc_nay()
    the = tg.the_hoi.doc_the(tg.anh_nen, tg.the_thu[sk["the_thu"] - 1])  # lõi đọc thẻ bằng ngữ cảnh của hệ thống
    nguoi = getattr(tg, sk["ai"])
    ma_go = tg.ma_go if sk.get("ma_go") == "dung" else sk.get("ma_go")
    kq = tg.the_hoi.bam(the.ma, nguoi, the.van_tay, sk.get("dong_y", True), luc, ma_go=ma_go)
    tg.so_vet.ghi(tg.dong_vet("the", the.viec, nguoi=Ai(loai="nguoi", ma=nguoi.nguoi), cua=nguoi.cua, the=the.ma,
                              noi_dung_da_che=f"Bấm thẻ: {kq.ket_qua}"), luc)
    chay = tg.cong.chay_sau_the(the.ma, luc) if kq.ket_qua == "da_bam" and the.lan_goi is not None else None
    if chay is not None and chay.trang_thai == "bi_chan":  # câu 230: đã duyệt mà không làm thì báo người đã bấm
        tg.so_vet.bao("hong", nguoi.nguoi, f"Thẻ {the.lam_gi} đã duyệt nhưng chưa làm: {chay.ly_do}", luc)
    return {"bam": kq.ket_qua, "lan_goi": chay.trang_thai if chay is not None else None}


def _tat_may(tg, sk, _):
    tg.so_vet.ghi(tg.dong_vet("may_tat", noi_dung_da_che=f"Máy tắt {sk['phut']} phút"), tg.dong_ho.luc_nay())
    luc = tg.dong_ho.tien(sk["phut"] * PHUT)
    het = tg.the_hoi.quet_han(luc)
    for the in het:  # thẻ hết hạn khi máy tắt: nói rõ là chưa làm
        nhan = tg.quan_ly.nguoi if the.hoi_thoai else tg.anh.nguoi
        tg.so_vet.bao("hong", nhan, f"Thẻ {the.lam_gi} đã hết hạn khi máy tắt, chưa làm", luc)
    return {"bat_lai": gio_cua(luc), "the_het_han": [tg.the_thu.index(t.ma) + 1 for t in het]}


def _mat_mang(tg, sk, trang):
    tg.ung_dung.mat_mang = True
    trang["co_mang_lai"] = tg.dong_ho.luc_nay() + sk["phut"] * PHUT
    return {"co_mang_lai": gio_cua(trang["co_mang_lai"])}


XU_LY = {"tin_anh": _tin("anh", "hoi_thoai"), "tin_quan_ly": _tin("quan_ly", "hoi_thoai_ql"),
         "tin_khach": _tin("khach", "hoi_thoai_khach"), "lich": _lich, "webhook": _webhook, "the": _the,
         "tat_may": _tat_may, "mat_mang": _mat_mang}


def phat_lai(duong=BANG, tao=tao_the_gioi) -> dict:
    """Phát cả băng trên một thế giới mới. Trả kết quả từng sự kiện, vân tay sổ, và mọi lần gọi đã tới ứng dụng."""
    tg, trang, ket_qua = tao(), {"co_mang_lai": None}, []
    for sk in doc_bang(duong):
        luc = tg.dong_ho.dat(luc_cua(sk["gio"]))  # băng lùi giờ là băng sai: đồng hồ giả từ chối
        if trang["co_mang_lai"] is not None and luc >= trang["co_mang_lai"]:
            tg.ung_dung.mat_mang, trang["co_mang_lai"] = False, None
        ket_qua.append(XU_LY[sk["loai"]](tg, sk, trang))
    return {"ket_qua": ket_qua, "van_tay_so": tg.van_tay_so(), "chuoi_vet_lanh": tg.so_vet.kiem_chuoi() is None,
            "da_gui": [list(x) for x in tg.ung_dung.da_goi]}


def so_sanh(duong=BANG, tao=tao_the_gioi) -> list[str]:
    """Chỗ lệch giữa kết quả phát lại và `mong_doi` của từng sự kiện. Rỗng là khớp."""
    ra = phat_lai(duong, tao)
    lech = [f"sự kiện {sk['so']} ({sk['gio']} {sk['loai']}): mong {sk.get('mong_doi')}, ra {kq}"
            for sk, kq in zip(doc_bang(duong), ra["ket_qua"]) if sk.get("mong_doi") != kq]
    if not ra["chuoi_vet_lanh"]:
        lech.append("chuỗi vết gãy sau khi phát băng")
    if phat_lai(duong, tao) != ra:
        lech.append("phát hai lần ra hai kết quả khác nhau")
    return lech


if __name__ == "__main__":
    duong_bang = sys.argv[1] if len(sys.argv) > 1 else BANG
    cho_lech = so_sanh(duong_bang)
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(cho_lech) if cho_lech else f"Băng {Path(duong_bang).name}: {len(doc_bang(duong_bang))} sự kiện, "
          f"khớp mong đợi, phát hai lần ra cùng một sổ.")
    sys.exit(1 if cho_lech else 0)
