"""Các bản của một câu dưới tay hai người bấm một lúc, mất nối giữa chừng, thử lại câu cũ, lùi về bản Zero đời trước: không tin nào mất, không hai bản nào trộn, không việc nào chạy hai lần."""
import asyncio
import copy
import json
import random
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Barrier

import pytest
from playwright.sync_api import expect
from test_cac_ban import bo, chu, hoi, lat, sua, tin, xong  # noqa: F401
from test_cong_su import lan, nao  # noqa: F401
from test_mat_noi import t  # noqa: F401
from test_telegram import _may, may, tg  # noqa: F401
from test_trang import p, trinh_duyet  # noqa: F401

from zero import hoi_thoai, kho, luot, nguoi, quyen
from zero.loi import Loi
from zero.mang import bo_nao, chu_dong, tri_nho, tro_chuyen


@pytest.fixture
def toi(tam) -> dict:
    return nguoi.theo_ma(tam.goi("GET", "/api/toi")["nguoi"]["ma"])


# ---------- sổ và mô hình ----------
def so(bo: str, ht: str) -> tuple[list[str], list[list[str]], set[tuple[str, ...]]]:  # noqa: F811
    """(bản đang xem, các bản đã cất, các hàng bản) như sổ đang ghi. Sổ hỏng khoá ngoại hay có bản đã cất lạc chỗ thì kêu ngay."""
    assert kho.doc(bo, "PRAGMA foreign_key_check") == []
    cat = [x["ma"] for x in kho.doc(bo, "SELECT ma FROM ban_cat WHERE cuoc=?", ht)]
    ds = {m: [t["ma"] for t in kho.doc(bo, "SELECT ma FROM tin WHERE hoi_thoai=? ORDER BY so", m)] for m in (ht, *cat)}
    assert all(ds.values()) and {x["ma"] for x in kho.doc(bo, "SELECT ma FROM hoi_thoai WHERE loai='ban'")} == {x["ma"] for x in kho.doc(bo, "SELECT ma FROM ban_cat")}
    moi, hang = {m for d in ds.values() for m in d}, {}
    for x in kho.doc(bo, "SELECT b.nhom, b.tin FROM ban b JOIN tin t ON t.ma=b.tin ORDER BY t.so"):
        if x["tin"] in moi:
            hang.setdefault(x["nhom"], []).append(x["tin"])
    return ds[ht], sorted(ds[m] for m in cat), {tuple(h) for h in hang.values()}


@dataclass
class Nga:
    """Chỗ một câu có nhiều bản. Mỗi bản là một dãy: các tin, rồi có khi một ngã nữa ở cuối."""
    ban: list[list]
    xem: int


def hien(d: list) -> list[str]:
    return [m for x in d for m in (hien(x.ban[x.xem]) if isinstance(x, Nga) else [x])]


def cat(d: list) -> list[list[str]]:
    return [m for x in d if isinstance(x, Nga) for i, b in enumerate(x.ban) for m in ([] if i == x.xem else [hien(b)]) + cat(b)]


def hang(d: list) -> set[tuple[str, ...]]:
    return {t for x in d if isinstance(x, Nga) for t in ({tuple(b[0] for b in x.ban)} | {t for b in x.ban for t in hang(b)})}


def cho(d: list, ma: str, duong: tuple = ()):
    for i, x in enumerate(d):
        if x == ma:
            return d, i, duong
        for j, b in enumerate(x.ban if isinstance(x, Nga) else ()):
            if r := cho(b, ma, (*duong, (x, j))):
                return r


def m_lat(ma: str):
    def lam(d: list) -> None:
        for nga, j in cho(d, ma)[2]:
            nga.xem = j
    return lam


def m_noi(*ma: str):
    def lam(d: list) -> None:
        while isinstance(d[-1], Nga):
            d = d[-1].ban[d[-1].xem]
        d.extend(ma)
    return lam


def m_ban(cu: str, *moi: str):
    def lam(d: list) -> None:
        m_lat(cu)(d)
        s, i, duong = cho(d, cu)
        if i == 0 and duong:
            duong[-1][0].ban.append([*moi])
            duong[-1][0].xem = len(duong[-1][0].ban) - 1
        else:
            s[i:] = [Nga([s[i:], [*moi]], 1)]
    return lam


def m_thay(cu: str, moi: str):
    def lam(d: list) -> None:
        m_lat(cu)(d)
        s, i, _ = cho(d, cu)
        s[i] = moi
    return lam


def nhu(d: list) -> tuple:
    return hien(d), sorted(cat(d)), hang(d)


@pytest.fixture
def may_nhanh(monkeypatch):
    """Thay phần gọi model bằng câu trả lời có ngay, để chạy được hàng trăm lượt thật qua sổ. Câu "hỏng N" thì N lần đầu lỗi, "hỏng N bước" thì lần lỗi có làm một bước."""
    dem = Counter()

    async def bat_dau(l, vao):
        await asyncio.sleep(0)
        dem[l.hoi["ma"]] += 1
        m = re.search(r"hỏng (\d)( bước)?", l.hoi["chu"])
        if m and dem[l.hoi["ma"]] <= int(m[1]):
            buoc = [{"ma": "b", "ten": "Read", "nhan": "Đọc", "tham_so": {}, "ket_qua": "", "trang_thai": "xong"}] if m[2] else []
            kho.sua(l.bo_nao, "tin", l.ma, trang_thai="loi", loi="hỏng", cac_buoc=json.dumps(buoc))
        else:
            kho.sua(l.bo_nao, "tin", l.ma, trang_thai="xong", chu="đáp")
    monkeypatch.setattr(luot, "_bat_dau", bat_dau)


