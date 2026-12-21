"""T1.28: PRODUCT.md, DESIGN.md và bảng biến `web\\mau.css` khớp nhau, và ghi đủ ba điều anh dặn giữ (câu 13, 41, 79, 135)."""

import json
import re

import pytest

from dung.phu import bai

MUC_PRODUCT = ("Platform", "Users", "Product Purpose", "Positioning", "Operating Context", "Capabilities and Constraints",
               "Brand Commitments", "Evidence on Hand", "Product Principles", "Accessibility & Inclusion")
MUC_DESIGN = ("Overview", "Colors", "Typography", "Layout", "Elevation & Depth", "Shapes", "Components", "Do's and Don'ts")
TRANG_CU = ("home", "chat", "settings", "workspace", "teams", "skills", "chatbots", "conversations", "files", "terminal",
            "coding", "tasks", "webhooks", "learn", "models", "channels", "mcp", "plugins", "packs", "logs", "account",
            "usage", "logins", "pet", "share", "office")


def _doc(kho, ten):
    return (kho / ten).read_text(encoding="utf-8")


def _muc(chu: str) -> list[str]:
    return re.findall(r"(?m)^## (.+?)\s*$", chu)


def _bien_css(css: str, khoi: str) -> dict[str, str]:
    """Biến khai trong một khối `:root` của bảng màu: tên sang giá trị (đã gộp khoảng trắng)."""
    than = css.split(khoi + " {", 1)[1].split("\n}", 1)[0]
    than = re.sub(r"/\*.*?\*/", "", than, flags=re.S)
    return {m.group(1): " ".join(m.group(2).split()) for m in re.finditer(r"(--[a-z0-9-]+):\s*([^;]+);", than)}


def _dau_trang(chu: str) -> dict[str, dict[str, str]]:
    """Phần đầu trang YAML của DESIGN.md, đọc đủ dùng: nhóm sang (tên sang giá trị) cho các dòng một cấp."""
    dau = chu.split("---\n", 2)[1]
    nhom: dict[str, dict[str, str]] = {}
    ten = None
    for dong in dau.splitlines():
        if re.fullmatch(r"[a-z]+:", dong):
            ten = dong[:-1]
            nhom[ten] = {}
        elif ten and (m := re.fullmatch(r'  ([a-z0-9-]+): "?(.+?)"?', dong)):
            nhom[ten][m.group(1)] = m.group(2)
    return nhom


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=["P5"])
def test_T1_28_product_md_dung_khuon_va_ghi_so_cau(kho):
    chu = _doc(kho, "PRODUCT.md")
    assert "<!-- impeccable:product-schema 1 -->" in chu
    assert re.search(r"## Platform\n\nweb\n", chu)
    muc = _muc(chu)
    assert [m for m in muc if m in MUC_PRODUCT] == list(MUC_PRODUCT)
    assert "## Stack" not in chu  # kho đã có code: khuôn bảo bỏ mục này
    # điều nào cũng dẫn về câu trả lời; điều chưa có thì nói rõ là chưa quyết
    so_cau = {int(s) for s in re.findall(r"câu (\d+)", chu)}
    assert {1, 2, 13, 41, 160, 262, 263, 266, 267, 279, 281, 283} <= so_cau
    phong_van = _doc(kho, "goc/phong-van.md")
    co_that = {int(s) for s in re.findall(r"(?m)^(\d+)\. ", phong_van)}
    assert so_cau <= co_that, sorted(so_cau - co_that)
    assert "chưa quyết" in chu
    for dong in chu.splitlines():  # mỗi gạch đầu dòng nêu một điều thì phải có số câu hoặc ghi chưa quyết
        if dong.startswith("- "):
            assert re.search(r"câu \d+|chưa quyết", dong), dong


@bai("T1.28", lat="1.12", ma=[], cau=[100], nguyen_ly=[])
def test_T1_28_tai_lieu_khong_co_gach_dai_va_ma_bai(kho):
    for ten in ("PRODUCT.md", "DESIGN.md", "web/trang-cu.md", "web/mau.css"):
        chu = _doc(kho, ten)
        assert "\u2014" not in chu and "\u2013" not in chu, ten


