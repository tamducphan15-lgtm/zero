"""Các kênh Zalo và Threads: khoá xoay vòng không mất, chữ ký sai không nhận, tin cũ không đọc lại, nick cá nhân nối bằng mã QR qua một chương trình riêng."""
import json
import time

from test_khach import ban, cuoc, doi, ds, gui, hang, nao, noi  # noqa: F401

from zero import kho


def test_zalo_oa_doi_khoa_dung_mot_lan_va_kiem_chu_ky(tam, hang, nao):  # noqa: F811
    k = noi(tam, "zalo_oa", app="88", bi_mat_app="app-mat", bi_mat_oa="oa-mat", lam_moi="lam-moi-1", xac_thuc="zalo_verifierABC123.html")
    ban(k, hang.tin_oa("z1", "Chào OA, hỏi vải linen"))
    c = cuoc(tam, "vải linen")
    doi(lambda: cuoc(tam, "vải linen")["ten"] == "Chị Hoa")
    hang.token_oa = "da-het-han"  # Zalo thu hồi mã giữa chừng: làm mới đúng một lần rồi gửi tiếp
    lan = hang.lan_cap
    assert gui(tam, c, "Dạ còn ạ")["trang_thai"] == "xong" and hang.lan_cap == lan + 1
    assert gui(tam, c, "Dạ mời chị ghé")["trang_thai"] == "xong" and hang.lan_cap == lan + 1
    ban(k, hang.tin_oa("z1", "Nhân viên trả lời ở OA", cua_oa=True))
    doi(lambda: cuoc(tam, "vải linen")["tin"][-1]["chu"] == "Nhân viên trả lời ở OA")
    tho, dau = hang.tin_oa("z1", "giả")
    ban(k, (tho.replace("giả".encode(), "khác".encode()), dau), 401)
    assert 'content="ABC123"' in tam.http.get("/zalo_verifierABC123.html").text
    assert tam.http.get("/zalo_verifierSAI.html").status_code == 404


def test_zalo_bot_khong_doc_lai_tin_cu(tam, hang):  # noqa: F811
    noi(tam, "zalo_bot", token="12:dung")
    hang.tin_zbot("t1", "Ted hỏi thắt lưng", ma="lap1")
    hang.tin_zbot("t1", "Ted hỏi thắt lưng", ma="lap1")
    hang.tin_zbot("t1", "màu nâu nhé", ma="lap2")
    c = doi(lambda: (x := cuoc(tam, "thắt lưng")) and len(x["tin"]) > 1 and x)
    assert [t["chu"] for t in c["tin"]] == ["Ted hỏi thắt lưng", "màu nâu nhé"] and not c["gui_anh"]
    gui(tam, c, "Dạ có màu nâu")
    assert hang.gui[-1]["kenh"] == "zalo_bot"
    assert "mã của bot" in noi(tam, "zalo_bot", 400, token="12:sai")["loi"]


def test_threads_tra_loi_cong_khai_duoi_binh_luan(tam, hang):  # noqa: F811
    k = noi(tam, "threads", token="th-mat", bi_mat_app="app-mat")
    ban(k, hang.tin_threads("Mẫu túi cói này giá sao", "r1"))
    ban(k, hang.tin_threads("Dạ bên em trả lời", "r2", cha="r1", ai="tiemmaylan"))
    c = doi(lambda: (x := cuoc(tam, "túi cói")) and len(x["tin"]) == 2 and x)
    assert [t["vai"] for t in c["tin"]] == ["khach", "nguoi"] and c["ten"] == "@kh1"
    gui(tam, c, "Dạ em gửi giá ạ")
    assert hang.gui[-1] == {"kenh": "threads", "toi": "r1", "chu": "Dạ em gửi giá ạ", "anh": None}


def test_zalo_ca_nhan_quet_ma_roi_nhan_va_gui(tam, hang, nao):  # noqa: F811
    tam.goi("POST", "/api/khach/zalo/qr")
    assert doi(lambda: (x := tam.goi("GET", "/api/khach/zalo/qr"))["trang_thai"] == "quet" and x)["qr"].startswith("data:image/png")
    nha = next((kho.goc / "bo_nao" / nao / "zalo").iterdir())
    (nha / "da-quet").write_text("ok")
    ma = doi(lambda: (x := tam.goi("GET", "/api/khach/zalo/qr"))["trang_thai"] == "xong" and x)["kenh"]
    tin = [{"id": "g1", "threadId": "k1", "text": "Chị hỏi khăn piêu", "ts": time.time() * 1000}, {"id": "g2", "threadId": "n1", "text": "tối ăn khăn piêu gì cả nhà", "ts": time.time() * 1000}]
    (nha / "den").write_text("\n".join(json.dumps(t) for t in tin), "utf-8")
    c = cuoc(tam, "khăn piêu")
    assert c["ten"] == "Chị Thu" and len(ds(tam, tim="khăn piêu")) == 1  # nhóm của nick cá nhân thì không vào hộp thư
    assert gui(tam, c, "Dạ có ạ")["trang_thai"] == "xong" and '"chu": "Dạ có ạ"' in (nha / "di").read_text("utf-8")
    tam.goi("DELETE", f"/api/khach/kenh/{ma}")
    loai = {x["ma"]: x for x in tam.goi("GET", "/api/khach/kenh")["loai"]}
    assert "khoá" in loai["zalo"]["rui_ro"] and loai["zalo"]["qr"] and not loai["zalo_bot"]["rui_ro"]