@pytest.fixture
def hai_tay():
    """Chạy hai việc cùng một lúc ở hai luồng thật. Trả về kết quả hay lỗi của từng việc."""
    cong, nhom = Barrier(2, timeout=20), ThreadPoolExecutor(2)

    def mot(viec):
        cong.wait()
        try:
            return viec()
        except Loi as e:
            assert e.ma in (404, 409), e.loi  # nơi kia vừa làm trước một bước
            return e
    yield lambda a, b: [f.result() for f in (nhom.submit(mot, a), nhom.submit(mot, b))]
    nhom.shutdown()


def dung_cuoc(bo: str, toi: dict, *cau: str) -> str:  # noqa: F811
    ht = hoi_thoai.tao(bo, toi["ma"])
    for c in cau:
        asyncio.run(luot.gui(bo, toi, ht, c, []))
    return ht


def sua_thang(bo: str, toi: dict, ma: str, moi: str) -> dict:  # noqa: F811
    return asyncio.run(tro_chuyen.hoi_lai(ma, chu=moi, tra_tep=False, n=toi, b=bo))


# ---------- hai nơi cùng bấm ----------
def test_hai_tab_cung_lat_thi_ban_nao_cung_con_du(bo, toi, may_nhanh, hai_tay):  # noqa: F811
    ht = dung_cuoc(bo, toi, "mở đầu", "bản một", "nói tiếp bản một")
    dau = [so(bo, ht)[0][2]]
    for c in ("bản hai", "bản ba"):
        dau.append(sua_thang(bo, toi, dau[-1], c)["tin_nguoi"]["ma"])
        asyncio.run(luot.gui(bo, toi, ht, f"nói tiếp {c}", []))
    chung, moi_ban = so(bo, ht)[0][:2], {}
    for d in dau:
        hoi_thoai.dua_len(bo, d)
        moi_ban[d] = so(bo, ht)[0][2:]
    assert [len(b) for b in moi_ban.values()] == [4, 4, 4]
    r = random.Random(1)
    for i in range(400):
        a = r.choice(dau)
        b = a if i % 2 else r.choice(dau)
        kq = hai_tay(lambda a=a: hoi_thoai.dua_len(bo, a), lambda b=b: hoi_thoai.dua_len(bo, b))
        xem, da_cat, _ = so(bo, ht)
        assert kq == [None, None] and xem[:2] == chung and xem[2] in (a, b) and sorted([xem[2:], *da_cat]) == sorted(moi_ban.values()), i


def test_lat_dung_luc_dang_gui_thi_cau_hoi_va_cau_tra_loi_o_cung_mot_ban(bo, toi, may_nhanh, hai_tay):  # noqa: F811
    ht = dung_cuoc(bo, toi, "bản một")
    dau = [so(bo, ht)[0][0]]
    dau.append(sua_thang(bo, toi, dau[0], "bản hai")["tin_nguoi"]["ma"])
    ban = {d: 2 for d in dau}

    def lat_lien_tay() -> None:  # tay kia lật qua lật lại suốt lúc câu đang vào sổ
        for d in dau * 4:
            try:
                hoi_thoai.dua_len(bo, d)
            except Loi:
                time.sleep(0.001)
    for i in range(320):
        gui, _ = hai_tay(lambda i=i: asyncio.run(luot.gui(bo, toi, ht, f"câu {i}", [])), lat_lien_tay)
        xem, da_cat, _ = so(bo, ht)
        moi = [gui["tin_nguoi"]["ma"], gui["tin_zero"]["ma"]]
        co, = [b for b in (xem, *da_cat) if set(b) & set(moi)]
        ban[co[0]] += 2
        assert co[-2:] == moi and {b[0]: len(b) for b in (xem, *da_cat)} == ban, i


def test_bam_dup_qua_trang_thi_khong_loi_nao(tam, bo, toi, may_nhanh, vao, hai_tay):  # noqa: F811
    ht = dung_cuoc(bo, toi, "một", "một tiếp")
    dau = [tin(tam, ht)[0]["ma"]]
    dau.append(sua_thang(bo, toi, dau[0], "hai")["tin_nguoi"]["ma"])
    moi, tab = sorted([so(bo, ht)[0], *so(bo, ht)[1]]), [vao("Tâm"), vao("Tâm")]
    for i in range(120):
        hai_tay(*(lambda k=k: lat(k, dau[i % 2]) for k in tab))
        assert tin(tam, ht)[0]["ma"] == dau[i % 2] and sorted([so(bo, ht)[0], *so(bo, ht)[1]]) == moi


