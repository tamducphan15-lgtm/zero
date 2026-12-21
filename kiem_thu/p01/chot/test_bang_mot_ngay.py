"""Lát 1.15, bài T1.38: băng một ngày mẫu.

Ba phần:
1. Băng `kiem_thu\\bang\\ngay-mau.jsonl` (40 sự kiện, model giả, đồng hồ giả) phát lại ra đúng `mong_doi` của từng sự
   kiện, và kết quả khớp SỔ: chuỗi vết lành, số dòng vết của thẻ và của máy tắt bằng số sự kiện loại đó, mọi lần gửi
   ra ngoài đều có lời gọi `xong` trong kết quả, phát hai lần ra cùng vân tay sổ. Phần nào chưa có bản thật thì chạy
   bằng bản giả của hợp đồng (Cửa quyền, Thẻ hỏi, Sổ việc, Cổng công cụ, model).
2. Băng `bang-phan-1.jsonl` cạnh tệp này: một ngày của các phần Phần 1 nay đã có BẢN THẬT (khung máy chủ hai cổng,
   đăng nhập, Sổ người, trang Người và cấp, trang bài kiểm) phát trên máy chủ thật trong `tmp_path`, không model, không
   mạng. Kết quả từng sự kiện khớp `mong_doi`, rồi khớp sổ: số dòng vết từng loại và trạng thái từng người.
3. Mọi mã tính năng mà bảng phủ giao cho một lát của Phần 1 đã có bài mang nhãn mã đó, hoặc có dòng hoãn có lý do."""

import importlib.util
import json
from collections import Counter
from pathlib import Path

import pytest

from dung import phu
from dung.phu import bai

from .conftest import MK, MK_HAI, TEN_WEB, Khach, co_chu, dat_tep_ket_qua

NHAN = dict(lat="1.15", ma=[], cau=[82, 105], nguyen_ly=["P4"])
KHO = Path(__file__).resolve().parents[3]
BANG = KHO / "kiem_thu" / "bang" / "ngay-mau.jsonl"
BANG_PHAN_1 = Path(__file__).with_name("bang-phan-1.jsonl")


