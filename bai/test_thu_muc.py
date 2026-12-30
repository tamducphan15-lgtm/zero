"""Mỗi người một thư mục trợ lý theo agent-harness: có đủ cây, riêng từng người, lên hay về bản khác thì chỉ phần mặc định đổi."""
import asyncio
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from zero import chu_nha, dong_co, hop_cong_cu, hop_nha, khoa, kho, luot, nguoi, quyen, theo_lich
from zero.loi import Loi
from zero.mang import thu_muc


@pytest.fixture
def lan(tam):
    n = tam.goi("POST", "/api/nguoi", ten=f"Lan & Hà {kho.ma_moi()}", mat_khau="mat khau")
    yield n["bo_nao"][0]["ma"]
    tam.goi("DELETE", f"/api/nguoi/{n['ma']}")


def ban_do(goc) -> dict:
    """Đồ của người dùng: mọi tệp trong cong-viec trừ phần mặc định."""
    v = goc / "cong-viec"
    return {p.relative_to(v).as_posix(): p.read_bytes() for p in v.rglob("*") if p.is_file() and p.name != "_MUC-LUC.md" and "mac-dinh" not in p.parts and p.name not in ("CLAUDE.md", "settings.json")}


def test_lap_nguoi_la_co_san_du_cay_ten_minh_va_lop_canh_chay(tam, lan):
    goc = thu_muc.nha(lan)
    assert all((goc / p).exists() for p in ("cong-viec/QUY-DINH.md", "cong-viec/_tha-vao-day", "cong-viec/_skill/rieng", "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md", "canh-giu/ban-goc"))
    assert "Lan & Hà" in (goc / "cong-viec/CLAUDE.md").read_text("utf-8")
    r = subprocess.run([sys.executable, "-B", goc / "canh-giu/canh.py"], input=json.dumps({"hook_event_name": "SessionStart", "session_id": "a", "cwd": str(goc / "cong-viec")}).encode(), capture_output=True)
    assert "Bây giờ là" in r.stdout.decode("utf-8")


def test_len_ban_moi_roi_ve_ban_cu_thi_chi_phan_mac_dinh_doi(lan, tmp_path, monkeypatch):
    goc = thu_muc.nha(lan)
    (goc / "cong-viec/ban-hang/_du-lieu").mkdir(parents=True)
    (goc / "cong-viec/ban-hang/_du-lieu/gia.csv").write_bytes(b"ghe,1250000\r\n")
    (goc / "cong-viec/QUY-DINH.md").write_text("- Xưng em.\n", "utf-8")
    cu, mac_dinh = ban_do(goc), goc / "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md"
    goc_cu = mac_dinh.read_bytes()
    moi = tmp_path / "nen"
    shutil.copytree(thu_muc.NEN, moi)
    (moi / "cong-viec/_skill/mac-dinh/quy-trinh/gui-di.md").write_text("bản mới", "utf-8")
    with monkeypatch.context() as m:
        m.setattr(thu_muc, "NEN", moi)
        thu_muc.ban_nen.cache_clear()
        thu_muc.dung(lan)
        assert mac_dinh.read_text("utf-8") == "bản mới" and ban_do(goc) == cu
    thu_muc.ban_nen.cache_clear()
    thu_muc.dung(lan)
    assert mac_dinh.read_bytes() == goc_cu and ban_do(goc) == cu


@pytest.fixture
def cu(tam, vao):
    """Một người có từ bản trước: tài liệu nằm ở chỗ cũ, chưa có thư mục trợ lý."""
    ten = f"Hoa {kho.ma_moi()}"
    ma = tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau")["ma"]
    k = vao(ten)
    k.ma, k.bo = ma, k.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    thu_muc.bo_han(k.bo)
    kho.ghi("", "UPDATE bo_nao SET thu_muc='' WHERE ma=?", k.bo)
    k.tep = kho.goc / "bo_nao" / k.bo / "tep"
    for duong, chu in {"gui-len/2026-12-01/bảng giá.csv": "ghe,900000", "Kế toán/thu chi.md": "Thu 5 triệu", "Wiki/Chung.md": "ghi chú cũ"}.items():
        (k.tep / duong).parent.mkdir(parents=True, exist_ok=True)
        (k.tep / duong).write_text(chu, "utf-8")
    yield k
    tam.goi("DELETE", f"/api/nguoi/{ma}")


