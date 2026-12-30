"""Bot khách nằm chung trợ lý với người trong nhà thì lúc mở Zero dời sang một trợ lý khách riêng. Hỏng giữa chừng thì bot cũ vẫn chạy như chưa có gì."""
import json

import pytest
from test_khach import hang, noi  # noqa: F401

from zero import kho, khoa
from zero.mang import doi_bot, khach, thu_muc, viec_khach

V = "_du-an/ban-hang"


@pytest.fixture
def cu(tam, nhi):
    """Một trợ lý nhà có bot kiểu mới, bot đọc chuyên gia kiểu cũ, một kênh, một khách đã đặt đơn, và chuyện trong nhà."""
    b = tam.goi("POST", "/api/tro-ly", ten="Tiệm Lan")["ma"]
    tam.goi("POST", f"/api/tro-ly/{b}/nguoi", nguoi=kho.mot("", "SELECT ma FROM nguoi WHERE ten='Nhi'")["ma"], vao=True)
    goc = thu_muc.nha(b) / "cong-viec"
    for d, chu in {"QUY-DINH.md": "- Xưng em với khách.\n- Người trong nhà: nhi@tiem.example\n", f"{V}/QUY-DINH.md": "# Bán hàng\nKhi nào: trả lời khách\n\n- Giữ đúng giá.\n\n## Nguồn\n- Phí giao: `_du-lieu/giao.md`\n",
                   f"{V}/_du-lieu/gia.md": "- Áo linen: 390.000đ\n", "_du-lieu/giao.md": "- Phí giao 25.000đ\n", "_du-lieu/luong.md": "Lương Hoa 12.000.000đ", f"{V}/bao-gia-an-phat.md": "Báo giá riêng cho An Phát", "Tài liệu/menu.md": "- Trà gừng: 30.000đ\n"}.items():
        (goc / d).parent.mkdir(parents=True, exist_ok=True)
        (goc / d).write_text(chu, "utf-8")
    luc, cg = kho.bay_gio(), "cg1"
    kho.them(b, "chuyen_gia", ma=cg, ten="Tư vấn", vai="Hỏi khách uống nóng hay lạnh.", luc=luc)
    kho.them(b, "bai_hoc", ma="q1", khi_nao="Khách hỏi giảm giá", dung_la="mời mua hai ly", nguoi=cg, luc=luc)
    kho.ghi(b, "INSERT INTO rieng_tep(chu, duong, luc) VALUES(?,?,?)", cg, "Tài liệu/menu.md", luc)
    kho.them(b, "bk_bot", ma="moi1", ten="Lan", chuyen_gia="", che_do="soan", dat=json.dumps({"shop": "Tiệm Lan", "viec": V}), luc=luc)
    kho.them(b, "bk_bot", ma="cu1", ten="Mây", chuyen_gia=cg, che_do="tat", dat=json.dumps({"shop": "Tiệm Lan"}), luc=luc)
    kho.them(b, "bk_hoc", ma="h1", bot="cu1", hoi="Có gói quà không?", dap="Dạ có ạ", bat=1, luc=luc)
    kho.them(b, "kh_kenh", ma="k1", loai="telegram", ten="Bot TG", ngoai="7", bot="moi1", bi_mat=khoa.ma_hoa({"token": "7:x"}), bat=0, luc=luc)
    kho.them(b, "kh_khach", ma="kh1", ten="Hoa", dien_thoai="0912000111", luc=luc)
    kho.them(b, "kh_cuoc", ma="c1", kenh="k1", ngoai="99", kieu="rieng", khach="kh1", luc=luc)
    kho.them(b, "kh_tin", ma="t1", cuoc="c1", vai="khach", chu="polo sao", luc=luc)
    kho.them(b, "dk_don", ma="d1", so=1, kieu="don", cuoc="c1", khach="kh1", nd=json.dumps({"mon": [{"ten": "Áo linen", "sl": 1, "gia": 390000, "ghi": ""}], "luc": "", "ten": "Hoa", "dien_thoai": "0912000111", "dia_chi": "", "phi": None}), luc=luc)
    (kho.goc / "bo_nao" / b / "khach" / "c1").mkdir(parents=True)
    (kho.goc / "bo_nao" / b / "khach" / "c1" / "anh.jpg").write_bytes(b"x")
    yield b
    for x in [b, *(h["sang"] for h in kho.doc("", "SELECT sang FROM db_doi WHERE tu=?", b))]:
        kho.ghi("", "UPDATE bo_nao SET xoa_luc=? WHERE ma=?", luc, x)


def con_chay(b: str) -> tuple:
    return tuple(kho.mot(b, f"SELECT count(*) n FROM {t} WHERE xoa=0")["n"] for t in ("bk_bot", "kh_kenh"))


def cac_nha() -> set[str]:
    return {h["ma"] for h in kho.doc("", "SELECT ma FROM bo_nao WHERE xoa_luc=''")}


