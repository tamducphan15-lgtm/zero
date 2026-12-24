"""Team: phòng chung. Gọi @tên thì người đó trả lời, việc chia phần có người kiểm riêng, làm lại tối đa hai lần, tắt máy thì làm tiếp, và chỉ người được mời mới thấy."""
import asyncio
import json
import time

import pytest

from test_cong_su import lan, nao  # noqa: F401
from test_giao import nho
from zero import kho, luot
from zero.mang import cong_su, team

D = "/api/team"


@pytest.fixture
def so(dia_chi):
    return kho.goc / "phien-gia"


@pytest.fixture
def cg(nao):  # noqa: F811
    kho.ghi(nao, "DELETE FROM chuyen_gia")
    return cong_su.them(nao, "Kế toán", "Xem sổ.", "Ghi rõ kỳ tính."), cong_su.them(nao, "Viết bài", "Viết bài bán hàng.", "Câu ngắn.")


@pytest.fixture
def phong(tam, cg):
    return tam.goi("POST", D, ten="Ra mắt", muc_dich="Lo đợt ra mắt trà mới.", chuyen_gia=list(cg))["ma"]


def hoi(k, phong: str, chu: str, bam=None) -> list[dict]:
    r = k.goi("POST", f"/api/hoi-thoai/{phong}/tin", chu=chu)
    return [k.nghe(t["ma"], bam=bam)[-1]["tin"] for t in (r["tin_zero"], *r["tin_khac"])]


def phan(nguoi: str, lenh: str, *can: int) -> dict:
    return {"nguoi": nguoi, "giao": "Phần của " + nguoi, "tieu_chi": lenh, "can": list(can)}


def giao(k, phong: str, *cac_phan: dict) -> str:
    return k.goi("POST", f"{D}/{phong}/viec", de="Làm bài ra mắt\n" + json.dumps(cac_phan, ensure_ascii=False))["ma"]


def doi(k, phong: str, viec: str, *trang_thai: str) -> dict:
    het = time.time() + 25
    while time.time() < het:
        v = next(v for v in k.goi("GET", f"{D}/{phong}/viec") if v["ma"] == viec)
        if v["trang_thai"] in trang_thai:
            return v
        time.sleep(0.03)
    raise AssertionError(v)


def so_lan_kiem(so) -> int:
    return len((so / "lan-kiem").read_text()) if (so / "lan-kiem").exists() else 0


# ---------- trò chuyện trong phòng ----------
def test_goi_ai_nguoi_do_tra_loi_khong_goi_thi_mot_nguoi_hop_nhat(tam, phong, cg):
    ds = hoi(tam, phong, "@Kế toán và @Viết bài xem giúp\nnoi Của tôi.")
    assert [t["ai"]["ten"] for t in ds] == ["Kế toán", "Viết bài"] and all(t["chu"] == "Của tôi." for t in ds)
    mot, = hoi(tam, phong, "loi dan")
    assert mot["ai"] is None and "## Phòng Ra mắt" in mot["chu"] and "trả lời thay cả phòng" in mot["chu"]
    tam.goi("PATCH", f"{D}/{phong}", truong=cg[0])
    mot, = hoi(tam, phong, "vao")
    assert mot["ai"]["ten"] == "Kế toán" and "Viết bài: Của tôi." in mot["chu"]  # đọc được mọi người vừa nói gì
    ht = tam.goi("GET", f"/api/hoi-thoai/{phong}")
    assert ht["loai"] == "team" and phong not in {h["ma"] for h in tam.goi("GET", "/api/hoi-thoai")}


def test_lan_luot_thi_nguoi_sau_doc_nguoi_truoc(tam, phong):
    tam.http.patch(f"{D}/{phong}", json={"cach": "lan_luot"}).raise_for_status()
    truoc, sau = hoi(tam, phong, "@Kế toán rồi @Viết bài\nvao")
    assert "Kế toán (vừa trả lời chính câu đang hỏi)" in sau["chu"] and "Viết bài (vừa" not in truoc["chu"]


def test_trong_phong_chi_nho_duoc_nguoi_trong_phong(tam, nao, phong):  # noqa: F811
    cong_su.them(nao, "Luật sư", "Xem hợp đồng.", "Dẫn điều luật.")
    assert "Không có chuyên gia Luật sư. Đang có: Kế toán, Viết bài." in hoi(tam, phong, nho(("Luật sư", "x")))[0]["chu"]