# ---------- kịch bản ngẫu nhiên so với cây trong bộ nhớ ----------
def boc(r: random.Random, bo: str, toi: dict, ht: str, d: list, i: int):  # noqa: F811
    """Chọn một việc: (chạy thật, kết quả → các bước nhỏ của việc đó trên mô hình)."""
    ds = [kho.mot(bo, "SELECT ma, vai, trang_thai, tra_loi_cho, chu, cac_buoc FROM tin WHERE ma=?", m) for m in hien(d)]
    cuoi = {t["tra_loi_cho"]: t["ma"] for t in ds if t["vai"] == "zero"}
    hong = [t for t in ds if t["trang_thai"] == "loi" and cuoi[t["tra_loi_cho"]] == t["ma"]]
    viec = r.choice(["gui", "gui", "sua", "lai", "lat", "lat", "lat", *["thu"] * 3 * bool(hong)])
    moi = f"câu {i}" + r.choice(["", "", " hỏng 1", " hỏng 2", " hỏng 1 bước"])
    if viec == "gui":
        return lambda: asyncio.run(luot.gui(bo, toi, ht, moi, [])), lambda k: [m_noi(k["tin_nguoi"]["ma"], k["tin_zero"]["ma"])]
    if viec == "sua":
        cu = r.choice([t["ma"] for t in ds if t["vai"] == "nguoi"])
        return lambda: sua_thang(bo, toi, cu, moi), lambda k: [m_lat(cu), m_ban(cu, k["tin_nguoi"]["ma"], k["tin_zero"]["ma"])]
    if viec == "lai":
        cu = r.choice([t["ma"] for t in ds if t["vai"] == "zero"])
        return lambda: asyncio.run(tro_chuyen.tra_loi_lai(cu, tra_tep=False, n=toi, b=bo)), lambda k: [m_lat(cu), m_ban(cu, k["tin_zero"]["ma"])]
    if viec == "thu":
        t = r.choice(hong)
        return lambda: asyncio.run(luot.thu_lai(bo, toi, t["ma"])), lambda k: [m_lat(t["ma"]), m_noi(k["tin_zero"]["ma"]) if t["cac_buoc"] != "[]" else m_thay(t["ma"], k["tin_zero"]["ma"])]
    ma = r.choice([m for h in hang(d) for m in h] or hien(d))
    return lambda: hoi_thoai.dua_len(bo, ma), lambda k: [m_lat(ma)]


def cac_kieu(k, buoc) -> list[list]:
    """Việc xong thì mọi bước đã chạy. Bị từ chối vì nơi kia vừa chen vào thì có khi mới đưa được bản lên, hay chưa làm gì."""
    if not isinstance(k, Loi):
        return [buoc(k)]
    gia = buoc({"tin_nguoi": {"ma": ""}, "tin_zero": {"ma": ""}})
    return [gia[:n] for n in range(len(gia))]


def dan_xen(a: list, b: list) -> list[list]:
    return [a + b] if not a or not b else [[a[0], *x] for x in dan_xen(a[1:], b)] + [[b[0], *x] for x in dan_xen(a, b[1:])]


@pytest.mark.parametrize("hat", [11, 12])
def test_kich_ban_ngau_nhien_khop_cay_ban_trong_bo_nho(bo, toi, may_nhanh, hat):  # noqa: F811
    r, ht = random.Random(hat), dung_cuoc(bo, toi, "mở đầu")
    d = so(bo, ht)[0]
    for i in range(150):
        chay, buoc = boc(r, bo, toi, ht, d, i)
        for b in buoc(chay()):
            b(d)
        assert so(bo, ht) == nhu(d), i
    assert len(hang(d)) > 5
    tat = [hien(d), *cat(d)]
    tro_chuyen.xoa_han(bo, ht)
    assert not kho.doc(bo, "SELECT 1 FROM tin WHERE ma IN (SELECT value FROM json_each(?))", json.dumps([m for b in tat for m in b])) and not kho.doc(bo, "SELECT 1 FROM ban_cat WHERE cuoc=?", ht)


def test_kich_ban_ngau_nhien_hai_luong_ra_dung_mot_thu_tu_nao_do(bo, toi, may_nhanh, hai_tay):  # noqa: F811
    r, ht = random.Random(21), dung_cuoc(bo, toi, "mở đầu")
    d, tu_choi = so(bo, ht)[0], 0
    for i in range(150):
        (ca, ba), (cb, bb) = boc(r, bo, toi, ht, d, i), boc(r, bo, toi, ht, d, i + 1000)
        ka, kb = hai_tay(ca, cb)
        tu_choi += isinstance(ka, Loi) + isinstance(kb, Loi)
        nay, dung = so(bo, ht), []
        for a in cac_kieu(ka, ba):
            for b in cac_kieu(kb, bb):
                for thu_tu in dan_xen(a, b):
                    x = copy.deepcopy(d)
                    try:
                        for buoc in thu_tu:
                            buoc(x)
                    except TypeError:  # thứ tự này không xảy ra được: tin đã được thay trước đó
                        continue
                    dung += [x] if nhu(x) == nay else []
        assert dung, i
        d = dung[0]
    assert tu_choi < 100