@bai("T1.28", lat="1.12", ma=[], cau=[41], nguyen_ly=["P5"])
def test_T1_28_design_md_ghi_lai_dung_bang_bien_cua_giao_dien_cu(kho):
    chu = _doc(kho, "DESIGN.md")
    assert chu.startswith("---\n")
    assert _muc(chu) == list(MUC_DESIGN)
    css = _doc(kho, "web/mau.css")
    toi, sang = _bien_css(css, ":root"), _bien_css(css, ':root[data-theme="light"]')
    dau = _dau_trang(chu)
    assert len(dau["colors"]) >= 20
    for ten, gia_tri in dau["colors"].items():  # màu trong DESIGN.md là màu trong bảng biến, không màu nào tự chọn
        if ten.endswith("-light"):
            assert sang.get("--" + ten[:-6]) == gia_tri, ten
        else:
            assert toi.get("--" + ten) == gia_tri, ten
    for ten, gia_tri in dau["rounded"].items():
        assert toi.get("--radius-" + ten) == gia_tri, ten
    for ten, gia_tri in dau["spacing"].items():
        assert toi.get("--space-" + ten) == gia_tri, ten
    assert "'Be Vietnam Pro'" in toi["--font"] and "Be Vietnam Pro" in chu
    # hai tông đều đủ: biến màu nào đổi theo tông ở bảng tối thì bảng sáng cũng có
    thieu = [b for b in toi if b in ("--bg", "--bg2", "--bg3", "--border", "--text", "--text2", "--text3", "--accent",
                                     "--accent2", "--green", "--red", "--yellow", "--field-bg", "--scrim") and b not in sang]
    assert thieu == []
    # bản phụ cho công cụ: cùng tên, cùng lời
    phu = json.loads(_doc(kho, ".impeccable/design.json"))
    assert phu["schemaVersion"] == 2 and phu["narrative"]["northStar"] in chu
    assert set(phu["extensions"]["colorMeta"]) <= set(dau["colors"])


@bai("T1.28", lat="1.12", ma=[], cau=[41], nguyen_ly=[])
def test_T1_28_giu_bo_cuc_javis_cu_va_du_cac_trang(kho):
    css = _bien_css(_doc(kho, "web/mau.css"), ":root")
    assert (css["--rail-w"], css["--rail-w-collapsed"], css["--topbar-h"], css["--ctl-h"]) == ("160px", "60px", "52px", "40px")
    thiet_ke = _doc(kho, "DESIGN.md")
    assert "câu 41" in thiet_ke and "160px" in thiet_ke and "52px" in thiet_ke
    trang = _doc(kho, "web/trang-cu.md")
    assert "7abbf0f58" in trang
    ma_trang = re.findall(r"(?m)^\| `([a-z]+)` \|", trang)
    assert sorted(ma_trang) == sorted(TRANG_CU)
    assert f"{len(TRANG_CU)} trang" in trang
    for nhom in ("bo_nao", "nang_luc", "viec", "ket_noi", "he_thong"):
        assert f"`{nhom}`" in trang
    assert "câu 41" in _doc(kho, "PRODUCT.md")


@bai("T1.28", lat="1.12", ma=[], cau=[13], nguyen_ly=[])
def test_T1_28_dien_thoai_ngang_may_tinh(kho):
    thiet_ke = _doc(kho, "DESIGN.md")
    bo_cuc = thiet_ke.split("## Layout", 1)[1].split("\n## ", 1)[0]
    assert "câu 13" in bo_cuc and "860px" in bo_cuc and "600px" in bo_cuc
    assert "16px" in thiet_ke.split("## Typography", 1)[1].split("\n## ", 1)[0]
    san_pham = _doc(kho, "PRODUCT.md")
    assert "câu 13" in san_pham and "điện thoại" in san_pham


@bai("T1.28", lat="1.12", ma=[], cau=[79, 135], nguyen_ly=[])
def test_T1_28_giu_do_thi_galaxy_va_cac_mon_nho(kho):
    css = _doc(kho, "web/mau.css")
    toi, sang = _bien_css(css, ":root"), _bien_css(css, ':root[data-theme="light"]')
    for b in ("--brain-bg", "--brain-vignette", "--brain-glass", "--brain-ink", "--brain-ink-hot", "--brain-halo"):
        assert b in toi, b
    assert "--brain-ink" in sang
    thiet_ke = _doc(kho, "DESIGN.md")
    assert "galaxy" in thiet_ke and "câu 79" in thiet_ke and "câu 135" in thiet_ke
    san_pham = _doc(kho, "PRODUCT.md")
    for mon in ("chuỗi ngày", "huy hiệu", "lời chúc", "galaxy"):
        assert mon in san_pham, mon
    assert "câu 135" in san_pham and "câu 79" in san_pham


@bai("T1.28", lat="1.12", ma=[], cau=[13, 41, 79, 135], nguyen_ly=["P5"])
def test_T1_28_ba_dieu_giu_ghi_san_cho_bo_quet(kho):
    """Ba điều giữ nằm ở một mục riêng của DESIGN.md, để ngoại lệ của bộ quét sau này dẫn về đúng câu."""
    thiet_ke = _doc(kho, "DESIGN.md")
    muc = thiet_ke.split("### Ba điều giữ", 1)[1].split("\n## ", 1)[0]
    for cau in ("câu 41", "câu 13", "câu 79", "câu 135"):
        assert cau in muc
    assert "ignore-value" in muc and "Chủ quyết (câu" in muc