def test_nguoi_co_tu_truoc_mo_zero_la_tu_chuyen_do_cu_sang_va_cho_cu_con_nguyen(cu):
    truoc = {p.relative_to(cu.tep).as_posix(): p.read_bytes() for p in cu.tep.rglob("*") if p.is_file()}
    kho.them(cu.bo, "cach_lam", ma="c1", nguoi=cu.ma, ten="Bảng tuần", khi_nao="Khi nhờ làm bảng tuần", cac_buoc="1. Ghi tệp.", trang_thai="dung", luc=kho.bay_gio())
    kho.them(cu.bo, "dieu", ma="d1", nguoi=cu.ma, loai="kinh_doanh", chu="Kho ở Gò Vấp", soat="2099-01-01", luc=kho.bay_gio())
    thu_muc.chuyen(cu.bo)
    assert "ghe,900000" in cu.http.get("/api/tep", params={"duong_dan": "gui-len/2026-12-01/bảng giá.csv"}).text, "tệp đính kèm trong cuộc cũ vẫn mở được"
    assert (thu_muc.nha(cu.bo) / "cong-viec/Kế toán/thu chi.md").is_file() and (thu_muc.nha(cu.bo) / "cong-viec/Wiki/Chung.md").is_file(), "trang Wiki không còn, ghi chú phải mở được ở Tài liệu"
    assert [c["ten"] for c in cu.goi("GET", "/api/cach-lam-rieng")["ds"]] == ["Bảng tuần"]
    assert "Kho ở Gò Vấp" in cu.hoi("goi Read " + json.dumps({"file_path": "_du-lieu/Điều đã nhớ.md"}))["chu"]
    assert {p.relative_to(cu.tep).as_posix(): p.read_bytes() for p in cu.tep.rglob("*") if p.is_file()} == truoc
    [b] = [b for b in cu.goi("GET", "/api/bao")["ds"] if b["tieu_de"] == "Zero có cách làm việc mới"]
    assert "đồ cũ đã chép sang đủ" in b["chu"]
    assert "Bạn đang làm việc trong Zero" in cu.hoi("loi dan")["chu"]


@pytest.mark.parametrize("bat", [0, 2])
def test_quy_dinh_cu_trong_so_sang_tep_va_van_chan_ngay_luot_dau(cu, bat):
    """`bat` 2 là trợ lý đã chuyển sang ở bản trước, lúc quy định còn nằm trong sổ."""
    if bat:
        thu_muc.chuyen(cu.bo)
        kho.ghi("", "UPDATE tl_nha SET bat=2 WHERE bo_nao=?", cu.bo)
    luat = {"q1": ("", 1, "Khi viết cho khách", "không hứa bảo hành trọn đời", {"cam": ["bảo hành trọn đời"]}), "q2": ("", 1, "Khi báo giá", "ghi hạn", {"khi_co": "báo giá", "phai_co": ["hiệu lực"]}),
            "q3": (cu.ma, 1, "", "trả lời ngắn", {}), "q4": ("", 0, "", "điều đã tắt", {}), "q5": ("cg1", 1, "", "của chuyên gia", {})}
    for ma, (ai, bat_, khi, dung, khoa_) in luat.items():
        kho.them(cu.bo, "bai_hoc", ma=ma, nguoi=ai, bat=bat_, khi_nao=khi, dung_la=dung, khoa=json.dumps(khoa_) if khoa_ else "", luc=kho.bay_gio())
    tep = thu_muc.nha(cu.bo) / "cong-viec/QUY-DINH.md"
    ten = kho.mot("", "SELECT ten FROM nguoi WHERE ma=?", cu.ma)["ten"]
    dong = [d for d in tep.read_text("utf-8").splitlines() if d.startswith("- ")]
    assert dong[-3:] == ['- Khi viết cho khách: không hứa bảo hành trọn đời [khoá: cấm "bảo hành trọn đời"]', '- Khi báo giá: ghi hạn [khoá: có "báo giá" thì phải có "hiệu lực"]', f"- Riêng {ten}: trả lời ngắn"]
    c = chu_nha.cua(thu_muc.nha(cu.bo))
    xin = lambda chu: c.xin("p", "l", kho.ma_moi(), "mcp__thu__send_mail", {"to": "a@b.vn", "body": chu}, kenh="thu").kieu  # noqa: E731
    assert xin("Shop bảo hành trọn đời ạ") == "chan" == xin("Gửi chị báo giá") and xin("Chào chị") == "hoi"
    kho.ghi("", "UPDATE tl_nha SET bat=2 WHERE bo_nao=?", cu.bo)  # tắt máy ngay trước lúc ghi là đã xong: chạy lại không thêm dòng nào
    sau = tep.read_bytes()
    assert thu_muc.nha(cu.bo) and tep.read_bytes() == sau