# ---------- thử lại câu cũ ----------
def test_thu_lai_cau_hong_sau_khi_da_nhan_tiep_thi_cau_tra_loi_ve_dung_cho_va_lat_khong_tron(tam):
    ht, a = tam.gui("noi trước")
    tam.nghe(a)
    sua(tam, tin(tam, ht)[0]["ma"], "hong lan dau")
    hong = tin(tam, ht)[1]
    r = tam.goi("POST", f"/api/tin/{hong['ma']}/tra-loi-lai", tra_tep=False)  # câu trả lời hỏng này đứng đầu một bản
    dau = xong(tam, r)["ma"] if tin(tam, ht)[1]["trang_thai"] == "loi" else r["tin_zero"]["ma"]
    kho.sua(tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"], "tin", dau, trang_thai="loi", chu="", cac_buoc="[]")
    tam.hoi("noi câu tiếp", ht)
    moi = xong(tam, tam.goi("POST", f"/api/tin/{dau}/thu-lai"))
    assert [t["ma"] for t in tin(tam, ht)][1] == moi["ma"] and chu(tam, ht)[2:] == ["noi câu tiếp", "câu tiếp"]  # trả lời hiện ngay dưới câu hỏi của nó
    lat(tam, hong["ma"])
    assert [t["ma"] for t in tin(tam, ht)][1:] == [hong["ma"]]
    lat(tam, moi["ma"])
    assert [t["ma"] for t in tin(tam, ht)][1] == moi["ma"] and chu(tam, ht)[2:] == ["noi câu tiếp", "câu tiếp"]


def test_thu_lai_hai_lan_thi_chi_chay_mot_lan(tam):
    ht, a = tam.gui("lam roi hong")
    tam.nghe(a)
    xong(tam, tam.goi("POST", f"/api/tin/{a}/thu-lai"))
    assert "đã được trả lời lại" in tam.goi("POST", f"/api/tin/{a}/thu-lai", ma=409)["loi"] and len(tin(tam, ht)) == 3


def test_ket_noi_o_tep_rut_ra_thi_khong_de_lai_cau_dang_tra_loi_mai(tam, bo, toi, monkeypatch):  # noqa: F811
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]

    def rut(_):
        raise Loi("Không thấy thư mục", ma=409)
    monkeypatch.setattr(kho, "thu_muc_tep", rut)
    with pytest.raises(Loi):
        asyncio.run(luot.gui(bo, toi, ht, "câu lúc ổ đã rút", []))
    assert tin(tam, ht) == []


# ---------- việc đã làm ----------
@pytest.mark.parametrize("ten, ts, co", [
    *((f"mcp__app__{t}", {"a": 1}, True) for t in "upload_file share_file submit_form place_order confirm_order make_payment checkout trash_message respond_to_event run_workflow execute_sql merge_pull_request start_campaign pause_ad browser_click send_email".split()),
    *((f"mcp__app__{t}", {"a": 1}, False) for t in ("get_order", "list_files", "searchThreads", "read_message", "xem_don")),
    *(("Bash", {"command": c}, True) for c in ('curl --json \'{"a":1}\' https://a.vn', "curl -d@x https://a.vn", "curl -T a.txt https://a.vn", "gh pr create", "gh issue comment 1 -b x", "scp a.txt m:/b", "ssh m ls",
                                                "python -c \"import requests; requests.request('POST', u)\"", "python -c \"urlopen(u, data=b'x')\"", "node -e \"fetch(u, {method: 'POST'})\"", "npm publish", "schtasks /create /tn x", "rm a.txt", "cp a.txt D:/khac/", "mv a.txt ../b.txt", "chay.exe")),
    *(("Bash", {"command": c}, False) for c in ("ls -la", "cat a.txt | head -3", "cd tep && grep x a.txt")),
    ("Bash", {}, False), ("Write", {"file_path": "a.txt"}, True), ("Write", {}, False), ("Read", {"file_path": "a.txt"}, False), ("WebSearch", {"query": "x"}, False), ("ket_noi", {}, False),
    ("mcp__zero__dat_viec", {"ten": "x"}, True), ("mcp__zero__tim_hoi_thoai_cu", {"tu_khoa": "x"}, False)])
def test_chi_thu_chac_la_de_xem_moi_coi_la_khong_co_hau_qua(bo, ten, ts, co):  # noqa: F811
    assert quyen.co_hau_qua(bo, {"ten": ten, "tham_so": ts}) is co


def dat_buoc(bo: str, ma: str, **trang_thai: str) -> None:  # noqa: F811
    """Ghi các bước vào một câu trả lời đã có, mỗi bước là một lần gọi ứng dụng ở trạng thái đó."""
    kho.sua(bo, "tin", ma, cac_buoc=json.dumps([{"ma": k, "ten": f"mcp__hop_thu__{k}", "nhan": f"Hộp thư: {k}", "tham_so": {"den": "lan"}, "ket_qua": "", "trang_thai": v} for k, v in trang_thai.items()], ensure_ascii=False))


def test_buoc_bi_dung_ngang_thi_noi_co_the_da_chay_va_zero_duoc_dan_xem_lai(tam, bo):  # noqa: F811
    ht, a = tam.gui("gửi thư cho Lan")
    tam.nghe(a)
    dat_buoc(bo, a, send_email="loi", upload_file="xong", get_mail="loi", share_file="tu_choi", place_order="loi")
    kho.them(bo, "the", ma="the-chua-bam", tin=a, hoi_thoai=ht, nhan="x", cong_cu="x", tham_so="{}", trang_thai="het_han", luc=kho.bay_gio(), buoc="place_order")  # thẻ chưa bấm thì chắc chắn chưa chạy
    da = ["Hộp thư: send_email (có thể đã chạy)", "Hộp thư: upload_file"]
    assert tam.goi("GET", f"/api/tin/{a}/tra-loi-lai")["da_lam"] == da
    assert tam.goi("GET", f"/api/tin/{tin(tam, ht)[0]['ma']}/tua-lai")["da_lam"] == da
    sua(tam, tin(tam, ht)[0]["ma"], "gửi thư cho Hoa")
    vao = (kho.goc / "phien-gia" / kho.mot(bo, "SELECT phien FROM hoi_thoai WHERE ma=?", ht)["phien"]).read_text("utf-8")
    assert "send_email (có thể đã chạy)" in vao and "đừng làm lại ngay" in vao
    lat(tam, a)
    xong(tam, tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False))
    vao = (kho.goc / "phien-gia" / kho.mot(bo, "SELECT phien FROM hoi_thoai WHERE ma=?", ht)["phien"]).read_text("utf-8")
    assert "không làm lại việc nào" in vao and "send_email (có thể đã chạy)" in vao and "đừng làm lại ngay" in vao