def _phat_lai():
    spec = importlib.util.spec_from_file_location("phat_lai", KHO / "kiem_thu" / "bang" / "phat_lai.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _doc(duong: Path) -> list[dict]:
    return [json.loads(d) for d in duong.read_text(encoding="utf-8").splitlines() if d.strip()]


@bai("T1.38", **NHAN)
def test_bang_ngay_mau_phat_bang_model_gia_khop_mong_doi_va_khop_so():
    pl = _phat_lai()
    assert pl.so_sanh(BANG) == []
    the_gioi = []

    def tao():
        the_gioi.append(pl.tao_the_gioi())
        return the_gioi[-1]

    ra, sk = pl.phat_lai(BANG, tao), _doc(BANG)
    tg = the_gioi[0]
    assert len(ra["ket_qua"]) == len(sk) == 40 and ra["chuoi_vet_lanh"] is True
    # khớp sổ: mỗi lần bấm thẻ và mỗi lần máy tắt là đúng một dòng vết
    dem = Counter(s["loai"] for s in sk)
    vet = Counter(d.loai for d in tg.so_vet.dong)
    assert vet["the"] == dem["the"] and vet["may_tat"] == dem["tat_may"]
    # khớp sổ: lời gọi nào kết quả ghi là xong thì ứng dụng giả đã nhận; công cụ chỉ có lời gọi bị chặn thì không tới nơi
    goi = [g for kq in ra["ket_qua"] for g in kq.get("goi", [])]
    goi_xong = Counter(g[0] for g in goi if g[1] == "xong")
    da_gui = Counter(x[0] for x in ra["da_gui"])
    assert goi_xong and all(da_gui[ten] >= so for ten, so in goi_xong.items()), (da_gui, goi_xong)
    chi_bi_chan = {g[0] for g in goi if g[1] == "bi_chan"} - {g[0] for g in goi if g[1] != "bi_chan"}
    assert "pos_hoan_tien" not in da_gui and not chi_bi_chan & set(da_gui), (chi_bi_chan, da_gui)
    # phát lần hai trên một thế giới mới: cùng kết quả, cùng vân tay sổ
    assert pl.phat_lai(BANG) == ra and len(ra["van_tay_so"]) == 64


# ---------- băng của các phần Phần 1 đã có bản thật ----------

MAT_KHAU = {"chu": MK, "Chị Nhi": MK_HAI}


class _May:
    """Người phát băng: giữ trình duyệt giả của từng người và mã lời mời đang chờ. Mỗi hàm trả kết quả của một sự kiện."""

    def __init__(self, tk):
        self.tk, self.trinh_duyet, self.nguoi, self.loi_moi = tk, {}, {}, {}

    def _td(self, ai) -> Khach:
        return self.trinh_duyet.setdefault(ai, Khach(self.tk))

    def tao_chu(self, sk):
        self.trinh_duyet["chu"] = co_chu(self.tk)  # cổng tại máy, có dấu tại máy
        return {"ma": 200}

    def dang_nhap(self, sk):
        ai = sk["ai"]
        ten = TEN_WEB if ai == "chu" else ai
        mk = MAT_KHAU[ai] if sk["mat_khau"] == "dung" else "mat-khau-sai-do-bang-gai"
        td = self._td(ai) if ai == "chu" else Khach(self.tk)
        tl = td.vao(ten, mk)
        if tl.status_code == 200:
            td.da_thay()
            self.trinh_duyet[ai] = td
            if ai == "chu":
                self.bo_nao = td.goi("GET", "/tai-khoan/toi").json()["bo_nao"]
        return {"ma": tl.status_code}

    def xem(self, sk):
        tl = self._td(sk["ai"]).goi("GET", sk["duong"])
        than = tl.json() if tl.headers.get("content-type", "").startswith("application/json") else {}
        return {"ma": tl.status_code, sk["o"]: than.get(sk["o"]) if tl.status_code == 200 else None}

    def cong_tac(self, sk):
        return {"ma": self._td("chu").goi("POST", "/nguoi/cong-tac", json={"bat": sk["bat"]}).status_code}

    def moi(self, sk):
        tl = self._td("chu").goi("POST", "/nguoi/moi", json={"ten": sk["ten"], "bo_nao": self.bo_nao, "cap": sk["cap"]})
        if tl.status_code != 200:
            return {"ma": tl.status_code, "dau": None}
        dau, _, ma = tl.json()["duong_dan"].partition("#")[2].partition("=")
        self.nguoi[sk["ten"]], self.loi_moi[sk["ten"]] = tl.json()["nguoi"], ma
        return {"ma": 200, "dau": dau}

    def nhan_loi_moi(self, sk):
        than = {"ma": self.loi_moi[sk["ai"]], "mat_khau_moi": MAT_KHAU[sk["ai"]]}
        return {"ma": Khach(self.tk).goi("POST", "/tai-khoan/dat-lai", json=than).status_code}

    def doi_cap(self, sk):
        than = {"nguoi": self.nguoi[sk["ai"]], "bo_nao": self.bo_nao, "cap": sk["cap"]}
        return {"ma": self._td("chu").goi("POST", "/nguoi/cap", json=than).status_code}

    def nghi(self, sk):
        return {"ma": self._td("chu").goi("POST", "/nguoi/nghi", json={"nguoi": self.nguoi[sk["ai"]]}).status_code}

    def mo_lai(self, sk):
        return {"ma": self._td("chu").goi("POST", "/nguoi/mo-lai", json={"nguoi": self.nguoi[sk["ai"]]}).status_code}

    def dang_xuat(self, sk):
        return {"ma": self._td(sk["ai"]).goi("POST", "/tai-khoan/dang-xuat").status_code}

    def so(self, sk):
        """Điều sổ ghi lại sau cả ngày: số dòng vết từng loại, trạng thái từng người, công tắc, chuỗi vết."""
        so = self.tk.loi.so
        nd = so._kho.nd
        return {"vet": dict(nd.execute("SELECT loai, COUNT(*) FROM vet GROUP BY loai ORDER BY loai").fetchall()),
                "nguoi": dict(nd.execute("SELECT trang_thai, COUNT(*) FROM nguoi GROUP BY trang_thai").fetchall()),
                "cong_tac": so.cong_tac_moi_nguoi(), "chuoi_vet_lanh": so._so_vet.kiem_chuoi() is None}


def _phat_phan_1(tk) -> list[dict]:
    may = _May(tk)
    return [getattr(may, sk["loai"])(sk) for sk in _doc(BANG_PHAN_1)]


@pytest.mark.cham  # dựng cả máy chủ có đăng nhập và phát 30 sự kiện: chạy ở tầng lat
@bai("T1.38", **NHAN)
def test_bang_phan_1_phat_tren_may_chu_that_khop_mong_doi_va_khop_so(tk, tmp_path):
    dat_tep_ket_qua(tk, tmp_path / "chua-chay-lan-nao.json")
    sk = _doc(BANG_PHAN_1)
    assert [s["so"] for s in sk] == list(range(1, len(sk) + 1)) and [s["gio"] for s in sk] == sorted(s["gio"] for s in sk)
    assert {s["loai"] for s in sk} == {"tao_chu", "dang_nhap", "xem", "cong_tac", "moi", "nhan_loi_moi", "doi_cap",
                                       "nghi", "mo_lai", "dang_xuat", "so"}
    ra = _phat_phan_1(tk)
    lech = [(s["so"], s["loai"], s["mong_doi"], kq) for s, kq in zip(sk, ra) if s["mong_doi"] != kq]
    assert lech == [], json.dumps(lech, ensure_ascii=False)
    # những điều viết tay phải giữ, không lấy từ lần chạy
    kq = {s["so"]: k for s, k in zip(sk, ra)}.__getitem__
    assert kq(6)["ma"] == 403 and kq(8) == {"ma": 200, "dau": "loi-moi"}  # công tắc tắt thì không mời được ai
    assert kq(9)["ma"] == 401 and kq(11)["ma"] != 200  # chưa nhận lời mời thì chưa vào được; lời mời dùng một lần
    assert kq(15)["ma"] == 403 and kq(16) == {"ma": 200, "co": False}  # trang bài kiểm chỉ Chủ xem
    assert kq(19)["ma"] == 400 and kq(18)["cap"] == "chi_hoi"  # không ai được đặt lên cấp Chủ
    assert kq(21)["ma"] == 403 and kq(22)["ma"] == 401 and kq(24)["ma"] == 200  # nghỉ khoá ngay, mở lại là đủ
    assert kq(27)["ma"] == 403 and kq(29)["ma"] == 403  # tắt công tắc: người đã mời bị chặn ở lần nhận kế tiếp
    so = kq(30)
    assert so["chuoi_vet_lanh"] is True and so["cong_tac"] is False and so["nguoi"] == {"dang_dung": 2}
    assert so["vet"]["doi_quyen"] >= 5  # hai lần công tắc, một lần đổi cấp, nghỉ, mở lại: việc nào cũng có vết
    # sáu lần gõ mật khẩu trong băng (sự kiện 2, 3, 9, 12, 22, 24), lần hỏng cũng có vết
    assert so["vet"]["dang_nhap"] == sum(1 for s in sk if s["loai"] == "dang_nhap") == 6


# ---------- mọi mã tính năng của Phần 1 đã có bài gắn mã ----------


@bai("T1.38", **NHAN)
def test_moi_ma_tinh_nang_cua_phan_1_da_co_bai_gan_ma_hoac_co_dong_hoan_co_ly_do():
    goc = KHO / "goc"
    nhan, loi = phu.doc_nhan(KHO / "kiem_thu")
    assert loi == []
    co_ma = {m for n in nhan for m in n.ma}
    hoan, loi_hoan = phu.doc_hoan(KHO / phu.TEP_HOAN)
    assert loi_hoan == []
    cua_phan_1, thieu, da_hoan = [], [], []
    for d in phu.doc_bang(goc / "phu-tinh-nang.tsv"):
        ma, ds_lat = d["Mã"].strip(), phu.tach(d["Lát việc"])
        phan = next((v or "" for k, v in d.items() if k and k.startswith("Phần")), "").strip()
        if phan == "BỎ" or len(ds_lat) != 1 or not ds_lat[0].startswith("1."):
            continue
        cua_phan_1.append(ma)
        if ma in co_ma:
            continue
        tha = phu.dong_tha(hoan, ("tinh_nang", ma, ds_lat[0]))
        (da_hoan if tha and all(len(h.ly_do) >= 30 and h.cau_cho_phep and h.nang_cap for h in tha) else thieu).append(ma)
    assert cua_phan_1, "bảng phủ phải có mã tính năng giao cho Phần 1"
    assert thieu == [], f"mã của Phần 1 chưa có bài gắn mã, cũng không có dòng hoãn có lý do: {thieu}"
    # bảng phủ của cả lát 1.15 không còn chỗ đỏ nào về mã tính năng hay bài theo mã
    bc = phu.bao_cao(goc, KHO / "kiem_thu", "1.15")
    assert [d for d in bc.do if d.startswith("mã ") or d.startswith("K")] == []
    # bài mang nhãn mã nào thì mã đó phải có thật trong bảng phủ (không gắn mã bịa cho đủ)
    ma_that = {d["Mã"].strip() for tep in ("phu-tinh-nang.tsv", "phu-tinh-nang-nho.tsv") for d in phu.doc_bang(goc / tep)}
    assert {m for n in nhan if n.lat.startswith("1.") for m in n.ma} <= ma_that