def test_doi_sang_tro_ly_rieng_chi_mang_theo_nguon_con_kenh_cuoc_don_thi_du(cu, tam):
    moi = doi_bot.chuyen(cu)
    h = kho.mot("", "SELECT * FROM bo_nao WHERE ma=?", moi)
    assert h["loai"] == "khach" and h["ten"] == "Khách của Tiệm Lan" and not h["xoa_luc"]
    vai = lambda b: {(v["nguoi"], v["vai"]) for v in kho.doc("", "SELECT * FROM vai WHERE bo_nao=?", b)}  # noqa: E731
    assert vai(moi) == vai(cu) and len(vai(moi)) == 2
    goc = thu_muc.nha(moi) / "cong-viec"
    tep = {p.relative_to(goc).as_posix(): p.read_text("utf-8") for p in goc.rglob("*.md") if "mac-dinh" not in p.parts and p.name not in ("CLAUDE.md", "_MUC-LUC.md")}
    assert {f"{V}/_du-lieu/gia.md", "_du-lieu/giao.md", f"{V}/_du-lieu/Tài liệu/menu.md"} <= set(tep)
    tat = "\n".join(tep.values())
    assert not [x for x in ("12.000.000", "An Phát", "nhi@tiem.example") if x in tat] and "Xưng em" in tat and "Giữ đúng giá" in tat and "nóng hay lạnh" in tat and "- Khách hỏi giảm giá: mời mua hai ly" in tat and "- Khách hỏi Có gói quà không: Dạ có ạ" in tat
    assert set(viec_khach.doc_duoc(moi, V)) == {f"{V}/_du-lieu/gia.md", "_du-lieu/giao.md", f"{V}/_du-lieu/Tài liệu/menu.md", f"{V}/_du-lieu/dieu-da-day.md"}
    assert {x["ma"]: (x["che_do"], json.loads(x["dat"])["viec"]) for x in kho.doc(moi, "SELECT * FROM bk_bot")} == {"moi1": ("soan", V), "cu1": ("tat", V)}  # trạng thái như trước khi dời
    assert con_chay(moi) == (2, 1) and con_chay(cu) == (0, 0)  # một kênh chỉ một nơi nghe
    assert khoa.giai(kho.mot(moi, "SELECT bi_mat FROM kh_kenh")["bi_mat"]) == {"token": "7:x"}
    assert [kho.mot(moi, f"SELECT count(*) n FROM {t}")["n"] for t in ("kh_cuoc", "kh_tin", "dk_don")] == [1, 1, 1] and (kho.goc / "bo_nao" / moi / "khach/c1/anh.jpg").is_file()
    assert (thu_muc.nha(cu) / "cong-viec" / V / "_du-lieu/gia.md").is_file() and kho.mot(cu, "SELECT chu FROM kh_tin")["chu"] == "polo sao"  # đường cũ còn nguyên
    bao = [x for x in kho.doc(moi, "SELECT * FROM bao") if "trợ lý riêng" in x["tieu_de"]]
    assert len(bao) == len(khach.quan_ly(moi))
    assert doi_bot.chuyen(cu) == "" and doi_bot.chuyen(moi) == "" and len(kho.doc("", "SELECT 1 FROM db_doi WHERE tu=?", cu)) == 1
    khach.xoa_khach(moi, "kh1")  # khách xin xoá thì bản chép cũ cũng phải hết
    assert not [b for b in (moi, cu) if kho.mot(b, "SELECT 1 FROM kh_tin") or kho.mot(b, "SELECT 1 FROM kh_khach")]


def test_hong_giua_chung_thi_chua_doi_gi_lan_sau_lam_lai(cu, monkeypatch):
    truoc = cac_nha()
    with monkeypatch.context() as m:
        m.setattr(doi_bot.shutil, "copytree", lambda *_, **__: (_ for _ in ()).throw(OSError("ổ đầy")))
        with pytest.raises(OSError):
            doi_bot.chuyen(cu)
    assert cac_nha() == truoc and con_chay(cu) == (2, 1)
    moi = doi_bot.chuyen(cu)
    assert cac_nha() == truoc | {moi} and con_chay(cu) == (0, 0)


def test_tat_may_ngay_sau_khi_tat_kenh_cu_thi_lan_mo_sau_dua_ban_moi_ra(cu, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(doi_bot, "_dua_ra", lambda *_: (_ for _ in ()).throw(OSError("mất điện")))
        with pytest.raises(OSError):
            doi_bot.chuyen(cu)
    do = kho.mot("", "SELECT sang FROM db_doi WHERE tu=?", cu)["sang"]
    assert do not in cac_nha() and con_chay(cu) == (0, 0)
    assert doi_bot.chuyen(cu) == do and do in cac_nha() and con_chay(do) == (2, 1)


def test_kenh_va_bot_khach_chi_o_tro_ly_loai_khach(tam, cu, hang):  # noqa: F811
    dau = {"x-bo-nao": cu}
    for duong, than in (("/api/khach/kenh", {"loai": "telegram", "o": {"token": "8:y"}}), ("/api/bot-khach", {"ten": "A", "dat": {"shop": "B", "viec": V}}), ("/api/tao-chatbot/bot", {"shop": "B", "ban": "Áo 100.000đ"})):
        r = tam.http.post(duong, json=than, headers=dau)
        assert r.status_code == 409 and "trợ lý trả lời khách" in r.json()["loi"], duong