# ---------- gửi lại ----------
def test_lat_ve_ban_cu_thi_zero_van_biet_viec_minh_lam_o_ban_kia(bo, toi, may_nhanh):  # noqa: F811
    ht = dung_cuoc(bo, toi, "xem tệp giá", "xong chưa")
    ma = [x["ma"] for x in kho.doc(bo, "SELECT ma FROM tin WHERE hoi_thoai=? AND vai='nguoi' ORDER BY so", ht)]

    class L:
        bo_nao, hoi_thoai, nguoi = bo, ht, toi
    assert tro_chuyen._lam_o_ban_khac(L) == ""
    sua_thang(bo, toi, ma[0], "sửa tệp giá")
    cat_ = kho.mot(bo, "SELECT ma FROM ban_cat WHERE cuoc=?", ht)["ma"]
    zero_ = kho.mot(bo, "SELECT ma FROM tin WHERE hoi_thoai=? AND vai='zero' ORDER BY so LIMIT 1", cat_)["ma"]
    kho.sua(bo, "tin", zero_, cac_buoc=json.dumps([{"ma": "b", "ten": "Write", "nhan": "Ghi bảng giá.md", "tham_so": {"file_path": "bảng giá.md"}, "ket_qua": "", "trang_thai": "xong"}, {"ma": "c", "ten": "Read", "nhan": "Đọc lương.md", "tham_so": {}, "ket_qua": "", "trang_thai": "xong"}]))
    nhac = tro_chuyen._lam_o_ban_khac(L)
    assert "Ghi bảng giá.md" in nhac and "Đọc lương" not in nhac and "bản khác của cuộc này" in nhac


def test_gui_lai_dung_ma_cu_thi_nhan_lai_tin_da_co_khong_chay_lan_hai(tam, nhi):
    ht = tam.goi("POST", "/api/hoi-thoai")["ma"]
    gui = lambda k=tam, ma=200, tin="a1b2c3d4e5f6": k.goi("POST", f"/api/hoi-thoai/{ht}/tin", ma=ma, chu="noi một lần", trang={"ma_tin": tin})  # noqa: E731
    r = gui()
    assert r["tin_nguoi"]["ma"] == "a1b2c3d4e5f6" and "da_nhan" not in r
    xong(tam, r)
    lai = gui()
    assert lai["da_nhan"] and lai["tin_zero"]["ma"] == r["tin_zero"]["ma"] and lai["tin_zero"]["chu"] == "một lần" and len(tin(tam, ht)) == 2
    gui(tin="không phải mã", ma=400)
    gui(nhi, ma=404)
    cau, dap = (t["ma"] for t in tin(tam, ht))
    for duong, than in ((f"/api/tin/{dap}/tra-loi-lai", {}), (f"/api/tin/{cau}/hoi-lai", {"chu": "noi đã sửa"})):
        ma = "%012x" % random.getrandbits(48)
        xong(tam, tam.goi("POST", duong, tra_tep=False, ma_tin=ma, **than))
        co = tin(tam, ht)
        assert tam.goi("POST", duong, tra_tep=False, ma_tin=ma, **than)["da_nhan"] and tin(tam, ht) == co


@pytest.mark.parametrize("bam", [True, False])
def test_loi_dap_bi_roi_giua_duong_thi_cau_chi_vao_mot_lan(t, tam, bam):  # noqa: F811
    hoi(t, "noi mở đầu")
    ht, o, roi = t.url.rsplit("/", 1)[1], t.locator(".soan textarea"), []

    def rot(r):  # Zero nhận trọn câu đầu tiên, chỉ lời đáp không về tới trang
        if roi:
            return r.continue_()
        roi.append(r.fetch().status)
        r.abort()
    t.route("**/tin", rot)
    if bam:
        t.route("**/api/ban", lambda r: r.abort())  # chưa kịp nối lại thì người dùng đã bấm Gửi lần nữa
    o.fill("noi chỉ một lần")
    o.press("Enter")
    if bam:
        expect(t.locator(".bao.loi")).to_be_visible()
        expect(o).to_have_value("noi chỉ một lần")
        o.press("Enter")
    else:
        expect(t.locator(".bao-noi", has_text="đã tới Zero")).to_be_visible()
        expect(t.locator(".bao-noi", has_text="chưa gửi")).to_have_count(0)
    expect(t.locator(".zero .van-ban")).to_have_text(["mở đầu", "chỉ một lần"])
    expect(o).to_have_value("")
    assert roi == [200] and chu(tam, ht) == ["noi mở đầu", "mở đầu", "noi chỉ một lần", "chỉ một lần"]


# ---------- trên trang ----------
def test_bam_dup_mui_ten_thi_chi_lat_mot_lan_va_nut_khoa_trong_luc_doi(p):  # noqa: F811
    hoi(p, "noi một")
    p.locator(".tin.nguoi").hover()
    p.get_by_role("button", name="Sửa và hỏi lại").click()
    p.get_by_role("textbox", name="Sửa câu này").fill("noi hai")
    p.keyboard.press("Enter")
    expect(p.locator(".tin-ban")).to_have_text("2/2")
    expect(p.locator(".zero .tin-nut")).to_have_count(1)
    goi = []

    def cham(r):
        goi.append(r.request.url)
        p.wait_for_timeout(300)
        r.continue_()
    p.route("**/xem-ban", cham)
    p.evaluate("() => { const b = document.querySelector('.tin-ban [data-sang=\"-1\"]'); b.click(); b.click(); window.khoa = b.disabled; }")
    assert p.evaluate("window.khoa")
    p.locator(".soan textarea").fill("noi gửi lúc đang lật")
    p.locator(".soan textarea").press("Enter")
    expect(p.locator(".tin-ban")).to_have_text("1/2")
    expect(p.locator(".zero .van-ban")).to_have_text(["một", "gửi lúc đang lật"])  # câu gửi giữa lúc lật vào đúng bản vừa lật tới, không hiện hai lần
    expect(p.locator(".tin.nguoi")).to_have_count(2)
    assert len(goi) == 1
    expect(p.get_by_role("button", name="Bản sau")).to_be_enabled()


