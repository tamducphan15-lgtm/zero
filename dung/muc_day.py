"""Móc của phiên con trong D:\\Zero: giữ mốc 60% và 70% bằng code, không cho tự nén.

Claude Code gọi tệp này theo `.claude\\settings.json`, đưa tin của móc qua luồng vào (JSON):
- `dem`  (PostToolUse): đếm một lần gọi công cụ; tới 60% thì nhắc ghi bàn giao.
- `khoa` (PreToolUse):  tới 70% thì chặn mọi công cụ, trừ ghi tệp `phieu\\ban-giao-N-M.md`.
- `nen`  (PreCompact):  luôn trả mã 2 để chặn nén, và đánh dấu phiên đã định nén (lát hỏng).

Mức đầy: dòng có `usage` cuối cùng trong tệp ghi phiên (`transcript_path`), cộng `input_tokens`,
`cache_read_input_tokens`, `cache_creation_input_tokens`, chia cho cửa sổ, rồi cộng 3% vì tệp ghi
chậm hơn phiên (báo cáo Thử sống 0.1, bước 7). Đọc không ra thì đếm số lần gọi công cụ, trần 30.
Thử sống 1.2b: lúc móc `khoa` chạy, dòng của chính lượt đó có thể chưa vào tệp ghi phiên, nên móc chờ
tới khi thấy mã của lời gọi (`tool_use_id`) trong tệp, tối đa `ZERO_CHO_GHI` giây, rồi mới đo.

Chạy bằng `python -I -S`, nên chỉ dùng thư viện có sẵn. Móc khoá và móc nén hỏng thì trả mã 2.
"""

import json
import os
import re
import sys
import tempfile
import time

KHO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Kế hoạch mục 4: phiên con bị nén ở quanh 365 nghìn token, mốc 60% là khoảng 220 nghìn.
CUA_SO_MAC_DINH = 365_000
THEM_VI_GHI_CHAM = 0.03
MOC_NHAC, MOC_KHOA = 0.60, 0.70
SAI_SO = 1e-9  # 0,57 cộng 0,03 trong máy có thể ra 0,5999...
TRAN_GOI, NHAC_GOI = 30, 26
O_DEM = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
CHO_GHI_MAC_DINH = 0.5  # giây chờ dòng của chính lời gọi vào tệp ghi phiên; thử sống 1.2b đo 15 tới 78 mili giây
DUOI_DOC = 4_000_000  # chỉ đọc 4 MB cuối của tệp ghi phiên, đủ để gặp dòng usage gần nhất


def cua_so(env) -> int:
    try:
        so = int(env.get("ZERO_CUA_SO", ""))
    except ValueError:
        so = 0
    return so if so > 0 else CUA_SO_MAC_DINH


def doc_muc_day(tep_ghi_phien, cua_so_model: int):
    """Trả mức đầy từ 0 trở lên, hoặc None khi không đọc ra."""
    try:
        with open(tep_ghi_phien, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - DUOI_DOC))
            dong_ds = f.read().split(b"\n")
    except (OSError, TypeError, ValueError):
        return None
    for dong in reversed(dong_ds):
        if b'"usage"' not in dong:
            continue
        try:
            d = json.loads(dong)
        except ValueError:
            continue  # dòng đang ghi dở, hoặc dòng bị cắt ở đầu khúc đọc
        if not isinstance(d, dict) or d.get("isSidechain"):
            continue  # agent con có ngữ cảnh riêng, không phải mức đầy của phiên
        tin = d.get("message")
        u = tin.get("usage") if isinstance(tin, dict) else d.get("usage")
        if not isinstance(u, dict) or not isinstance(u.get("input_tokens"), int):
            continue
        tong = sum(u.get(o) or 0 for o in O_DEM)
        return tong / cua_so_model + THEM_VI_GHI_CHAM
    return None


def cho_dong_cua_loi_goi(vao: dict, env) -> None:
    """Chờ tới khi tệp ghi phiên có mã của chính lời gọi này, để mức đầy đo được là của lượt đang gọi."""
    ma, tep = vao.get("tool_use_id"), vao.get("transcript_path")
    if not isinstance(ma, str) or not ma or not isinstance(tep, str) or not os.path.isfile(tep):
        return
    if vao.get("agent_id"):
        return  # lời gọi của agent con được ghi ở tệp khác, chờ ở tệp của phiên chính chỉ tốn giờ
    try:
        han = float(env.get("ZERO_CHO_GHI", ""))
    except ValueError:
        han = CHO_GHI_MAC_DINH
    kim, bat, thay = ma.encode("utf-8"), time.monotonic(), False
    while True:
        try:
            with open(tep, "rb") as f:
                f.seek(0, os.SEEK_END)
                f.seek(max(0, f.tell() - DUOI_DOC))
                thay = kim in f.read()
        except OSError:
            break
        if thay or time.monotonic() - bat >= han:
            break
        time.sleep(0.03)
    if env.get("ZERO_DO_CHO"):  # chỉ để đo lúc thử: mỗi lần chờ một dòng "mili giây, thấy hay không"
        with open(env["ZERO_DO_CHO"], "a", encoding="utf-8") as f:
            f.write(f"{(time.monotonic() - bat) * 1000:.0f} {int(thay)}\n")


def _tep_trang_thai(vao: dict, env) -> str:
    thu_muc = env.get("ZERO_MUC_DAY_THU_MUC") or os.path.join(tempfile.gettempdir(), "zero_muc_day")
    ma = re.sub(r"[^A-Za-z0-9_-]", "_", str(vao.get("session_id") or "khong-ro"))[:80]
    return os.path.join(thu_muc, ma + ".json")