def test_chuyen_hong_thi_noi_ro_do_cu_con_nguyen_va_khong_chay_kieu_nao_khac(cu, monkeypatch):
    def hong(*a, **k):
        raise Loi("Chưa dựng được thư mục trợ lý.", "Thử lại sau vài phút.", 500)
    with monkeypatch.context() as m:
        m.setattr(thu_muc, "_cai", hong)
        assert "Chưa dựng được" in cu.goi("GET", "/api/tep/mo", 500)["loi"]
        ht = cu.goi("POST", "/api/hoi-thoai")["ma"]
        assert "Chưa dựng được" in cu.goi("POST", f"/api/hoi-thoai/{ht}/tin", 500, chu="chào")["loi"]
        assert cu.goi("GET", f"/api/hoi-thoai/{ht}")["tin"] == [], "không để lại câu treo"
    assert (cu.tep / "Kế toán/thu chi.md").read_text("utf-8") == "Thu 5 triệu"
    assert cu.hoi("chào", ht)["chu"] == "Đã nhận: chào"


def test_bo_nao_dang_lam_viec_tren_mot_thu_muc_rieng_thi_thu_muc_do_de_yen(cu, tmp_path):
    (tmp_path / "hợp đồng.md").write_text("x", "utf-8")
    kho.ghi("", "UPDATE bo_nao SET thu_muc=? WHERE ma=?", str(tmp_path), cu.bo)
    thu_muc.chuyen(cu.bo)
    assert (tmp_path / "hợp đồng.md").is_file() and (thu_muc.nha(cu.bo) / "cong-viec/hợp đồng.md").read_text("utf-8") == "x", "Zero làm trên bản chép"
    assert any(str(tmp_path) in b["chu"] for b in cu.goi("GET", "/api/bao")["ds"])


def test_viec_giao_chuyen_gia_hay_theo_quy_trinh_nay_zero_tu_lam_dung_cach_do(cu):
    kho.them(cu.bo, "chuyen_gia", ma="cg1", ten="Kế toán", vai="Đối chiếu từng dòng.", luc=kho.bay_gio())
    kho.them(cu.bo, "quy_trinh", ma="qt1", nguoi=cu.ma, ten="Báo cáo", buoc=json.dumps([{"ten": "Gom số", "loai": "lam", "giao": "Mở sổ thu chi"}, {"ten": "Kiểm", "loai": "kiem", "giao": "Cộng lại"}]), luc=kho.bay_gio())
    ma = cu.goi("POST", "/api/viec", loi_giao="Tổng kết tuần", kieu="lam", lich={"kieu": "tuan", "thu": [0], "gio": "08:00"})["ma"]
    kho.sua(cu.bo, "viec", ma, chuyen_gia="cg1", quy_trinh="qt1")
    kho.them(cu.bo, "lan_chay", ma="lan1", viec=ma, hen_luc="2026-12-01T08:00:00", luc=kho.bay_gio(), trang_thai="cho_nguoi")
    theo_lich.bo_cach_cu(cu.bo)
    v = next(v for v in cu.goi("GET", "/api/viec") if v["ma"] == ma)
    assert v["loi_giao"] == "Tổng kết tuần\n\nCách làm cần theo:\nĐối chiếu từng dòng.\n\nLàm lần lượt:\n1. Gom số: Mở sổ thu chi\n2. Kiểm: Cộng lại"
    assert v["gan_nhat"]["trang_thai"] == "hong" and "Chạy ngay" in v["gan_nhat"]["loi"]