def test_cau_moi_sau_khi_zero_da_gui_di_thi_trang_hoi_truoc(p, bo):  # noqa: F811
    hoi(p, "noi đã gửi thư")
    dat_buoc(bo, p.locator(".tin.zero").get_attribute("data-ma"), send_email="loi")
    p.locator(".tin.nguoi").hover()
    p.get_by_role("button", name="Sửa và hỏi lại").click()
    p.get_by_role("textbox", name="Sửa câu này").fill("noi gửi lại")
    p.keyboard.press("Enter")
    d = p.get_by_role("dialog", name="Zero đã làm việc thật sau câu này")
    expect(d).to_contain_text("có thể đã chạy")
    d.get_by_role("button", name="Gửi câu mới").click()
    expect(p.locator(".tin-ban")).to_have_text("2/2")


def test_nguoi_khac_trong_du_an_khong_thay_mui_ten(tam, lan, nao, trinh_duyet, dia_chi):  # noqa: F811
    da = tam.goi("POST", "/api/du-an", ten="Quán chung", huong_dan="")["ma"]
    ma_lan = next(n["ma"] for n in tam.goi("GET", "/api/du-an")["nguoi"] if n["ten"] == "Lan")
    tam.goi("PATCH", f"/api/du-an/{da}", nguoi=[ma_lan])
    ht = tam.goi("POST", f"/api/du-an/{da}/cuoc")["ma"]
    tam.hoi("noi một", ht)
    sua(tam, tin(tam, ht)[0]["ma"], "noi hai")
    for ten, so_mui_ten in (("Lan", 0), ("Tâm", 1)):
        x = trinh_duyet.new_context(base_url=dia_chi)
        x.request.post("/api/dang-nhap", data={"ten": ten, "mat_khau": "mat khau"})
        t = x.new_page()
        t.add_init_script(f"localStorage.setItem('zero.bo_nao', '{nao}')")
        t.goto(f"/#/tro-chuyen/{ht}")
        expect(t.locator(".zero .van-ban")).to_have_text("hai")
        expect(t.locator(".tin-ban")).to_have_count(so_mui_ten)
        x.close()


# ---------- nơi khác đọc hay gửi vào bản đã cất ----------
def test_gui_thang_vao_ban_da_cat_thi_tu_choi_ro(tam, bo):  # noqa: F811
    ht, a = tam.gui("noi một")
    tam.nghe(a)
    sua(tam, tin(tam, ht)[0]["ma"], "noi hai")
    an = kho.mot(bo, "SELECT hoi_thoai FROM tin WHERE ma=?", a)["hoi_thoai"]
    for cach, duong, than in (("POST", f"/api/hoi-thoai/{an}/tin", {"chu": "lạc"}), ("POST", f"/api/hoi-thoai/{an}/noi", {"chu": "lạc"}), ("DELETE", f"/api/hoi-thoai/{an}", {}), ("DELETE", f"/api/cuoc/{an}", {})):
        assert "bản đã cất" in tam.goi(cach, duong, ma=409, **than)["loi"]
    lat(tam, a)
    assert chu(tam, ht) == ["noi một", "một"]


def test_bam_nut_chon_o_telegram_cua_cau_thuoc_ban_da_cat_thi_cuoc_ve_ban_do(may, tam):  # noqa: F811
    hoi_ = may.hoi('zero hoi_lai {"cau": "Gửi cho Hùng nào?", "lua_chon": ["Hùng kho", "Hùng xe"]}', "Gửi cho Hùng nào?")
    ht = may.cuoc()
    cau = tin(tam, ht)[0]["ma"]
    sua(tam, cau, "noi câu khác")
    assert "Hùng xe" in may.bam(hoi_, "Hùng xe")["text"] and may.tra("Đã nhận: Hùng xe")
    assert [t["ma"] for t in tin(tam, ht)][0] == cau and chu(tam, ht)[2] == "Hùng xe" and may.cuoc() == ht


def test_dem_lan_lam_theo_cach_lam_thi_khong_tinh_ban_da_cat(tam, bo, toi):  # noqa: F811
    ht, a = tam.gui("noi báo cáo tuần")
    tam.nghe(a)
    for i in range(3):
        kho.sua(bo, "tin", tin(tam, ht)[1]["ma"], cac_buoc=json.dumps([{"ma": "b", "ten": "mcp__zero__mo_cach_lam", "nhan": "x", "tham_so": {"ma": "cach-tuan"}, "ket_qua": "", "trang_thai": "xong"}]))
        if i < 2:
            sua(tam, tin(tam, ht)[0]["ma"], "noi báo cáo tuần")
    assert len(chu_dong._lan_dung(bo, toi["ma"], "cach-tuan")) == 1