def doc_trang_thai(vao: dict, env) -> dict:
    try:
        with open(_tep_trang_thai(vao, env), encoding="utf-8") as f:
            tt = json.load(f)
    except (OSError, ValueError):
        tt = {}
    dem = tt.get("dem") if isinstance(tt, dict) else None
    return {"dem": dem if isinstance(dem, int) else 0, "dinh_nen": bool(isinstance(tt, dict) and tt.get("dinh_nen"))}


def ghi_trang_thai(vao: dict, env, tt: dict) -> None:
    tep = _tep_trang_thai(vao, env)
    os.makedirs(os.path.dirname(tep), exist_ok=True)
    tam = f"{tep}.{os.getpid()}.tam"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump(tt, f)
    os.replace(tam, tep)


def la_ghi_ban_giao(vao: dict) -> bool:
    """Đúng khi lời gọi là Write hoặc Edit vào tệp phieu\\ban-giao-N-M.md (phiên nối: N-Mb) của kho này."""
    if vao.get("tool_name") not in ("Write", "Edit"):
        return False
    tham_so = vao.get("tool_input")
    duong = tham_so.get("file_path") if isinstance(tham_so, dict) else None
    if not isinstance(duong, str) or not duong.strip():
        return False
    if not os.path.isabs(duong):
        goc_chay = vao.get("cwd")
        duong = os.path.join(goc_chay if isinstance(goc_chay, str) and goc_chay else KHO, duong)
    thu_muc, ten = os.path.split(os.path.normcase(os.path.abspath(duong)))
    cho_phep = os.path.normcase(os.path.join(KHO, "phieu"))
    return thu_muc == cho_phep and re.fullmatch(r"ban-giao-\d+-\d+[a-z]?\.md", ten) is not None


def tinh(vao: dict, env) -> tuple:
    """Trả (mức đầy hoặc None, trạng thái, lý do nhắc, lý do khoá). Lý do rỗng là chưa tới."""
    muc = doc_muc_day(vao.get("transcript_path"), cua_so(env))
    tt = doc_trang_thai(vao, env)
    nhac = khoa = ""
    if tt["dinh_nen"]:
        khoa = "phiên đã định tự nén, lát này tính là hỏng"
    elif muc is None:
        if tt["dem"] >= TRAN_GOI:
            khoa = f"không đọc được mức đầy và đã gọi công cụ {tt['dem']} lần (trần {TRAN_GOI})"
        elif tt["dem"] >= NHAC_GOI:
            nhac = f"không đọc được mức đầy và đã gọi công cụ {tt['dem']} lần, trần là {TRAN_GOI}"
    elif muc >= MOC_KHOA - SAI_SO:
        khoa = f"phiên đã đầy {muc:.0%}, quá mốc 70%"
    elif muc >= MOC_NHAC - SAI_SO:
        nhac = f"phiên đã đầy {muc:.0%}, quá mốc 60%"
    return muc, tt, nhac or khoa, khoa


def xu_ly(lenh: str, vao, env) -> tuple:
    """Trả (mã thoát, chữ ra luồng ra, chữ ra luồng lỗi)."""
    if not isinstance(vao, dict):
        raise ValueError("tin của móc không phải một đối tượng JSON")
    if lenh == "nen":
        tt = doc_trang_thai(vao, env)
        tt["dinh_nen"] = True
        try:
            ghi_trang_thai(vao, env, tt)
        except OSError:
            pass  # không ghi được dấu thì vẫn chặn nén
        return 2, "", ("Zero: không được nén phiên. Ghi bàn giao vào phieu\\ban-giao-<lát>.md rồi dừng; "
                       "phiên mới làm tiếp từ bàn giao.\n")
    if lenh == "dem":
        tt = doc_trang_thai(vao, env)
        tt["dem"] += 1
        ghi_trang_thai(vao, env, tt)
        _, _, nhac, _ = tinh(vao, env)
        if not nhac:
            return 0, "", ""
        loi_nhac = (f"Zero: {nhac}. Ghi bàn giao vào phieu\\ban-giao-<lát>.md theo mục 11 của phiếu rồi dừng. "
                    "Tới 70% thì mọi công cụ bị khoá, chỉ còn ghi được tệp bàn giao.")
        return 0, json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                     "additionalContext": loi_nhac}}, ensure_ascii=False), ""
    if lenh == "khoa":
        cho_dong_cua_loi_goi(vao, env)
        _, _, _, khoa = tinh(vao, env)
        if not khoa or la_ghi_ban_giao(vao):
            return 0, "", ""
        return 2, "", (f"Zero: {khoa}. Công cụ đã khoá. Chỉ còn ghi được tệp bàn giao "
                       "phieu\\ban-giao-<lát>.md (Write hoặc Edit). Ghi bàn giao rồi dừng.\n")
    raise ValueError(f"lệnh lạ: {lenh}")


def main(argv) -> int:
    lenh = argv[1] if len(argv) > 1 else ""
    try:
        tho = sys.stdin.buffer.read().decode("utf-8-sig")
        ma, ra, loi = xu_ly(lenh, json.loads(tho) if tho.strip() or lenh != "nen" else {}, os.environ)
    except Exception as e:  # móc đếm hỏng thì không cản phiên; móc khoá, móc nén hỏng thì chặn
        ma, ra, loi = (0, "", "") if lenh == "dem" else (2, "", f"Zero: móc {lenh or 'không tên'} hỏng ({e}).\n")
    if ra:
        sys.stdout.buffer.write(ra.encode("utf-8"))
    if loi:
        sys.stderr.buffer.write(loi.encode("utf-8"))
    return ma


if __name__ == "__main__":
    sys.exit(main(sys.argv))