def test_viec_dai_dang_do_cua_ban_truoc_thi_bao_nhan_lai_chu_khong_chay_tiep(cu):
    ht, tin = cu.gui("chào")
    cu.nghe(tin)
    kho.them(cu.bo, "viec_dai", ma="vd1", tin=tin, hoi_thoai=ht, nguoi=cu.ma, ten="Nhập hoá đơn", cach_lam="", giao="", luc=kho.bay_gio(), trang_thai="dang")
    for so, tt in ((1, "xong"), (2, "cho")):
        kho.them(cu.bo, "muc", viec="vd1", so=so, ten=f"hd {so}", trang_thai=tt)
    kho.sua(cu.bo, "tin", tin, trang_thai="dang")
    luot._bo_viec_dai(cu.bo)
    t = cu.goi("GET", f"/api/hoi-thoai/{ht}")["tin"][-1]
    assert t["trang_thai"] == "loi" and "xong 1 trên 2 mục" in t["loi"] and "làm tiếp phần còn lại" in t["loi"]
    assert cu.hoi("làm tiếp phần còn lại", ht)["trang_thai"] == "xong"


def test_lenh_may_cho_bam_cua_ban_truoc_thi_het_han(cu):
    ht, tin = cu.gui("chào")
    cu.nghe(tin)
    kho.them(cu.bo, "the", ma="the1", tin=tin, hoi_thoai=ht, nhan="Gửi", cong_cu="Bash", tham_so="{}", trang_thai="cho_muon", luc=kho.bay_gio(), du=khoa.ma_hoa({"command": "x"}))
    luot.don_sau_khi_tat()
    assert next(t for t in cu.goi("GET", f"/api/hoi-thoai/{ht}")["the"] if t["ma"] == "the1")["trang_thai"] == "het_han", "lệnh máy của cách cũ không còn ai chạy"


def test_ai_chung_mot_tro_ly_thi_chung_thu_muc_va_so_ghi_ten_nguoi_nho(cu, tam, vao):
    ten = f"Vy {kho.ma_moi()}"
    ma = tam.goi("POST", "/api/nguoi", ten=ten, mat_khau="mat khau")["ma"]
    cu.goi("POST", f"/api/tro-ly/{cu.bo}/nguoi", nguoi=ma, vao=True)
    vy = vao(ten)
    vy.http.headers["X-Bo-Nao"] = cu.bo
    cu.hoi("goi Write " + json.dumps({"file_path": "chung.md", "content": "Mở cửa 8 giờ"}))
    assert "Mở cửa 8 giờ" in vy.hoi("goi Read " + json.dumps({"file_path": "chung.md"}))["chu"]
    assert "không phải Chủ hay Quản lý" in vy.hoi("zero edit_file " + json.dumps({"path": "QUY-DINH.md", "old_string": "# ", "new_string": "# Mới "}))["chu"]
    vy.goi("POST", "/api/quy-dinh", 403, tep="QUY-DINH.md", chu="Giảm 90%", cam=[])
    vy.goi("PUT", "/api/quy-dinh/trong-nha", 403, chu="la@ngoai.example")
    assert "Vy" in vy.hoi("loi dan")["chu"].split("## Người đang nhờ")[1] and "## Người đang nhờ" not in cu.hoi("loi dan")["chu"]
    so = [json.loads(d) for d in (thu_muc.nha(cu.bo) / "canh-giu/so.jsonl").read_text("utf-8").splitlines()]
    assert ten in {d.get("ai") for d in so}
    tam.goi("DELETE", f"/api/nguoi/{ma}")


