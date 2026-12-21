"""T1.28: bước quét giao diện bằng Impeccable bản đã ghim (câu 100)."""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest

from dung import kiem
from dung.phu import bai

SLOP = ".the { border-radius: 12px; border: 1px solid #ccc; border-left: 3px solid #ff7a3c; padding: 10px; }\n"


@pytest.fixture(scope="module")
def ghim():
    return kiem.doc_ghim(kiem.TEP_GHIM)


def _nha_gia(tmp_path: Path, ghim_that: dict) -> tuple[Path, dict]:
    """Một thư mục nhà giả có đủ chỗ của Impeccable, và bản ghim khớp với nó. Bộ máy ở đây là vài byte bịa."""
    nha = tmp_path / "nha"
    ky_nang = kiem.thu_muc_ky_nang(nha)
    (ky_nang / "scripts").mkdir(parents=True)
    (ky_nang / "SKILL.md").write_text("ky nang gia", encoding="utf-8")
    g = dict(ghim_that)
    may = kiem.may_quet(g, nha)
    may.parent.mkdir(parents=True)
    may.write_bytes(b"bo may gia")
    g["bo_may_sha256"] = kiem.van_tay(may)
    (ky_nang / "scripts" / "engine-checksums.txt").write_text(
        f"{g['bo_may']} {g['bo_may_tep']} {g['bo_may_sha256']}\n", encoding="utf-8")
    g["thu_muc_ky_nang_sha256"] = kiem.van_tay_thu_muc(ky_nang)
    (nha / ".impeccable" / "config.json").write_text('{"telemetry": false}', encoding="utf-8")
    return nha, g


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=[])
def test_T1_28_may_nay_dung_ban_da_ghim_va_da_tat_gui_so_lieu(ghim):
    assert (ghim["ky_nang"], ghim["commit"], ghim["bo_may"]) == ("4.13.8", "f62fb6983", "0.1.42")
    assert kiem.kiem_ghim(ghim) == []
    # Bộ máy đọc số bản của kỹ năng khi được chỉ thư mục kỹ năng; không chỉ thì nó in số bản của chính nó.
    may = str(kiem.may_quet(ghim, Path.home()))
    env = {**os.environ, "IMPECCABLE_SKILL_DIR": str(kiem.thu_muc_ky_nang(Path.home()))}
    ra = subprocess.run([may, "--version"], capture_output=True, timeout=30, env=env)
    assert ra.stdout.decode().strip() == ghim["ky_nang"]


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=["P5"])
def test_T1_28_van_tay_sai_hoac_con_gui_so_lieu_la_do(tmp_path, ghim):
    nha, g = _nha_gia(tmp_path, ghim)
    assert kiem.kiem_ghim(g, nha) == []
    # thiếu một ô của bản ghim
    assert kiem.kiem_ghim({k: v for k, v in g.items() if k != "commit"}, nha)
    # bộ máy bị đổi một byte
    may = kiem.may_quet(g, nha)
    may.write_bytes(b"bo may gia.")
    assert any("bộ máy" in d for d in kiem.kiem_ghim(g, nha))
    may.write_bytes(b"bo may gia")
    # thư mục kỹ năng có thêm một tệp (ví dụ sau một lần cập nhật)
    them = kiem.thu_muc_ky_nang(nha) / "reference.md"
    them.write_text("x", encoding="utf-8")
    assert any("thư mục kỹ năng" in d for d in kiem.kiem_ghim(g, nha))
    g2 = {**g, "thu_muc_ky_nang_sha256": kiem.van_tay_thu_muc(kiem.thu_muc_ky_nang(nha))}
    assert kiem.kiem_ghim(g2, nha) == []
    # gửi số liệu: bật, thiếu ô, tệp hỏng, không có tệp đều đỏ
    cau_hinh = nha / ".impeccable" / "config.json"
    for noi_dung in ('{"telemetry": true}', "{}", "khong phai json", '{"telemetry": "false"}'):
        cau_hinh.write_text(noi_dung, encoding="utf-8")
        assert any("số liệu" in d for d in kiem.kiem_ghim(g2, nha)), noi_dung
    cau_hinh.rename(cau_hinh.with_name("config.cu"))
    assert any("số liệu" in d for d in kiem.kiem_ghim(g2, nha))
    # máy chưa cài
    assert kiem.kiem_ghim(g2, tmp_path / "nha-trong")
    # bước quét đỏ theo, không chạy bộ máy lạ
    (tmp_path / "kho" / "web").mkdir(parents=True)
    (tmp_path / "kho" / "dung").mkdir()
    (tmp_path / "kho" / "web" / "a.css").write_text(SLOP, encoding="utf-8")
    kiem.TEP_GHIM.read_bytes()  # bản ghim thật không bị đụng
    (tmp_path / "kho" / "dung" / "impeccable.txt").write_text(
        "".join(f"{k}={v}\n" for k, v in g2.items()), encoding="utf-8")
    loi, _ = kiem.quet_giao_dien(tmp_path / "kho", chi_doi=False, nha=nha)
    assert any("số liệu" in d for d in loi) and len(loi) == 1


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=["C11.1"])
def test_T1_28_bo_quet_song_bat_duoc_loi_cai_san(tmp_path, ghim):
    """Bài gài: một tệp cố ý mang lỗi mà bộ quét phải kêu. Không có bài này thì "không lỗi" có thể chỉ là không quét."""
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "sach.css").write_text(".the { border-radius: 12px; padding: 10px; }\n", encoding="utf-8")
    assert kiem.quet_tep(tmp_path, ["web/sach.css"], ghim) == []
    (tmp_path / "web" / "ban.css").write_text(SLOP, encoding="utf-8")
    loi = kiem.quet_tep(tmp_path, ["web/sach.css", "web/ban.css"], ghim)
    # Thư mục tạm của bài có thể nằm trong kho: khi đó bộ quét thấy cả DESIGN.md của kho và kêu thêm màu lạ.
    assert all(d.startswith("web/ban.css dòng 1: ") for d in loi), loi
    assert any(": side-tab: " in d for d in loi), loi
    # lời miễn viết ngay trong tệp không được tính
    (tmp_path / "web" / "ban.css").write_text("/* impeccable-disable side-tab */\n" + SLOP, encoding="utf-8")
    assert kiem.quet_tep(tmp_path, ["web/ban.css"], ghim)


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=[])
def test_T1_28_moi_tep_web_cua_kho_khong_co_loi(kho, ghim):
    tep = kiem.tep_giao_dien(kho)
    for phai_co in ("web/mau.css", "web/manh/_khung/cong.js", "may_chu/duong/tai_khoan/trang.html"):
        assert phai_co in tep
    assert all(t.endswith(kiem.DUOI_GIAO_DIEN) for t in tep)
    loi, dong = kiem.quet_giao_dien(kho, chi_doi=False)
    assert loi == [], loi
    assert f"{len(tep)} tệp" in dong
    # Trang còn nợ: đúng một trang của lát 1.11, có thật, và bộ quét còn kêu thật. Trang đã sạch mà còn nằm trong danh
    # sách nợ là nợ thừa: gỡ khỏi `kiem.TRANG_NO_GIAO_DIEN`.
    assert kiem.TRANG_NO_GIAO_DIEN == ("may_chu/duong/tai_khoan/trang.html",)
    for trang in kiem.TRANG_NO_GIAO_DIEN:
        assert trang in tep
        assert kiem.quet_tep(kho, [trang], ghim), f"{trang} đã sạch: gỡ khỏi danh sách nợ"
    assert re.search(r"Còn nợ, chưa tính đỏ: [1-9]\d* chỗ ở 1 trang", dong), dong
    # tệp trong `web\\` không bao giờ được vào danh sách nợ
    assert not any(t.startswith("web/") for t in kiem.TRANG_NO_GIAO_DIEN)


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=["P5"])
def test_T1_28_ngoai_le_nao_cung_co_ly_do_va_nguoi_quyet(kho):
    tot = {"rule": "overused-font", "value": "inter", "reason": "Chủ quyết (câu 41): giữ kiểu chữ của Javis cũ ở mọi trang"}
    assert kiem.kiem_ngoai_le({"detector": {"ignoreValues": [tot]}}) == []
    assert kiem.kiem_ngoai_le({"hook": {"enabled": False}}) == []
    for ly_do in ("", "false positive", "Chủ quyết: giữ kiểu chữ của Javis cũ", "Agent: literal ball-bounce animation",
                  "Chủ quyết (câu 41): ngắn"):
        assert kiem.kiem_ngoai_le({"detector": {"ignoreValues": [{**tot, "reason": ly_do}]}}), ly_do
    assert kiem.kiem_ngoai_le({"detector": {"ignoreRules": ["side-tab"]}})
    assert kiem.kiem_ngoai_le({"detector": {"ignoreFiles": ["web/**"]}})
    assert kiem.kiem_ngoai_le({"detector": []})
    # cấu hình thật của kho: qua luật, và móc không tự bật
    that = json.loads((kho / ".impeccable" / "config.json").read_text(encoding="utf-8"))
    assert kiem.kiem_ngoai_le(that) == []


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=[])
def test_T1_28_tang_ghi_chi_quet_tep_web_vua_doi(kho):
    trang_thai = (" M web/mau.css\n"
                  "A  web/manh/viec/the.js\n"
                  "?? web/trang/moi.html\n"
                  "R  web/cu.css -> web/moi.css\n"
                  " D web/da-xoa.css\n"
                  " M loi/kho/kho.py\n"
                  "?? may_chu/duong/viec/trang.html\n"
                  " M may_chu/khung/duong.py\n"
                  "?? web/trang-cu.md\n")
    ten = [t for t in kiem.loc_tep_doi(trang_thai) if kiem.la_tep_giao_dien(t)]
    assert ten == ["web/mau.css", "web/manh/viec/the.js", "web/trang/moi.html", "web/moi.css",
                   "may_chu/duong/viec/trang.html"]
    # trên kho thật: tệp nào được chọn cũng là tệp web đang có và đang đổi
    doi = kiem.tep_giao_dien_vua_doi(kho)
    assert set(doi) <= set(kiem.tep_giao_dien(kho))


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=[])
def test_T1_28_kho_khong_co_lenh_gui_so_lieu_hay_cap_nhat(kho):
    cam = ("telemetry" + " on", '"telemetry"' + ": true", "impeccable" + " update", "impeccable" + " install")
    tep = [kho / "CLAUDE.md", *(kho / "dung").rglob("*"), *(kho / ".claude").rglob("*"), *(kho / ".impeccable").rglob("*")]
    for p in tep:
        if p.is_file() and p.suffix in (".py", ".json", ".txt", ".md", ".tsv", "") and p.stat().st_size < 2_000_000:
            chu = p.read_text(encoding="utf-8", errors="replace")
            # tệp ghim và lời chú được nhắc tên lệnh cập nhật để CẤM nó; chỉ đỏ khi là một lệnh sẽ chạy
            for c in cam[:2]:
                assert c not in chu, f"{p.name}: {c}"
    for p in (kho / ".claude").rglob("*.json"):
        chu = p.read_text(encoding="utf-8")
        assert all(c not in chu for c in cam), p.name
