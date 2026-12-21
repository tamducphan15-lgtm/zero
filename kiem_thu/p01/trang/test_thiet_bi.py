"""Lát 1.13: thiết bị đang đăng nhập, cho một thiết bị ra, lịch sử đăng nhập, mạng lần đầu thấy.

- T1.17: cho một thiết bị ra thì yêu cầu kế tiếp của nó bị từ chối, kể cả WebSocket đang mở (bước 2 của phiếu).
- Mỗi người thấy thiết bị và lịch sử của mình; Chủ thấy của mọi người (bước 5).
- Đăng nhập từ một dải mạng lần đầu thấy thì ghi và hiện trong lịch sử của đúng người đó (bước 3, bản gọn)."""

from dung.phu import bai

from .conftest import MK, MK_HAI, TEN_WEB, Khach, KhachTu, co_chu, goi_trong_vong, noi_ws, them_nguoi, vao_da_thay


def _phien(kh) -> list:
    tl = kh.goi("GET", "/tai-khoan/phien")
    assert tl.status_code == 200 and tl.headers["cache-control"] == "no-store", tl.text
    return tl.json()["phien"]


def _lich_su(kh) -> list:
    tl = kh.goi("GET", "/tai-khoan/lich-su")
    assert tl.status_code == 200 and tl.headers["cache-control"] == "no-store", tl.text
    return tl.json()["lich_su"]


def _so_dong_thu_hoi(k) -> int:
    return k.loi.so._kho.nd.execute("SELECT COUNT(*) FROM vet WHERE loai = 'doi_quyen' AND noi_dung_da_che LIKE "
                                    "'Thu hồi%'").fetchone()[0]


@bai("T1.17", lat="1.13", ma=["30.13"], cau=[39], nguyen_ly=["C9.1"])
def test_T1_17_cho_mot_thiet_bi_ra_thi_yeu_cau_ke_tiep_cua_no_bi_tu_choi_ke_ca_websocket_dang_mo(tk):
    co_chu(tk)
    may_ban, dien_thoai = vao_da_thay(tk), vao_da_thay(tk)
    ds = _phien(may_ban)
    assert len(ds) == 2 and [p["phien_nay"] for p in ds].count(True) == 1
    assert all(p["ten"] == TEN_WEB and set(p) >= {"ma", "thiet_bi", "giu", "luc_tao", "luc_cuoi"} for p in ds)
    cua_dien_thoai = next(p["ma"] for p in ds if not p["phien_nay"])
    # mã thiết bị trang nhận được không phải là bánh phiên: cầm nó không đăng nhập được
    assert all(p["ma"] not in dien_thoai.banh.values() and p["ma"] not in may_ban.banh.values() for p in ds)
    assert dien_thoai.goi("GET", "/tai-khoan/toi").status_code == 200
    truoc, tra = _so_dong_thu_hoi(tk), []

    async def cho_ra():
        tra.append(await goi_trong_vong(tk, may_ban.banh, "POST", "/tai-khoan/phien/cho-ra",
                                        json={"ma": cua_dien_thoai}))

    # điện thoại đang mở một kết nối WebSocket: tin đầu qua, máy bàn cho điện thoại ra, tin kế bị từ chối, kết nối đóng
    ra = noi_ws(tk, "/thu/noi", [{"hoi": 1}, cho_ra, {"hoi": 2}], dien_thoai.banh)
    assert tra and tra[0].status_code == 200 and tra[0].json() == {"cho_ra": True}, tra and tra[0].text
    assert len([t for t in ra if t["type"] == "websocket.send"]) == 1, ra
    assert any(t["type"] == "websocket.close" and t.get("code") == 1008 for t in ra), ra
    # yêu cầu HTTP kế tiếp của điện thoại cũng bị từ chối; không mở lại được kết nối; máy bàn vẫn ở lại
    assert dien_thoai.goi("GET", "/tai-khoan/toi").status_code == 403
    assert dien_thoai.goi("GET", "/tai-khoan/phien").status_code == 403
    assert not any(t["type"] == "websocket.accept" for t in noi_ws(tk, "/thu/noi", [{"hoi": 3}], dien_thoai.banh))
    assert may_ban.goi("GET", "/tai-khoan/toi").status_code == 200
    assert [p["phien_nay"] for p in _phien(may_ban)] == [True]
    # việc cho ra có dòng vết (C9.1: tự làm được vì đảo lại dễ, nhưng có ghi vết)
    assert _so_dong_thu_hoi(tk) == truoc + 1
    # cho ra lần hai, mã lạ, thân hỏng, chính thiết bị đang dùng: nói rõ, không đổi gì
    for than in ({"ma": cua_dien_thoai}, {"ma": "phien_khong_co"}, {"ma": 7}, {},
                 {"ma": _phien(may_ban)[0]["ma"]}):
        tl = may_ban.goi("POST", "/tai-khoan/phien/cho-ra", json=than)
        assert tl.status_code == 400 and tl.json()["detail"], tl.text
    assert may_ban.goi("GET", "/tai-khoan/toi").status_code == 200 and _so_dong_thu_hoi(tk) == truoc + 1
    # chưa đăng nhập thì không cho ai ra được
    assert Khach(tk).goi("POST", "/tai-khoan/phien/cho-ra", json={"ma": _phien(may_ban)[0]["ma"]}).status_code == 403