def test_chi_nguoi_duoc_moi_moi_thay(tam, lan, phong, nhi):  # noqa: F811
    ma_lan = next(n["ma"] for n in tam.goi("GET", D)["nguoi"] if n["ten"] == "Lan")
    hoi(tam, phong, "noi Giá vốn 42.000.")
    v = doi(tam, phong, giao(tam, phong, phan("Kế toán", "noi Bản đúng")), "nghiem_thu")
    con = v["phan"][0]["hoi_thoai"]
    kin = [("GET", f"{D}/{phong}"), ("GET", f"{D}/{phong}/viec"), ("GET", f"{D}/{phong}/rieng"), ("GET", f"/api/hoi-thoai/{phong}"), ("GET", f"/api/hoi-thoai/{con}"), ("POST", f"{D}/viec/{v['ma']}/nhan")]
    for k in (lan, nhi):
        assert all(k.http.request(c, d, json={}).status_code == 404 for c, d in kin)
        assert phong not in {p["ma"] for p in k.goi("GET", D)["ds"]}
    tam.goi("PATCH", f"{D}/{phong}", nguoi=[ma_lan])
    assert "Giá vốn 42.000." in json.dumps(lan.goi("GET", f"/api/hoi-thoai/{phong}"), ensure_ascii=False) and lan.goi("GET", f"/api/hoi-thoai/{con}")
    assert "Lan đang hỏi" in hoi(lan, phong, "loi dan")[0]["chu"] and "Lan: loi dan" in hoi(tam, phong, "vao")[0]["chu"]
    lan.goi("PATCH", f"{D}/{phong}", 403, ten="Của Lan")
    assert "không tra các cuộc riêng" in hoi(tam, phong, 'zero tim_hoi_thoai_cu {"tu_khoa": "giá"}')[0]["chu"]  # người khác cũng đọc được phòng này
    r = lan.goi("POST", f"/api/hoi-thoai/{phong}/tin", chu='goi mcp__pos__xoa_don {"don": "1"}')["tin_zero"]["ma"]
    the = next(s["the"] for s in _toi_the(lan, r))
    tam.goi("POST", f"/api/the/{the['ma']}", 404, dong_y=True)  # thẻ của câu ai hỏi thì người đó bấm
    lan.goi("POST", f"/api/the/{the['ma']}", dong_y=False)
    tam.goi("PATCH", f"{D}/{phong}", nguoi=[])
    lan.goi("GET", f"/api/hoi-thoai/{phong}", 404)


def _toi_the(k, tin: str):
    with k.http.stream("GET", f"/api/tin/{tin}/dong?tu=1") as r:
        for dong in r.iter_lines():
            if (sk := json.loads(dong))["kieu"] == "the":
                yield sk
                return


def test_dieu_dan_trong_phong_la_cua_phong(tam, phong):
    t, = hoi(tam, phong, "noi Giá 50.000")
    tam.goi("POST", f"/api/tin/{t['ma']}/sua", dung_la="Giá luôn ghi kèm thuế")
    assert [b["dung_la"] for b in tam.goi("GET", f"{D}/{phong}/rieng")["bai_hoc"]] == ["Giá luôn ghi kèm thuế"]
    assert "Giá luôn ghi kèm thuế" in hoi(tam, phong, "@Kế toán\nloi dan")[0]["chu"] and "Giá luôn ghi kèm thuế" not in tam.hoi("loi dan")["chu"]


# ---------- việc của phòng ----------
def test_chia_phan_nguoi_sau_co_ket_qua_nguoi_truoc_roi_nghiem_thu(tam, phong):
    v = doi(tam, phong, giao(tam, phong, phan("ke toan", "noi Lãi 1.200.000"), phan("Viết bài", "vao", 1)), "nghiem_thu", "loi")
    assert [(p["ten"], p["trang_thai"]) for p in v["phan"]] == [("Kế toán", "dat"), ("Viết bài", "dat")]
    bai = tam.goi("GET", f"/api/hoi-thoai/{v['phan'][1]['hoi_thoai']}")["tin"][-1]["chu"]
    assert "Lãi 1.200.000" in bai and "Việc chung của phòng" in bai
    tam.goi("POST", f"{D}/viec/{v['ma']}/nhan")
    ht = tam.goi("GET", f"/api/hoi-thoai/{phong}")["tin"]
    assert ht[-1]["chu"] == v["ket"] and [c["ten"] for c in ht[-1]["mang"]["cong_su"]] == ["Kế toán", "Viết bài"]
    assert doi(tam, phong, v["ma"], "xong") and tam.http.post(f"{D}/viec/{v['ma']}/nhan").status_code == 409