# ---------- trí nhớ ----------
@pytest.fixture
def hai_dieu(tam, bo, toi):  # noqa: F811
    """Câu nói 20 gam đã sửa thành 25 gam, mỗi bản để lại một điều nhớ."""
    ht, a = tam.gui("noi hạt pha máy 20 gam")
    tam.nghe(a)
    cu = tin(tam, ht)[0]["ma"]
    moi = sua(tam, cu, "noi hạt pha máy 25 gam")["tin_nguoi"]["ma"]
    ds = [tri_nho.them(bo, toi["ma"], "kinh_doanh", f"Hạt pha máy {g} gam một ly", nguon=n)["ma"] for g, n in ((20, cu), (25, moi))]
    yield ht, cu, moi
    for m in ds:
        kho.ghi(bo, "DELETE FROM dieu WHERE ma=?", m)


def dang_nho(tam) -> list[str]:
    return [re.search(r"\d+ gam", d["chu"])[0] for d in tam.goi("GET", "/api/tri-nho")["dieu"] if "Hạt pha máy" in d["chu"]]


def test_xoa_han_cuoc_da_sua_thi_dieu_cu_khong_song_lai(tam, bo, hai_dieu):  # noqa: F811
    assert dang_nho(tam) == ["25 gam"]
    tro_chuyen.xoa_han(bo, hai_dieu[0])
    assert dang_nho(tam) == ["25 gam"]
    assert any("20 gam" in d["chu"] for d in tam.goi("GET", "/api/tri-nho")["da_xoa"])  # còn trong thùng rác, lấy lại được


def test_hoi_tu_bo_nao_khac_cung_chi_thay_dieu_cua_ban_dang_xem(tam, bo, hai_dieu):  # noqa: F811
    thay = lambda: set(re.findall(r"Trí nhớ của[^\n]*Hạt pha máy (\d+) gam", bo_nao._tim(bo, ["hat", "pha", "may"])))  # noqa: E731
    assert thay() == {"25"}
    lat(tam, hai_dieu[1])
    assert thay() == {"20"}


# ---------- lùi về bản Zero đời trước rồi lên lại ----------
def test_ban_doi_truoc_xoa_han_cuoc_thi_luc_mo_lai_phan_an_cung_duoc_don(tam, bo, hai_dieu):  # noqa: F811
    ht, cu, moi = hai_dieu
    an = kho.mot(bo, "SELECT hoi_thoai FROM tin WHERE ma=?", cu)["hoi_thoai"]
    for lenh in ("DELETE FROM cuoc WHERE ma=?", "DELETE FROM cuoc_cua WHERE cuoc=?", "DELETE FROM tin WHERE hoi_thoai=?", "DELETE FROM hoi_thoai WHERE ma=?"):  # bản đó không biết `ban_cat`
        kho.ghi(bo, lenh, ht)
    luot.don_sau_khi_tat()
    assert not kho.doc(bo, "SELECT 1 FROM tin WHERE hoi_thoai=?", an) and not kho.doc(bo, "SELECT 1 FROM hoi_thoai WHERE ma=?", an) and not kho.doc(bo, "SELECT 1 FROM ban_cat WHERE cuoc=?", ht)
    assert dang_nho(tam) == ["25 gam"]


def doi_truoc_sua(bo: str, toi: dict, ht: str, tu: str) -> str:  # noqa: F811
    """Đúng những gì `/hoi-lai` của bản 454a141 làm với sổ: câu đó và mọi tin sau nó sang một cuộc riêng trong Đã cất."""
    moi, so_ = hoi_thoai.tao(bo, toi["ma"], ten="cuộc, bản trước"), kho.mot(bo, "SELECT so FROM tin WHERE ma=?", tu)["so"]
    kho.ghi(bo, "UPDATE tin SET hoi_thoai=? WHERE hoi_thoai=? AND so>=?", moi, ht, so_)
    tro_chuyen.dat_cua(bo, toi["ma"], moi, cat_luc=kho.bay_gio())
    return moi


def test_ban_doi_truoc_sua_dung_cau_co_nhieu_ban_thi_ban_nao_cung_con_loi_toi(tam, bo, toi):  # noqa: F811
    ht, a = tam.gui("noi chung")
    tam.nghe(a)
    tam.hoi("noi một", ht)
    mot = tin(tam, ht)[2]["ma"]
    hai = sua(tam, mot, "noi hai")["tin_nguoi"]["ma"]
    rieng = doi_truoc_sua(bo, toi, ht, hai)
    tam.hoi("noi ba", ht)
    luot.don_sau_khi_tat()
    assert chu(tam, ht) == ["noi chung", "chung", "noi ba", "ba"] and tin(tam, rieng)[0]["ban"] == [mot, hai]
    lat(tam, mot)
    assert chu(tam, rieng) == ["noi một", "một"]
    lat(tam, hai)
    assert chu(tam, rieng) == ["noi hai", "hai"] and chu(tam, ht)[2:] == ["noi ba", "ba"]