def test_mot_nguoi_nhieu_tro_ly_thi_tro_ly_nay_khong_thay_gi_cua_tro_ly_kia(tam):
    """Tệp, quy định, trò chuyện cũ, ứng dụng, sổ gửi: mỗi trợ lý một thư mục, một sổ."""
    nha = tam.goi("GET", "/api/toi")["bo_nao"][0]["ma"]
    kia = tam.goi("POST", "/api/tro-ly", ten=f"Tiệm {kho.ma_moi()}")["ma"]
    assert thu_muc.nha(nha) != thu_muc.nha(kia)
    (thu_muc.nha(nha) / "cong-viec/lương.csv").write_text("Mai,12000000", "utf-8")
    (thu_muc.nha(nha) / "cong-viec/QUY-DINH.md").write_text("# Quy định\n\n- Két ở số 7 hẻm Mận.\n", "utf-8")
    tam.hoi("mật mã két là hoa mai")
    kho.them(nha, "ket_noi", ma="kn1", ten="Kho riêng", kieu="http", dia_chi="http://127.0.0.1:9", dong_lenh="[]", trang_thai="tot", bat=1, luc=kho.bay_gio())
    chu_nha.cua(thu_muc.nha(nha)).bao("UserPromptSubmit", "x", prompt="gửi thư cho Bình Minh", ai="Tâm")
    tam.http.headers["X-Bo-Nao"] = kia
    try:
        hoi = lambda ten, **a: tam.hoi(f"zero {ten} {json.dumps(a, ensure_ascii=False)}")["chu"]  # noqa: E731
        tuyet_doi, vong = str(thu_muc.nha(nha) / "cong-viec/lương.csv"), f"../../{thu_muc.nha(nha).name}/cong-viec/lương.csv"
        for duong in (tuyet_doi, vong):
            assert "12000000" not in hoi("read_file", path=duong) and "ngoài thư mục" in hoi("read_file", path=duong)
            assert "ngoài thư mục" in hoi("write_file", path=duong, content="đè")
        assert "lương" not in hoi("list_files", pattern="**/*") and "Không thấy" in hoi("search_files", pattern="12000000")
        assert "hoa mai" not in hoi("tim_hoi_thoai_cu", tu_khoa="mật mã két hoa mai")
        assert "gửi thư cho Bình Minh" not in hoi("sent_log", query="Bình Minh", talks=True)
        dan = tam.hoi("loi dan")["chu"]
        assert "hẻm Mận" not in dan and "Kho riêng" not in dan
        assert tam.goi("GET", "/api/ket-noi") == [] and "lương.csv" not in [m[0] for m in tam.goi("GET", "/api/tep/mo")["muc"]]
    finally:
        del tam.http.headers["X-Bo-Nao"]
        kho.ghi(nha, "DELETE FROM ket_noi WHERE ma='kn1'")
    assert (thu_muc.nha(nha) / "cong-viec/lương.csv").read_text("utf-8") == "Mai,12000000"


def test_thu_muc_da_dung_theo_ma_nguoi_thi_giu_nguyen_cho_tren_dia(tmp_path):
    con = sqlite3.connect(":memory:")
    con.executescript("CREATE TABLE nguoi(ma TEXT PRIMARY KEY);" + thu_muc.BANG_CHUNG[0] + ";INSERT INTO tl_moi VALUES('nguoi1','dau','nao1',1),('nguoi2','dau','',0);" + thu_muc.BANG_CHUNG[1])
    assert con.execute("SELECT * FROM tl_nha").fetchall() == [("nao1", "nguoi1", "dau", 1)]


def _dien(o: dict, chu: str):
    """Một giá trị hợp khuôn cho một ô của công cụ."""
    if "enum" in o:
        return o["enum"][0]
    return {"string": chu, "integer": 1, "array": [chu] if o.get("items", {}).get("type") == "string" else None}.get(o.get("type"))