def test_viec_giao_team_hien_o_trang_viec_va_duoc_dem_o_thanh_tren(tam, phong, nhi):
    def bang():
        return tam.goi("GET", "/api/bang-viec")
    dem = tam.goi("GET", "/api/bang-viec/dem")
    ngu = giao(tam, phong, phan("Kế toán", "ngu"))
    v, = [x for x in bang()["team"] if x["ma"] == ngu]
    assert v["ten_team"] == "Ra mắt" and v["phong"] == phong and tam.goi("GET", "/api/bang-viec/dem")["chay"] == dem["chay"] + 1
    assert not nhi.goi("GET", "/api/bang-viec")["team"]
    tam.goi("POST", f"{D}/viec/{ngu}/bo")
    ma = giao(tam, phong, phan("Kế toán", "noi Lãi 5 đồng"))
    doi(tam, phong, ma, "nghiem_thu")
    c, = [x for x in bang()["can"] if x["viec"] == ma]
    assert c["kieu"] == "team" and c["ket"] == "Lãi 5 đồng" and tam.goi("GET", "/api/bang-viec/dem")["can"] >= dem["can"] + 1
    assert next(b for b in tam.goi("GET", "/api/bao")["ds"] if b["viec"] == ma)["tieu_de"].startswith("Team Ra mắt: ")
    tam.goi("POST", f"{D}/viec/{ma}/nhan")
    b = bang()
    assert not [x for x in b["can"] if x["viec"] == ma] and [x["chu"] for x in b["xong"] if x["viec"] == ma] == ["Lãi 5 đồng"]


def test_chua_dat_thi_lam_lai_kem_loi_nguoi_kiem(tam, phong):
    v = doi(tam, phong, giao(tam, phong, phan("Kế toán", "kiem roi moi dung")), "nghiem_thu")
    assert v["phan"][0]["lan"] == 1 and v["ket"] == "Bản đúng"


def test_lam_lai_hai_lan_van_sai_thi_hoi_nguoi(tam, so, phong):
    truoc = so_lan_kiem(so)
    v = doi(tam, phong, giao(tam, phong, phan("Kế toán", "noi Bản SAI"), phan("Viết bài", "noi Bài xong"), phan("Viết bài", "noi Dùng số", 1)), "hoi")
    assert [p["trang_thai"] for p in v["phan"]] == ["chua_dat", "dat", "cho"] and v["phan"][0]["lan"] == 2 and so_lan_kiem(so) - truoc == 4
    assert v["phan"][0]["nhan_xet"] == "Số chưa khớp tệp." and "có phần cần anh chị quyết" in json.dumps(tam.goi("GET", "/api/bao"), ensure_ascii=False)
    khac = giao(tam, phong, phan("Kế toán", "noi Việc sau"))
    assert doi(tam, phong, khac, "nghiem_thu")["ket"] == "Việc sau"  # việc đang đợi người không chặn việc sau
    tam.goi("POST", f"{D}/viec/{v['ma']}/phan/1", nhan=True)
    assert [p["trang_thai"] for p in doi(tam, phong, v["ma"], "nghiem_thu")["phan"]] == ["dat"] * 3


def test_nguoi_nghiem_thu_bao_lam_lai_thi_chi_phan_do_va_phan_dung_no(tam, phong):
    v = doi(tam, phong, giao(tam, phong, phan("Kế toán", "noi Số"), phan("Viết bài", "noi Bài", 1), phan("Kế toán", "noi Riêng")), "nghiem_thu")
    cu = [p["tin"] for p in v["phan"]]
    assert tam.goi("POST", f"{D}/viec/{v['ma']}/lam-lai", loi="Phần 1 sai kỳ")["phan"] == [1, 2]
    moi = doi(tam, phong, v["ma"], "nghiem_thu")
    assert [a == b["tin"] for a, b in zip(cu, moi["phan"])] == [False, False, True]


def test_tat_may_giua_chung_thi_lam_tiep_phan_xong_giu_nguyen(tam, nao, so, phong):  # noqa: F811
    _, ngu = tam.gui("ngu")
    vong = luot.dang_chay[ngu].viec.get_loop()
    ma = giao(tam, phong, phan("Kế toán", "noi Đã xong"), phan("Viết bài", "ngu", 1))
    het = time.time() + 20
    while not (con := [l for l in luot.dang_chay.values() if l.phong == phong and l.chu == "Đang làm dở"]) and time.time() < het:
        time.sleep(0.02)

    async def tat():
        team._dang_tat = True
        con[0].ly_do_dung = ("loi", luot.BI_TAT)
        con[0].viec.cancel()
        await asyncio.wait([team._chay[(nao, phong)]])
        team._dang_tat = False
    asyncio.run_coroutine_threadsafe(tat(), vong).result(20)
    giua = doi(tam, phong, ma, "lam")
    assert [p["trang_thai"] for p in giua["phan"]] == ["dat", "dang"]
    kho.ghi(nao, "UPDATE phong_phan SET tieu_chi='vao' WHERE viec=? AND so=2", ma)
    asyncio.run_coroutine_threadsafe(team.mo_lai(), vong).result(20)
    v = doi(tam, phong, ma, "nghiem_thu")
    assert v["phan"][0]["tin"] == giua["phan"][0]["tin"] and v["phan"][1]["tin"] != giua["phan"][1]["tin"]
    assert "Đang làm dở" in tam.goi("GET", f"/api/hoi-thoai/{v['phan'][1]['hoi_thoai']}")["tin"][-1]["chu"]  # người làm tiếp thấy phần dở
    tam.goi("POST", f"/api/tin/{ngu}/dung")