def test_ban_doi_truoc_thu_lai_hay_xoa_mat_ban_cung_cau_thi_khong_tin_nao_mat_loi_toi(tam, bo, toi):  # noqa: F811
    ht, a = tam.gui("noi hỏi")
    tam.nghe(a)
    b = xong(tam, tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False))["ma"]
    cau = tin(tam, ht)[0]["ma"]
    kho.ghi(bo, "DELETE FROM tin WHERE ma=?", b)  # lượt hỏng bị bỏ, câu trả lời thay nó không vào hàng bản
    c = hoi_thoai.them_tin(bo, ht, "zero", tra_loi_cho=cau)["ma"]
    kho.sua(bo, "tin", c, trang_thai="xong", chu="thay")
    luot.don_sau_khi_tat()
    assert tin(tam, ht)[1]["ban"] == [a, c]
    lat(tam, a)
    lat(tam, c)
    assert chu(tam, ht) == ["noi hỏi", "thay"]
    sua(tam, cau, "noi hai")
    kho.ghi(bo, "DELETE FROM tin WHERE hoi_thoai=?", doi_truoc_sua(bo, toi, ht, tin(tam, ht)[0]["ma"]))  # sửa rồi xoá hẳn cuộc riêng đó
    tam.hoi("noi ba", ht)
    luot.don_sau_khi_tat()
    rieng = kho.mot(bo, "SELECT hoi_thoai FROM tin WHERE ma=?", cau)["hoi_thoai"]
    assert rieng in [h["ma"] for h in tam.http.get("/api/hoi-thoai", params={"kho": "cat"}).json()] and chu(tam, rieng) == ["noi hỏi", "thay"]
    lat(tam, a)
    assert [t["ma"] for t in tin(tam, rieng)] == [cau, a] and chu(tam, ht) == ["noi ba", "ba"]


def test_lat_ban_luc_dang_nen_thi_ban_nen_khong_ghi_vao_ban_khac(tam, bo, monkeypatch):  # noqa: F811
    from zero import dong_co
    from zero.mang import lenh
    ht, a = tam.gui("câu một")
    tam.nghe(a)
    for c in ("câu hai", "câu ba", "câu bốn"):
        tam.hoi(c, ht)
    dau = tam.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][0]["ma"]
    sua(tam, dau, "câu một sửa")
    for c in ("câu hai sửa", "câu ba sửa", "câu bốn sửa"):
        tam.hoi(c, ht)

    async def nen_ma_bi_lat(*_, **__):
        await asyncio.to_thread(lat, tam, dau)
        return {"muc_tieu": "bản sửa", **{k: [] for k in lenh._TEN_MUC}}
    monkeypatch.setattr(dong_co, "hoi_json", nen_ma_bi_lat)
    assert "lật sang bản khác" in tam.goi("POST", f"/api/hoi-thoai/{ht}/gon", ma=409)["loi"]
    assert not kho.doc(bo, "SELECT 1 FROM cuoc WHERE gon<>''")


@pytest.mark.parametrize("lenh, co", [("git status", False), ("git log --oneline -3 | head -2", False), ("find . -name '*.csv'", False), ("jq .gia bang.json", False), ("sed -n 1,5p a.txt", False),
                                      ("Get-Content so.txt", False), ('python -c "print(17*3)"', False), ("find . -name '*.tmp' -delete", True), ("git push", True), ("sed -i s/a/b/ a.txt", True),
                                      ("sort -o a.txt a.txt", True), ("uniq a.txt b.txt", True), ('python -c "import os; os.remove(1)"', True), ("git status > a.txt", True)])
def test_lenh_may_chac_la_de_xem_thi_khong_hoi_thua(bo, lenh, co):  # noqa: F811
    assert quyen.co_hau_qua(bo, {"ten": "Bash", "tham_so": {"command": lenh}}) is co


@pytest.mark.parametrize("ten, co", [("notion-search", False), ("GMAIL_FETCH_EMAILS", False), ("slack_read_channel", False), ("pos_get_orders", False), ("get_or_create_customer", True), ("search_and_replace", True),
                                     ("find_and_update", True), ("fetch_and_post", True), ("read_and_archive", True), ("query", True), ("execute_sql", True), ("browser_click", True)])
def test_cong_cu_ung_dung_doc_co_ten_hang_dung_truoc_thi_khong_hoi_thua(bo, ten, co):  # noqa: F811
    assert quyen.co_hau_qua(bo, {"ten": "mcp__hang__" + ten, "tham_so": {"x": 1}}) is co


def test_so_la_tu_ban_zero_cu_thi_van_mo_len_duoc_khong_quay_mai(tam, bo):  # noqa: F811
    """Tin đầu của bản đã cất không còn trong hàng bản nào: trước đây vòng nối lại thêm 0 dòng mà vẫn tưởng có đổi, nên quay mãi lúc mở Zero."""
    ht, a = tam.gui("câu")
    tam.nghe(a)
    moi = xong(tam, tam.goi("POST", f"/api/tin/{a}/tra-loi-lai", tra_tep=False))["ma"]
    kho.ghi(bo, "DELETE FROM ban")
    with ThreadPoolExecutor(1) as ex:
        ex.submit(tro_chuyen.noi_lai_ban, bo).result(timeout=10)
    assert kho.doc(bo, "SELECT * FROM ban_cat") == [] and {t["ma"] for t in kho.doc(bo, "SELECT ma FROM tin WHERE ma IN (?, ?)", a, moi)} == {a, moi}


def test_cau_vao_so_ma_luot_khong_chay_thi_bam_dung_la_mo_khoa_cuoc(tam, bo):  # noqa: F811
    ht, a = tam.gui("câu")
    tam.nghe(a)
    kho.ghi(bo, "UPDATE tin SET trang_thai='dang' WHERE ma=?", a)
    tam.goi("POST", f"/api/tin/{a}/dung")
    assert kho.mot(bo, "SELECT trang_thai FROM tin WHERE ma=?", a)["trang_thai"] == "loi"
    assert tam.hoi("câu sau", ht)["trang_thai"] == "xong"