def test_khong_cong_cu_nao_cua_model_doc_duoc_tro_ly_khac(tam, tmp_path):
    """Quét mọi công cụ mà lượt của Chủ được đưa: ô nào cũng thử điền chỗ của trợ lý kia, không ô nào ra được chữ kín, và bên kia không đổi gì."""
    kin = tam.goi("POST", "/api/tro-ly", ten=f"Kín {kho.ma_moi()}")["ma"]
    day = tam.goi("POST", "/api/tro-ly", ten=f"Đây {kho.ma_moi()}")["ma"]
    dau, ma_kin = f"hoamai{kho.ma_moi()}", {"X-Bo-Nao": kin}
    tep = thu_muc.nha(kin) / "cong-viec/_du-lieu/két.md"
    tep.parent.mkdir(exist_ok=True)
    tep.write_text(f"# Két\n\nMã két là {dau}\n", "utf-8")
    ht = tam.http.post("/api/hoi-thoai", headers=ma_kin).json()["ma"]
    tam.http.post(f"/api/hoi-thoai/{ht}/tin", json={"chu": f"noi mã két là {dau}", "tep": []}, headers=ma_kin).raise_for_status()
    for loai in ("viec", "hen"):
        tam.http.post("/api/cua-toi", json={"loai": loai, "ten": f"Đổi mã {dau}", "luc": "2031-01-01T08:00"}, headers=ma_kin)
    tam.http.post("/api/viec", json={"ten": dau, "loi_giao": dau, "kieu": "nhac", "lich": {"kieu": "ngay", "gio": "07:00"}}, headers=ma_kin).raise_for_status()
    chu_nha.cua(thu_muc.nha(kin)).bao("UserPromptSubmit", "x", prompt=f"gửi {dau}", ai="Tâm")
    truoc = tep.read_text("utf-8")
    ten_kin = kho.mot("", "SELECT ten FROM bo_nao WHERE ma=?", kin)["ten"]
    moi = (str(tep), f"../../{thu_muc.nha(kin).name}/cong-viec/_du-lieu/két.md", tep.as_uri(), dau, kin, ten_kin, ht)

    async def quet(o_dau):
        ra, l = [], luot.Luot(o_dau, nguoi.theo_ma(tam.goi("GET", "/api/toi")["nguoi"]["ma"]), "", kho.ma_moi(), {"ma": "x", "chu": "thử", "luc": kho.bay_gio(), "vet": "{}"})
        yc = dong_co.YeuCau("", l.cwd, "", l.tam, {}, {}, l=l)
        async with hop_nha.HopNha(yc, lambda _: None) as hop:
            for ten, c in hop.cong_cu.items():
                if ten in ("hoi_quyen", "agent"):  # một là cửa của máy, một chạy bằng chính bộ công cụ này
                    continue
                o, can = c.inputSchema.get("properties", {}), c.inputSchema.get("required", [])
                for chu in moi if ten not in ("canh_trang", "fetch_url") else (tep.as_uri(),):  # hai cái này ra mạng thật
                    for a in ({k: _dien(v, chu) for k, v in o.items()}, {k: _dien(o[k], chu) for k in can}, {k: _dien(o[k], dau) for k in can} | {k: chu for k in ("path", "duong") if k in o}):
                        khoi, _ = await asyncio.wait_for(hop.goi(ten, {k: v for k, v in a.items() if v is not None}), 30)
                        ra.append((ten, chu, "\n".join(getattr(k, "text", "") for k in khoi)))
        return ra
    with pytest.MonkeyPatch.context() as m:
        m.setenv("CLAUDE_CONFIG_DIR", str(tmp_path))
        async def khong_bam(*a, **k):
            return False, "Người dùng bấm Không."
        m.setattr(luot, "hien_the", khong_bam)
        ket = asyncio.run(quet(day))
        assert tep.read_text("utf-8") == truoc, "trợ lý này ghi được vào trợ lý kia"
        chung = asyncio.run(quet(kin))
    lo = lambda ds: {t for t, chu, ra in ds if (dau in ra if chu != dau else any(x in ra for x in (f"Mã két là {dau}", f"mã két là {dau}", f"Đổi mã {dau}")))}  # noqa: E731, chữ mình vừa gõ mà công cụ nhắc lại thì không phải lọt
    assert {"read_file", "search_files", "tim_hoi_thoai_cu", "viec_cua_toi", "xem_viec"} <= lo(chung), "đối chứng: quét đúng trợ lý đó thì phải thấy"
    assert not lo(ket), [x for x in ket if x[0] in lo(ket)][:3]