def test_bo_viec_dang_lam_thi_dung_that(tam, phong):
    ma = giao(tam, phong, phan("Kế toán", "ngu"))
    het = time.time() + 20
    while not (con := [l for l in luot.dang_chay.values() if l.phong == phong and l.chu]) and time.time() < het:
        time.sleep(0.02)
    tam.goi("POST", f"{D}/viec/{ma}/bo")
    assert con[0].ma not in luot.dang_chay and ma not in {v["ma"] for v in tam.goi("GET", f"{D}/{phong}/viec")}


def test_xuat_nhap_mot_phong_khong_kem_chat(tam, phong, nao):  # noqa: F811
    hoi(tam, phong, "noi Bí mật giá vốn")
    tep = tam.goi("GET", f"{D}/{phong}/xuat")
    assert "Bí mật" not in json.dumps(tep, ensure_ascii=False) and [c["ten"] for c in tep["chuyen_gia"]] == ["Kế toán", "Viết bài"]
    moi = tam.goi("POST", f"{D}/nhap", tep=tep)
    assert moi["ma"] != phong and moi["ten"] == "Ra mắt" and len(kho.doc(nao, "SELECT 1 FROM chuyen_gia")) == 2  # chuyên gia y hệt thì dùng lại


# ---------- nhờ vài chuyên gia trong một câu ----------
def test_tu_hai_phieu_thi_co_nguoi_doc_doc_lap(tam, so, cg):
    (so / "vao-soat").unlink(missing_ok=True)
    t = tam.hoi(nho(("Kế toán", "noi Doanh thu 5 đồng"), ("Viết bài", "noi Doanh thu 7 đồng")))
    vao = (so / "vao-soat").read_text("utf-8")
    assert "# Phiếu của từng chuyên gia" in vao and "Doanh thu 5 đồng" in vao and "Doanh thu 7 đồng" in vao and t["kiem"]["ket_qua"] == "dat"
    (so / "vao-soat").unlink()
    tam.hoi(nho(("Kế toán", "noi Doanh thu năm đồng"),))
    assert not (so / "vao-soat").exists()


def test_cong_tac_tat_thi_viec_cua_phong_doi_bat_lai_thi_lam(tam, phong):
    tam.goi("PUT", "/api/bang-viec/che-do", che="tat")
    v = giao(tam, phong, phan("Viết bài", "noi Bài đây"))
    time.sleep(0.4)
    assert doi(tam, phong, v, "cho")["phan"] == [] and tam.goi("GET", f"{D}/{phong}")["tat"]
    tam.goi("PUT", "/api/bang-viec/che-do", che="chay")
    assert "Bài đây" in doi(tam, phong, v, "nghiem_thu")["ket"]


def test_muc_tieu_cua_phong_nhan_goi_y_thi_ca_phong_lam(tam, nao, phong):  # noqa: F811
    from zero.mang import bang_viec
    assert "Đã đặt mục tiêu" in tam.hoi("zero dat_muc_tieu " + json.dumps({"ten": "Để ý đơn", "nguon": "don.csv", "dang_noi": "đơn trễ", "lich": {"kieu": "ngay", "gio": "07:00"}, "phong": phong}))["chu"]
    viec = kho.mot(nao, "SELECT viec FROM muc_tieu WHERE phong=?", phong)["viec"]
    toi = tam.goi("GET", "/api/toi")["nguoi"]["ma"]
    ma = bang_viec.goi_y(nao, toi, "Viết bài xin lỗi", "Làm bài\n" + json.dumps([phan("Viết bài", "noi Xin lỗi chị Lan")], ensure_ascii=False), "Đơn 7 trễ", "don.csv", tu_viec=viec)
    assert tam.goi("POST", f"/api/goi-y/{ma}", nhan=True)["viec"] == ""
    v, = [v for v in tam.goi("GET", f"{D}/{phong}/viec") if "Đơn 7 trễ" in v["de"]]
    assert v["phan"] is not None
    tam.goi("POST", f"{D}/viec/{v['ma']}/bo")
    tam.goi("DELETE", f"/api/viec/{viec}")
    assert "Không có team Vườn" in tam.hoi("zero dat_muc_tieu " + json.dumps({"ten": "x", "nguon": "y", "dang_noi": "z", "lich": {"kieu": "ngay", "gio": "07:00"}, "phong": "Vườn"}))["chu"]