@bai("T1.17", lat="1.13", ma=["30.13", "30.12"], cau=[39], nguyen_ly=["P6"])
def test_T1_17_moi_nguoi_thay_va_cho_ra_thiet_bi_cua_minh_con_chu_thay_cua_moi_nguoi(tk):
    chu_nha = co_chu(tk)
    chu = vao_da_thay(tk)
    lan = them_nguoi(tk, chu, "Lan", "thanh_vien", MK_HAI)
    may_lan, may_lan_hai = vao_da_thay(tk, "Người thử Lan", MK_HAI), vao_da_thay(tk, "người thử lan", MK_HAI)
    # tôi là ai trả cả tên thật theo sổ, không theo chữ người gõ lúc đăng nhập
    assert may_lan_hai.goi("GET", "/tai-khoan/toi").json()["ten"] == "Người thử Lan"
    assert chu.goi("GET", "/tai-khoan/toi").json()["ten"] == TEN_WEB
    # Lan chỉ thấy hai thiết bị của Lan; Chủ thấy của cả hai người, kèm tên
    cua_lan = _phien(may_lan)
    assert len(cua_lan) == 2 and {p["nguoi"] for p in cua_lan} == {lan} and {p["ten"] for p in cua_lan} == {"Người thử Lan"}
    tat_ca = _phien(chu)
    assert {p["ten"] for p in tat_ca} == {TEN_WEB, "Người thử Lan"} and len(tat_ca) == 3
    cua_chu = next(p["ma"] for p in tat_ca if p["phien_nay"])
    # Lan không cho thiết bị của Chủ ra được; câu trả lời giống hệt mã lạ
    tl = may_lan.goi("POST", "/tai-khoan/phien/cho-ra", json={"ma": cua_chu})
    assert tl.status_code == 400 and tl.json() == may_lan.goi("POST", "/tai-khoan/phien/cho-ra",
                                                              json={"ma": "phien_khong_co"}).json()
    assert chu.goi("GET", "/tai-khoan/toi").status_code == 200
    # danh sách mọi người chỉ Chủ xem được
    assert may_lan.goi("GET", "/tai-khoan/moi-nguoi").status_code == 403
    moi_nguoi = chu.goi("GET", "/tai-khoan/moi-nguoi").json()["nguoi"]
    assert {(n["ten"], n["la_chu"]) for n in moi_nguoi} == {(TEN_WEB, True), ("Người thử Lan", False)}
    # Lan cho thiết bị kia của chính mình ra; Chủ cho thiết bị còn lại của Lan ra
    kia = next(p["ma"] for p in cua_lan if not p["phien_nay"])
    assert may_lan.goi("POST", "/tai-khoan/phien/cho-ra", json={"ma": kia}).status_code == 200
    assert may_lan_hai.goi("GET", "/tai-khoan/toi").status_code == 403
    con = next(p["ma"] for p in _phien(chu) if p["nguoi"] == lan)
    assert chu.goi("POST", "/tai-khoan/phien/cho-ra", json={"ma": con}).status_code == 200
    assert may_lan.goi("GET", "/tai-khoan/toi").status_code == 403
    assert chu_nha.goi("GET", "/tai-khoan/lan-dau").status_code == 200


@bai("T1.17", lat="1.13", ma=["30.13", "30.16"], cau=[39], nguyen_ly=["P6"])
def test_lich_su_dang_nhap_cua_minh_va_mang_lan_dau_thay_duoc_ghi_cho_dung_nguoi(tk):
    co_chu(tk)
    chu = vao_da_thay(tk, khach=KhachTu(tk, "203.0.113.5"))
    lan = them_nguoi(tk, chu, "Lan", "thanh_vien", MK_HAI)
    assert Khach(tk).vao("Người thử Lan", "mat-khau-sai-cua-bai").status_code == 401
    may_lan = vao_da_thay(tk, "Người thử Lan", MK_HAI, khach=KhachTu(tk, "198.51.100.7"))
    # mạng đầu tiên của một người không phải mạng lạ; cùng dải mạng cũng không
    vao_da_thay(tk, khach=KhachTu(tk, "203.0.113.200"))
    assert [d for d in _lich_su(chu) if d["loai"] == "mang_la"] == []
    # Chủ đăng nhập từ một dải mạng chưa từng thấy: một dòng cảnh báo, của đúng Chủ; lần sau từ dải đó thì không báo nữa
    vao_da_thay(tk, khach=KhachTu(tk, "192.0.2.44"))
    vao_da_thay(tk, khach=KhachTu(tk, "192.0.2.45"))
    cua_chu = _lich_su(chu)
    la = [d for d in cua_chu if d["loai"] == "mang_la"]
    assert len(la) == 1 and la[0]["ten"] == TEN_WEB
    # lịch sử của Lan: một lần sai mật khẩu, một lần đạt, không có dòng nào của Chủ, không có cảnh báo của Chủ
    cua_lan = _lich_su(may_lan)
    assert {d["nguoi"] for d in cua_lan} == {lan}
    assert [d["loai"] for d in cua_lan] == ["dat", "hong"] and cua_lan[1]["ly_do"] == "sai_mat_khau"
    assert all(type(d["luc"]) is int for d in cua_lan) and cua_lan[0]["luc"] >= cua_lan[1]["luc"]
    # Chủ thấy của mọi người; không dòng nào mang mật khẩu, địa chỉ hay bánh phiên
    assert {d["ten"] for d in cua_chu if d["ten"]} == {TEN_WEB, "Người thử Lan"}
    chu_in = repr(cua_chu) + repr(cua_lan)
    assert MK not in chu_in and MK_HAI not in chu_in and "192.0.2" not in chu_in and "mat-khau-sai" not in chu_in
    assert all(gt not in chu_in for gt in chu.banh.values())
