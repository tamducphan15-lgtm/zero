"""T1.13: móc của phiên con. 60% nhắc ghi bàn giao, 70% chỉ còn ghi tệp bàn giao, không cho tự nén."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from dung import muc_day
from dung.phu import bai

KHO = Path(__file__).resolve().parents[3]
MOC = KHO / "dung" / "muc_day.py"
N13 = dict(lat="1.2", ma=[], cau=[90], nguyen_ly=["P3", "F15"])


class PhienGia:
    """Một phiên giả: tệp ghi phiên có dòng usage, và tin mà Claude Code đưa cho móc."""

    def __init__(self, tam: Path):
        self.tep = tam / "phien.jsonl"
        self.env = {"ZERO_CUA_SO": "1000", "ZERO_MUC_DAY_THU_MUC": str(tam / "trang_thai")}

    def day(self, phan_tram: float) -> "PhienGia":
        """Ghi một dòng usage sao cho ba ô cộng lại bằng phan_tram của cửa sổ 1000."""
        tong = round(phan_tram * 10)
        u = {"input_tokens": 7, "cache_read_input_tokens": tong - 10, "cache_creation_input_tokens": 3,
             "output_tokens": 999}
        with open(self.tep, "a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "usage": u}}) + "\n")
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "kết quả"}}) + "\n")
        return self

    def tin(self, cong_cu="Bash", **tham_so) -> dict:
        return {"session_id": "phien-gia", "transcript_path": str(self.tep), "cwd": str(KHO),
                "tool_name": cong_cu, "tool_input": tham_so}

    def goi(self, lenh: str, cong_cu="Bash", **tham_so):
        return muc_day.xu_ly(lenh, self.tin(cong_cu, **tham_so), self.env)


@pytest.fixture
def phien(tmp_path):
    return PhienGia(tmp_path)


@bai("T1.13", **N13)
def test_doc_muc_day_tu_dong_usage_cuoi_cong_3_phan_tram(phien):
    phien.day(20).day(40)
    with open(phien.tep, "a", encoding="utf-8") as f:
        f.write(json.dumps({"isSidechain": True, "message": {"usage": {"input_tokens": 900}}}) + "\n")
        f.write('{"type": "assistant", "message": {"usage": {"input_tok')  # dòng đang ghi dở
    assert muc_day.doc_muc_day(str(phien.tep), 1000) == pytest.approx(0.43)
    assert muc_day.doc_muc_day(str(phien.tep.with_name("khong-co.jsonl")), 1000) is None
    assert muc_day.doc_muc_day(None, 1000) is None


@bai("T1.13", **N13)
def test_duoi_60_khong_nhac_khong_khoa(phien):
    phien.day(50)
    assert phien.goi("dem") == (0, "", "")
    assert phien.goi("khoa") == (0, "", "")


@bai("T1.13", **N13)
def test_day_60_bi_nhac_ghi_ban_giao_nhung_chua_khoa(phien):
    phien.day(57)  # 57% đọc được, cộng 3% vì tệp ghi chậm hơn phiên
    ma, ra, _ = phien.goi("dem")
    nhac = json.loads(ra)["hookSpecificOutput"]
    assert ma == 0 and nhac["hookEventName"] == "PostToolUse"
    assert "60%" in nhac["additionalContext"] and "ban-giao" in nhac["additionalContext"]
    assert phien.goi("khoa", "Bash", command="dir") == (0, "", "")


@bai("T1.13", **N13)
def test_day_70_chi_con_ghi_duoc_tep_ban_giao(phien):
    phien.day(67)
    ban_giao = str(KHO / "phieu" / "ban-giao-1-2.md")
    for cong_cu, tham_so in (("Bash", {"command": "dir"}), ("Read", {"file_path": ban_giao}),
                             ("Write", {"file_path": str(KHO / "dung" / "gac.py")}),
                             ("Write", {"file_path": str(KHO / "phieu" / ".." / "dung" / "ban-giao-1-2.md")}),
                             ("Edit", {"file_path": str(KHO / "phieu" / "so-tien-do.md")}),
                             ("Write", {}), ("Task", {"prompt": "ghi bàn giao hộ"})):
        ma, ra, loi = phien.goi("khoa", cong_cu, **tham_so)
        assert ma == 2 and ra == "" and "bàn giao" in loi, (cong_cu, tham_so)
    assert phien.goi("khoa", "Write", file_path=ban_giao, content="x") == (0, "", "")
    assert phien.goi("khoa", "Edit", file_path="phieu\\ban-giao-1-2.md") == (0, "", "")


@bai("T1.13", **N13)
def test_khong_cho_tu_nen_va_sau_do_khoa(phien):
    phien.day(30)
    ma, ra, loi = muc_day.xu_ly("nen", {"session_id": "phien-gia", "transcript_path": str(phien.tep),
                                        "trigger": "auto"}, phien.env)
    assert ma == 2 and "nén" in loi
    assert phien.goi("khoa")[0] == 2  # phiên đã định nén: lát hỏng, chỉ còn ghi bàn giao
    assert phien.goi("khoa", "Write", file_path=str(KHO / "phieu" / "ban-giao-1-2.md"))[0] == 0


@bai("T1.13", **N13)
def test_doc_khong_ra_muc_day_thi_dem_cong_cu_tran_30(phien):
    for lan in range(1, 26):
        assert phien.goi("dem") == (0, "", ""), lan
        assert phien.goi("khoa")[0] == 0
    for lan in range(26, 30):
        ma, ra, _ = phien.goi("dem")
        assert ma == 0 and "bàn giao" in json.loads(ra)["hookSpecificOutput"]["additionalContext"], lan
        assert phien.goi("khoa")[0] == 0
    phien.goi("dem")  # lần gọi thứ 30
    ma, _, loi = phien.goi("khoa")
    assert ma == 2 and "30" in loi
    phien.day(10)  # đọc lại được mức đầy thì theo mức đầy
    assert phien.goi("khoa")[0] == 0


@bai("T1.13", **N13)
def test_moc_chay_that_bang_dong_lenh_va_hong_thi_khoa(phien, tmp_path):
    phien.day(67)

    def chay(lenh: str, vao: str):
        return subprocess.run([sys.executable, "-I", "-S", str(MOC), lenh], input=vao.encode("utf-8"),
                              capture_output=True, env={**phien.env, "SYSTEMROOT": "C:\\Windows"}, timeout=20)

    kq = chay("khoa", json.dumps(phien.tin("Bash", command="dir")))
    assert kq.returncode == 2 and "bàn giao" in kq.stderr.decode("utf-8")
    assert chay("khoa", json.dumps(phien.tin("Write", file_path=str(KHO / "phieu/ban-giao-1-2.md")))).returncode == 0
    assert chay("khoa", "không phải JSON").returncode == 2  # móc khoá hỏng thì chặn, không cho lọt
    assert chay("nen", "").returncode == 2
    assert chay("dem", "không phải JSON").returncode == 0  # móc đếm hỏng thì không cản phiên
    assert chay("la", "{}").returncode == 2


@bai("T1.13", **N13)
def test_cai_dat_moc_va_chi_dan_ngan_cua_du_an():
    cd = json.loads((KHO / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert cd["env"]["DISABLE_AUTO_COMPACT"] == "1"
    lenh = {}
    for su_kien in ("PostToolUse", "PreToolUse", "PreCompact"):
        (nhom,) = cd["hooks"][su_kien]
        (moc,) = nhom["hooks"]
        # Thử sống 1.2b: bản 2.1.346 thay ${CLAUDE_PROJECT_DIR} trong args, bản chép của kho dùng móc của chính nó.
        assert moc["type"] == "command" and moc["command"] == "python.exe" and MOC.is_file()
        assert moc["args"][-2] == "${CLAUDE_PROJECT_DIR}\\dung\\muc_day.py"
        assert moc["args"][:2] == ["-I", "-S"] and moc["timeout"] <= 10
        lenh[su_kien] = (moc["args"][-1], moc.get("onFailure"), nhom.get("matcher"))
    assert lenh == {"PostToolUse": ("dem", None, "*"), "PreToolUse": ("khoa", "block", "*"),
                    "PreCompact": ("nen", "block", None)}
    chi_dan = (KHO / "CLAUDE.md").read_text(encoding="utf-8")
    assert len(chi_dan.splitlines()) < 60 and "\u2014" not in chi_dan
    for chu in ("một phiếu", "phieu", "goc-ky-thuat.md", "kiem.py ghi", "kiem.py lat", "60%", "70%", "ban-giao"):
        assert chu in chi_dan, chu


# ---------- 1.2b: điều thấy khi thử với Claude Code thật ----------


@bai("T1.13", **N13)
def test_khoa_cho_dong_cua_chinh_loi_goi_roi_moi_do(phien):
    """Lúc móc PreToolUse chạy, dòng usage của chính lượt đó có thể chưa kịp vào tệp ghi phiên (ca day-70)."""
    import threading
    import time

    phien.day(50)
    tin = {**phien.tin("Bash", command="dir"), "tool_use_id": "toolu_cho_1"}
    bat = time.perf_counter()
    assert muc_day.xu_ly("khoa", tin, {**phien.env, "ZERO_CHO_GHI": "0.2"})[0] == 0  # dòng không tới: theo dòng cuối
    assert 0.15 < time.perf_counter() - bat < 2
    bat = time.perf_counter()  # lời gọi của agent con nằm ở tệp ghi khác: không chờ
    assert muc_day.xu_ly("khoa", {**tin, "agent_id": "agent-con"}, {**phien.env, "ZERO_CHO_GHI": "3"})[0] == 0
    assert time.perf_counter() - bat < 1

    def ghi_cham():
        time.sleep(0.2)
        u = {"input_tokens": 680, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
        with open(phien.tep, "a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "usage": u, "content": [
                {"type": "tool_use", "id": "toolu_cho_1", "name": "Bash", "input": {}}]}}) + "\n")

    luong = threading.Thread(target=ghi_cham)
    luong.start()
    ma, _, loi = muc_day.xu_ly("khoa", tin, {**phien.env, "ZERO_CHO_GHI": "3"})
    luong.join()
    assert ma == 2 and "70%" in loi
    bat = time.perf_counter()
    assert phien.goi("khoa")[0] == 2 and time.perf_counter() - bat < 0.15  # tin không có mã lời gọi: không chờ


@bai("T1.13", **N13)
def test_day_70_ghi_duoc_ban_giao_cua_phien_noi(phien):
    phien.day(67)
    assert phien.goi("khoa", "Write", file_path=str(KHO / "phieu" / "ban-giao-1-2b.md"))[0] == 0
    assert phien.goi("khoa", "Write", file_path=str(KHO / "phieu" / "ban-giao-1-2bc.md"))[0] == 2