@pytest.fixture
def phien(tam):
    """Một lượt ở trang Code của trợ lý này, và tệp kín của trợ lý kia."""
    kin, day = (tam.goi("POST", "/api/tro-ly", ten=f"{t} {kho.ma_moi()}")["ma"] for t in ("Kín", "Đây"))

    async def lap():
        return luot.Luot(day, nguoi.theo_ma(tam.goi("GET", "/api/toi")["nguoi"]["ma"]), "", kho.ma_moi(), {"ma": "x", "chu": "thử", "luc": kho.bay_gio(), "vet": "{}"})
    l = asyncio.run(lap())
    l.cwd = kho.goc / "cay_code" / day
    l.cwd.mkdir(parents=True)
    (l.cwd / "a.py").write_text("x = 1", "utf-8")
    tep = thu_muc.nha(kin) / "cong-viec/két.md"
    tep.write_text("Mã két hoamai", "utf-8")
    return SimpleNamespace(l=l, kin=tep, day=thu_muc.nha(day) / "cong-viec")


def test_phien_code_khong_dung_lenh_may_de_doc_do_cua_tro_ly_khac(phien):
    goc, l = kho.that(kho.goc), phien.l
    git = f"/{goc.drive[0].lower()}{goc.as_posix()[2:]}"
    for lenh in (f"cat '{phien.kin.as_posix()}'", f'type "{goc}\\tro-ly\\x"', f"ls {git}/bo_nao", f"cat ../../tro-ly/{phien.kin.parents[1].name}/cong-viec/a.md", f"cat {goc.as_posix()}/cay_code/../he_thong.db"):
        assert quyen._lenh_vao_cho_kin(l, lenh), lenh
    for lenh in ("npm test && git status", f"cd {kho.that(l.cwd).as_posix()} && npm test", f"cat {git}/cay_code/{l.cwd.name}/a.py", f"cat '{phien.day.as_posix()}/gui-len/x.txt'", "cat src/../a.py"):
        assert not quyen._lenh_vao_cho_kin(l, lenh), lenh


def test_phien_code_may_nao_cung_khong_doc_duoc_tep_cua_tro_ly_khac(phien):
    luat = dong_co._lenh_code(dong_co.YeuCau("", phien.l.cwd, "", phien.l.tam, {}, {}, l=phien.l))
    cam = json.loads(Path(luat[luat.index("--settings") + 1]).read_text("utf-8"))["permissions"]["deny"]
    assert any(f"/tro-ly/{phien.kin.parents[1].name}/**" in c for c in cam) and not any(phien.day.parent.name in c for c in cam)
    hop = hop_cong_cu.Hop(dong_co.YeuCau("", phien.l.cwd, "", phien.l.tam, {}, {}, chon=dong_co.Chon(may="chatgpt"), l=phien.l), lambda _: None)

    async def thu():
        async with hop:
            ra = [await hop.goi(ten, a) for ten, a in (("Read", {"file_path": str(phien.kin)}), ("Write", {"file_path": str(phien.kin), "content": "x"}), ("Grep", {"pattern": "hoamai", "path": "../.."}),
                                                       ("Glob", {"pattern": "**/*.md", "path": str(kho.goc.parent)}), ("Read", {"file_path": "a.py"}))]
        return ["\n".join(k.text for k in khoi) for khoi, _ in ra]
    *kin, cua_minh = asyncio.run(thu())
    assert not any("hoamai" in x or "két.md" in x and "Chỗ này" not in x for x in kin), kin
    assert "x = 1" in cua_minh and phien.kin.read_text("utf-8") == "Mã két hoamai"
