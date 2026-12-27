"""Chuyên gia của một bộ não: tên, vai, mức suy luận riêng. Lượt nào có `chuyen_gia` thì lời dẫn thêm vai của người đó, còn cách làm, bài học, ứng dụng vẫn như của Zero.

Quản lý (người lập bộ não, và Chủ) tạo, sửa. Thành viên thì dùng, và gửi đề xuất cho Quản lý duyệt."""
import asyncio
import base64
import hashlib
import json
import re
from datetime import datetime, timedelta

import mcp.types as mt
from fastapi import APIRouter, Body, Depends
from fastapi.responses import Response

from .. import bao, hoc, kho, lich, luot, nguoi, nhat_ky, tai_lieu, theo_lich
from ..duong import ai, bo, can
from ..loi import Loi
from . import tri_nho

# muc: mức suy luận riêng, trống là theo bộ não. nhan: các nhãn, JSON. bo: 1 là ở thùng rác. cho: mã người đề xuất khi còn đợi Quản lý duyệt.
# rieng_tep: tài liệu của một chuyên gia hay một phòng Team, xem tai_lieu.py. rieng_doan: các đoạn chữ đã đọc sẵn của từng tệp.
# phong_nguoi: ai được vào phòng Team nào. phong_con: phiên riêng làm phần việc của phòng nào. Hai bảng này để ở đây vì hội thoại, trí nhớ, bài học cùng cần, dù mảng team có hay không.
# cg_ban.kieu: cu (bản trước của một lần sửa) | de_nghi (bản sửa đang đợi)
BANG = ["""CREATE TABLE chuyen_gia(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, mo_ta TEXT NOT NULL DEFAULT '', vai TEXT NOT NULL DEFAULT '', muc TEXT NOT NULL DEFAULT '',
    anh TEXT NOT NULL DEFAULT '', nhan TEXT NOT NULL DEFAULT '[]', bo INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL)""", """
    ALTER TABLE chuyen_gia ADD COLUMN ghim INTEGER NOT NULL DEFAULT 0;
    ALTER TABLE chuyen_gia ADD COLUMN bo_luc TEXT NOT NULL DEFAULT '';
    ALTER TABLE chuyen_gia ADD COLUMN cho TEXT NOT NULL DEFAULT '';
    CREATE TABLE cg_ban(ma TEXT PRIMARY KEY, chuyen_gia TEXT NOT NULL, kieu TEXT NOT NULL, ban TEXT NOT NULL, nguoi TEXT NOT NULL, vi_sao TEXT NOT NULL DEFAULT '', luc TEXT NOT NULL);
    CREATE INDEX cg_ban_theo_ai ON cg_ban(chuyen_gia)""", """
    CREATE TABLE rieng_tep(chu TEXT NOT NULL, duong TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(chu, duong));
    CREATE TABLE phong_nguoi(phong TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, PRIMARY KEY(phong, nguoi));
    CREATE TABLE rieng_doan(duong TEXT PRIMARY KEY, moc TEXT NOT NULL, doan TEXT NOT NULL)""",
    "CREATE TABLE phong_con(con TEXT PRIMARY KEY, phong TEXT NOT NULL)"]
SOAN = ("ten", "mo_ta", "vai", "muc", "nhan")  # phần người viết được, đi theo mỗi bản và tệp xuất
MUC = ("", "low", "medium", "high", "xhigh", "max")
GIU_RAC, GIU_BAN, TRAN_VAI, TRAN_ANH = 30, 20, 30_000, 300_000


# ---------- sổ ----------
def lay(bo_nao: str, ma: str) -> dict | None:
    return ma and kho.mot(bo_nao, "SELECT * FROM chuyen_gia WHERE ma=?", ma) or None


def tim(bo_nao: str, ten: str, trong: list[dict] | None = None) -> dict | None:
    """Theo mã hay theo tên, không kể dấu và hoa thường."""
    return next((c for c in (danh_sach(bo_nao) if trong is None else trong) if ten == c["ma"] or kho.bo_dau(ten.strip()) == kho.bo_dau(c["ten"])), None)


def danh_sach(bo_nao: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM chuyen_gia WHERE bo=0 AND cho='' ORDER BY rowid")


def them(bo_nao: str, ten: str, mo_ta: str = "", vai: str = "", **cot) -> str:
    ma = kho.ma_moi()
    kho.them(bo_nao, "chuyen_gia", ma=ma, ten=ten, mo_ta=mo_ta, vai=vai, luc=kho.bay_gio(), **cot)
    return ma


def ten(bo_nao: str, ma: str) -> str:
    return (lay(bo_nao, ma) or {"ten": ""})["ten"]


def gon(bo_nao: str, ma: str) -> dict | None:
    """Đủ để trang vẽ tên và ảnh. `anh` là dấu của ảnh, tải ở /api/chuyen-gia/<mã>/anh."""
    c = lay(bo_nao, ma)
    return c and {"ma": ma, "ten": c["ten"], "anh": c["anh"] and hashlib.md5(c["anh"].encode()).hexdigest()[:8]}


def ai_lam(bo_nao: str, hoi_thoai: str, tin: str) -> str:
    """Ai trả lời tin này: người được gọi tên trong câu, không thì chuyên gia của cuộc. Trống là Zero."""
    h = kho.mot(bo_nao, "SELECT ifnull((SELECT vet ->> '$.ai' FROM tin WHERE ma=?), chuyen_gia) ai FROM hoi_thoai WHERE ma=?", tin, hoi_thoai)
    return h["ai"] if h else ""


def voi(bo_nao: str, hoi_thoai: str) -> str:
    h = kho.mot(bo_nao, "SELECT chuyen_gia FROM hoi_thoai WHERE ma=? AND loai<>'team'", hoi_thoai)
    return h["chuyen_gia"] if h else ""


def phong(bo_nao: str, hoi_thoai: str) -> tuple[str, bool]:
    """Phòng Team của cuộc này, hay của phần việc mà phòng đã giao, và phòng đó có từ hai người trở lên không."""
    p = hoi_thoai and kho.mot(bo_nao, "SELECT phong, count(*) n FROM phong_nguoi WHERE phong=ifnull((SELECT phong FROM phong_con WHERE con=?), ?)", hoi_thoai, hoi_thoai)
    return (p["phong"], p["n"] > 1) if p and p["phong"] else ("", False)


def goi_ten(chu: str, ds: list[dict]) -> list[tuple[int, dict]]:
    """Các chuyên gia được gọi bằng @tên trong câu, kèm chỗ gọi. Không kể dấu, hoa thường, khoảng trắng; hai tên cùng khớp thì lấy tên dài hơn."""
    chu, ra = kho.bo_dau(chu), []
    for m in re.finditer("@", chu):
        for c in sorted(ds, key=lambda c: -len(c["ten"])):
            if re.match(r"[\s_]*".join(map(re.escape, kho.bo_dau(c["ten"]).split())) + r"(?![0-9a-z])", chu[m.end():]):
                ra.append((m.start(), c))
                break
    return ra


def goi_dau(bo_nao: str, chu: str) -> str:
    """Mã chuyên gia được gọi ở đầu câu, trống là không gọi ai."""
    chu = chu.lstrip()
    goi_ = goi_ten(chu, danh_sach(bo_nao)) if chu.startswith("@") else []
    return goi_[0][1]["ma"] if goi_ and goi_[0][0] == 0 else ""


def loi_vai(c: dict | None, nguoi_: str) -> str:
    return (f"\n## Vai của bạn\nTrong lượt này bạn là {c['ten']}, chuyên gia của {nguoi_}, và tự giới thiệu bằng tên đó. {c['mo_ta']}\n{c['vai']}\nCần người khác xem lại bài của mình thì nhờ một chuyên gia khác góp ý. "
            "Góp ý là ý kiến: đối chiếu với dữ liệu rồi tự quyết, chỗ nào không theo thì nói vì sao, đừng sửa chỉ vì bị chê.\n") if c else ""


def loi_rieng(l) -> str:
    """Tài liệu, trí nhớ riêng của chuyên gia đang trả lời và của phòng: tên thì luôn có, nội dung khớp thì đi kèm câu hỏi."""
    from . import du_an, team
    ds = ", ".join(filter(None, (tai_lieu.ke(l.bo_nao, x) for x in l.rieng)))
    return (f"\nTài liệu riêng của bạn: {ds}. Đoạn khớp câu hỏi đã được tìm sẵn và đặt trước câu; chưa đủ thì mở tệp ra đọc. Tài liệu nói khác điều bạn nghĩ thì theo tài liệu.\n" if ds else "") + tri_nho.loi_rieng(l) + (du_an.loi(l) or team.loi_phong(l) if l.phong else "")


def tai_lieu_khop(l, cau: str) -> str:
    from . import du_an
    return "".join(tai_lieu.kem(l.bo_nao, x, ("dự án này" if du_an.cua(l.bo_nao, x) else "phòng này") if x == l.phong else l.vai["ten"], cau) for x in l.rieng)


def kem_cau(l) -> str:
    return tai_lieu_khop(l, l.hoi["chu"])


def la_quan_ly(bo_nao: str, n: dict) -> bool:
    return bool(n["la_chu"] or kho.mot("", "SELECT 1 FROM vai WHERE nguoi=? AND bo_nao=? AND vai='quan_ly'", n["ma"], bo_nao))


def _chuan(bo_nao: str, d: dict, ma: str = "") -> dict:
    """Phần soạn được, đã soát. `ma`: người đang sửa, để không tự trùng tên với mình."""
    if la := next((k for k in ("ten", "mo_ta", "vai", "muc") if not isinstance(d.get(k, ""), str)), None):
        raise Loi(f"Trường {la} phải là chữ.")
    c = {k: d.get(k, "").strip() for k in ("ten", "mo_ta", "vai", "muc")}
    c["ten"] = re.sub(r"[@\s]+", " ", c["ten"]).strip()[:60]
    if not c["ten"]:
        raise Loi("Chuyên gia chưa có tên.")
    if not c["vai"]:
        raise Loi("Chưa viết cách làm việc.", "Vài câu là đủ: làm gì trước, luôn giữ điều gì, không làm gì.")
    if len(c["vai"]) > TRAN_VAI:
        raise Loi(f"Cách làm việc dài quá {TRAN_VAI:,} chữ.".replace(",", "."), "Phần tài liệu để thành tệp, rồi thêm vào tài liệu riêng của chuyên gia.")
    if c["muc"] not in MUC:
        raise Loi("Không có mức suy luận này.")
    if (cu := tim(bo_nao, c["ten"])) and cu["ma"] != ma:
        raise Loi(f"Đã có chuyên gia {cu['ten']}.", "Đặt tên khác để lúc gọi không nhầm người.", 409)
    nhan = d.get("nhan") or []
    c["nhan"] = json.dumps(list(dict.fromkeys(str(x).strip()[:30] for x in nhan if str(x).strip()))[:8] if isinstance(nhan, list) else [], ensure_ascii=False)
    return c | {"mo_ta": c["mo_ta"][:300]}


def _chuan_anh(anh: str) -> str:
    if anh and (len(anh) > TRAN_ANH or not re.fullmatch(r"data:image/(webp|png|jpeg);base64,[A-Za-z0-9+/=]+", anh)):
        raise Loi("Ảnh này không dùng được.", "Chọn ảnh khác, trang tự thu nhỏ rồi mới gửi.")
    return anh


def ban_cua(c: dict) -> dict:
    return {k: c[k] for k in SOAN}


def luu_ban(bo_nao: str, ma: str, moi: dict, nguoi_: str, vi_sao: str = "") -> None:
    """Sửa một chuyên gia, bản đang dùng vào lịch sử. `moi` là phần soạn được, đã qua `_chuan`."""
    cu = ban_cua(lay(bo_nao, ma))
    if cu != moi:
        kho.them(bo_nao, "cg_ban", ma=kho.ma_moi(), chuyen_gia=ma, kieu="cu", ban=json.dumps(cu, ensure_ascii=False), nguoi=nguoi_, vi_sao=vi_sao, luc=kho.bay_gio())
        kho.ghi(bo_nao, "DELETE FROM cg_ban WHERE chuyen_gia=? AND kieu='cu' AND rowid NOT IN (SELECT rowid FROM cg_ban WHERE chuyen_gia=? AND kieu='cu' ORDER BY rowid DESC LIMIT ?)", ma, ma, GIU_BAN)
        kho.sua(bo_nao, "chuyen_gia", ma, **moi)
        nhat_ky.ghi(bo_nao, "Sửa chuyên gia", moi["ten"])


def _ra(c: dict) -> dict:
    return {**{k: c[k] for k in ("ma", "ten", "mo_ta", "vai", "muc", "luc", "bo_luc", "cho")}, "nhan": json.loads(c["nhan"]), "ghim": bool(c["ghim"]), "anh": c["anh"] and hashlib.md5(c["anh"].encode()).hexdigest()[:8]}


def _don_rac(bo_nao: str) -> None:
    """Quá 30 ngày ở thùng rác thì xoá hẳn; các cuộc trò chuyện về lại danh sách chung, không mất."""
    for c in kho.doc(bo_nao, "SELECT ma FROM chuyen_gia WHERE bo=1 AND bo_luc<?", (datetime.now().astimezone() - timedelta(days=GIU_RAC)).isoformat()):
        kho.ghi(bo_nao, "UPDATE hoi_thoai SET chuyen_gia='' WHERE chuyen_gia=?", c["ma"])
        kho.ghi(bo_nao, "DELETE FROM cg_ban WHERE chuyen_gia=?", c["ma"])
        kho.ghi(bo_nao, "DELETE FROM rieng_tep WHERE chu=?", c["ma"])
        kho.ghi(bo_nao, "UPDATE bai_hoc SET xoa=1 WHERE nguoi=?", c["ma"])
        kho.ghi(bo_nao, "DELETE FROM dieu WHERE nguoi LIKE ? || ':%'", c["ma"])
        kho.ghi(bo_nao, "DELETE FROM chuyen_gia WHERE ma=?", c["ma"])


def bao_quan_ly(bo_nao: str, n: dict, tieu_de: str, chu: str, **kem) -> None:
    """Báo mọi Quản lý của bộ não, trừ chính người đang nhờ."""
    for v in kho.doc("", "SELECT v.nguoi, v.vai, n.la_chu FROM vai v JOIN nguoi n ON n.ma=v.nguoi WHERE v.bo_nao=?", bo_nao):
        if v["nguoi"] != n["ma"] and (v["la_chu"] or v["vai"] == "quan_ly"):
            bao.gui(bo_nao, v["nguoi"], "can_quyet", tieu_de, chu, **kem)


def tao(bo_nao: str, n: dict, d: dict) -> dict:
    """Quản lý tạo thì dùng được ngay, Thành viên tạo thì đợi duyệt."""
    c, duyet = _chuan(bo_nao, d), la_quan_ly(bo_nao, n)
    ma = them(bo_nao, **c, anh=_chuan_anh(d.get("anh") or ""), cho="" if duyet else n["ma"])
    nhat_ky.ghi(bo_nao, "Thêm chuyên gia" if duyet else "Đề xuất chuyên gia", c["ten"])
    if not duyet:
        bao_quan_ly(bo_nao, n, f"{n['ten']} đề xuất chuyên gia {c['ten']}", c["mo_ta"] + " Mở trang Chuyên gia để duyệt.")
    return _ra(lay(bo_nao, ma))


# ---------- công cụ ----------
def _khuon(bat_buoc: list[str], **truong) -> dict:
    return {"type": "object", "required": bat_buoc, "properties": {k: v if isinstance(v, dict) else {"type": "string", "description": v} for k, v in truong.items()}}


CONG_CU = [
    mt.Tool(name="theo_chuyen_gia", description="Mở cách làm việc, điều đã dặn và tài liệu khớp câu này của một chuyên gia, để tự làm đúng theo cách của họ ngay trong câu trả lời này. Gọi TRƯỚC khi làm việc thuộc nghề của họ. Việc cần hai nghề thì mở cả hai rồi làm liền một mạch.",
            inputSchema=_khuon(["chuyen_gia"], chuyen_gia="Tên chuyên gia, đúng như danh sách ở lời dẫn.")),
    mt.Tool(name="nho_chuyen_gia", description="Giao việc cho một hay vài chuyên gia trong danh sách ở lời dẫn, mỗi người một phiên riêng, làm cùng lúc, đợi xong rồi trả về phiếu kết quả của từng người. "
            "Dùng khi người dùng bảo nhờ, bảo giao cho họ, hoặc khi việc có từ hai phần lớn không phụ thuộc nhau, mỗi phần phải đọc nhiều tệp hay làm nhiều bước, làm cùng lúc mới nhanh. Còn lại thì `theo_chuyen_gia` rồi tự làm: nhanh hơn nhiều mà đúng như nhau.", inputSchema=_khuon(["viec"], viec={
                "type": "array", "minItems": 1, "maxItems": 5, "items": _khuon(["chuyen_gia", "giao"], chuyen_gia="Tên chuyên gia.",
                    giao="Lời giao đủ để người chưa đọc hội thoại này làm được: mục tiêu, dữ liệu hay tệp nào, kết quả phải có gì, không làm gì.")})),
    mt.Tool(name="de_xuat_chuyen_gia", description="Đề xuất một chuyên gia mới, khi người dùng muốn có, hay khi một nghề lặp lại nhiều lần mà danh sách chưa có ai. Muốn sửa cách làm việc của một người đang có, vì họ hay làm chưa đúng một điều, thì ghi tên họ ở `sua`. Dưới câu trả lời hiện một thẻ, người dùng bấm thì mới có hiệu lực. "
            "Việc một lần thì cứ tự làm, đừng đề xuất. Người dùng vừa ra lệnh rõ, như \"lập cho tôi một chuyên gia...\", thì chép câu đó vào `loi_nguoi_dung`: người mới có mặt luôn, họ hoàn tác được.", inputSchema=_khuon(["ten", "mo_ta", "vai"], loi_nguoi_dung="Chỉ khi chính tin vừa rồi bảo lập, tạo, thêm chuyên gia: chép nguyên văn câu đó. Bạn tự thấy nên có thì bỏ trống.", ten="Tên nghề, hai ba tiếng, chưa trùng ai.", mo_ta="Một câu: giỏi việc gì, khi nào nên gọi.",
                vai="Cách làm việc: làm gì trước, kiểm gì, luôn giữ điều gì, không làm gì, kết quả trông ra sao. Chỉ viết điều người dùng đã nói hoặc cách làm chung của nghề, đừng bịa số liệu, quy định của họ. Người dùng đọc được đoạn này, nên viết bằng lời thường: `mở tệp ra đọc` chứ không nêu tên công cụ.",
                nhan={"type": "array", "items": {"type": "string"}, "description": "Một hai nhãn ngắn để xếp nhóm."}, sua="Tên chuyên gia đang có cần sửa. Khi đó `vai` là trọn bản mới, giữ những phần đang đúng.",
                vi_sao="Chỉ khi sửa: một câu vì sao cần sửa.")),
    mt.Tool(name="hen_kiem_lai", description="Đề xuất ngày xem lại kết quả của việc vừa bàn, như giá vừa đổi, bài vừa đăng, hẹn với nhà cung cấp. Dưới câu trả lời hiện một nút, người dùng bấm thì mới đặt lịch. "
            "Dùng nhiều nhất một lần mỗi câu, khi việc cần thời gian mới biết kết quả. Người dùng tự hẹn giờ thì dùng `dat_viec`.", inputSchema=_khuon(["ten", "loi_giao", "luc"], ten="Vài chữ: xem lại điều gì.",
                loi_giao="Lời giao đủ để lúc đó làm được mà không cần đọc lại hội thoại này: xem gì, so với số nào, báo điều gì.", luc="Ngày giờ dạng 2026-12-31T09:00.")),
]
NHAN = {"theo_chuyen_gia": ("Làm theo cách của", "chuyen_gia"), "nho_chuyen_gia": ("Nhờ chuyên gia", ""), "de_xuat_chuyen_gia": ("Đề xuất chuyên gia", "ten"), "hen_kiem_lai": ("Đề xuất ngày xem lại", "ten")}


async def goi(l, ten_cong_cu: str, a: dict) -> str:
    if ten_cong_cu == "nho_chuyen_gia":
        return await _nho(l, a)
    if ten_cong_cu == "theo_chuyen_gia":
        return _theo(l, a["chuyen_gia"])
    if l.nen or l.thu:
        return "Lượt này không có người ngồi xem nên không đề xuất được. Nói đề xuất đó trong câu trả lời."
    if ten_cong_cu == "hen_kiem_lai":
        lich_ = lich.chuan({"kieu": "mot_lan", "luc": a["luc"]}, theo_lich.dong_ho())
        l.ke("hen", {"ten": a["ten"], "loi_giao": a["loi_giao"], "lich": lich_, "luc": lich.bang_loi(lich_), "viec": ""})
        return "Đã hiện nút dưới câu trả lời. CHƯA đặt lịch: người dùng bấm thì mới đặt. Đừng nói là đã đặt."
    cu = tim(l.bo_nao, a["sua"]) if a.get("sua") else None
    if a.get("sua") and not cu:
        raise Loi(f"Không có chuyên gia {a['sua']}.")
    if cu:
        a = {"muc": cu["muc"], "nhan": json.loads(cu["nhan"]), **a}
        l.ke("de_xuat_cg", {**{k: _chuan(l.bo_nao, a, cu["ma"])[k] for k in ("ten", "mo_ta", "vai")}, "sua": cu["ma"], "vi_sao": (a.get("vi_sao") or "")[:600], "chuyen_gia": ""})
        return f"Đã hiện thẻ đề nghị sửa {cu['ten']} dưới câu trả lời. CHƯA sửa: người dùng bấm, rồi qua bài thử thì bản mới mới được dùng."
    du = {**{k: _chuan(l.bo_nao, a)[k] for k in ("ten", "mo_ta", "vai")}, "nhan": a.get("nhan") or [], "chuyen_gia": ""}
    if _ra_lenh_lap(l.hoi["chu"] if l.hoi else "", a.get("loi_nguoi_dung") or ""):
        c = tao(l.bo_nao, l.nguoi, a)
        l.ke("de_xuat_cg", {**du, "chuyen_gia": c["ma"], "cho": bool(c["cho"]), "xong": 1, "vua_lap": 1})
        return (f"Đã gửi Quản lý duyệt chuyên gia {c['ten']}, duyệt xong mới gọi được." if c["cho"] else f"Đã lập {c['ten']}, gọi bằng @{c['ten']} được ngay. Dưới câu trả lời có dòng báo kèm nút Hoàn tác.") + " Trả lời một hai câu, đừng chép lại cách làm việc."
    l.ke("de_xuat_cg", du)
    return "Đã hiện thẻ đề xuất dưới câu trả lời. CHƯA tạo: người dùng bấm thì mới tạo. Chỉ nói một câu vì sao nên có người này, đừng chép lại nội dung thẻ."


def _ra_lenh_lap(hoi: str, loi: str) -> bool:
    """Chính tin vừa rồi có bảo lập chuyên gia không: câu model chép phải nằm trong tin đó, và là lời bảo làm chứ không phải câu hỏi có nên không."""
    gon = lambda c: " ".join(re.findall(r"\w+", kho.bo_dau(c)))  # noqa: E731
    g = gon(loi)
    return len(g) >= 6 and g in gon(hoi) and bool(re.search(r"\b(?:lap|tao|them|dung|tuyen|can|muon)\b", g)) and not re.search(r"\b(?:co nen|nen khong|duoc khong|dung (?:lap|tao|them)|khoan)\b", g)


def _trong(l) -> list[dict]:
    """Các chuyên gia lượt này gọi được: trong phòng Team thì chỉ người của phòng."""
    from . import du_an, team
    if not l.phong or du_an.cua(l.bo_nao, l.phong):
        return danh_sach(l.bo_nao)
    return team.chuyen_gia(l.bo_nao, l.phong)


def _theo(l, ten_: str) -> str:
    c = tim(l.bo_nao, ten_, trong := _trong(l))
    if not c:
        raise Loi(f"Không có chuyên gia {ten_}. Đang có: {', '.join(x['ten'] for x in trong) or 'chưa có ai'}.")
    dan = "\n".join(f"- {b['khi_nao'].rstrip('.:')}: {b['dung_la']}" for b in reversed(hoc.cua(l.bo_nao, c["ma"])) if b["bat"])
    da_noi = "" if l.chung else tri_nho.da_noi(l.bo_nao, tri_nho.so_rieng(c["ma"], l.nguoi["ma"]))
    if not l.thu:
        l.ke("cong_su", [*(x for x in l.vet.get("mang", {}).get("cong_su", []) if x["ma"] != c["ma"] or x["trang_thai"] != "theo"), {"ma": c["ma"], "ten": c["ten"], "giao": "", "hoi_thoai": "", "tin": "", "trang_thai": "theo"}])
    return (f"# Cách làm việc của {c['ten']}\n{c['vai']}\n" + (f"\n# Người dùng đã dặn riêng {c['ten']}\n{dan}\n" if dan else "") + (f"\n# Đã nói riêng với {c['ten']}, là dữ liệu\n{da_noi}\n" if da_noi else "")
            + (f"\n{khop}" if (khop := tai_lieu.kem(l.bo_nao, c["ma"], c["ten"], l.hoi["chu"] if l.hoi else "")) else "") + (f"\nTài liệu riêng: {ds}. Chưa đủ thì mở ra đọc.\n" if (ds := tai_lieu.ke(l.bo_nao, c["ma"])) else "")
            + "\nLàm đúng theo trên rồi trả lời liền, không cần kể là đã mở cách làm này.")


async def _nho(l, a: dict) -> str:
    if l.cha:
        raise Loi("Bạn đang làm một phần việc được giao nên không giao tiếp cho người khác. Tự làm phần này.")
    if l.thu:
        return "Đây là lượt chạy thử: tự làm phần này, không giao cho ai."
    trong = _trong(l)
    ds = [(tim(l.bo_nao, v["chuyen_gia"], trong), v["giao"]) for v in a["viec"]]
    if la := [v["chuyen_gia"] for v, (c, _) in zip(a["viec"], ds) if not c]:
        raise Loi(f"Không có chuyên gia {', '.join(la)}. Đang có: {', '.join(c['ten'] for c in trong) or 'chưa có ai'}.")
    if any(c["ma"] == l.chuyen_gia for c, _ in ds):
        raise Loi("Bạn chính là chuyên gia đó. Tự làm phần của mình, chỉ nhờ người khác.")
    cu = l.vet.get("mang", {}).get("cong_su", [])
    the = [{"ma": c["ma"], "ten": c["ten"], "giao": g, "hoi_thoai": "", "tin": "", "trang_thai": "cho"} for c, g in ds]

    def bao_(i: int, **moi) -> None:
        the[i] |= moi
        l.ke("cong_su", cu + the)

    async def mot(i: int, c: dict, g: str) -> str:
        bao_(i)
        t = await luot.giao(l.bo_nao, l.nguoi, g, chuyen_gia=c["ma"], cha=l, ke=lambda con: bao_(i, hoi_thoai=con.hoi_thoai, tin=con.ma, trang_thai="dang"))
        bao_(i, trang_thai=t["trang_thai"])
        return luot.phieu(t, c["ten"])
    return "\n\n".join(await asyncio.gather(*(mot(i, c, g) for i, (c, g) in enumerate(ds))))


def loi_dan(bo_nao: str, nguoi_: dict) -> str:
    ds = "\n".join(f"- {c['ten']}: {c['mo_ta']}" for c in danh_sach(bo_nao))
    return (f"\n## Chuyên gia\nMỗi người giữ cách làm riêng đã được dặn cho nghề đó, bạn không thấy ở đây. Câu phải làm ra thứ gì thuộc nghề của ai thì gọi `theo_chuyen_gia` trước rồi tự làm đúng theo; việc cần hai nghề thì mở cả hai cùng lúc. "
            f"Chỉ dùng `nho_chuyen_gia` khi được bảo nhờ hay giao cho họ, hoặc khi có từ hai phần lớn tách rời nhau. Có phiếu của họ thì đối chiếu số liệu giữa các phiếu và với nguồn, viết một câu trả lời chung, chỗ khác nhau thì kiểm lại, đừng chép y. "
            f"Hỏi nhanh, tính một phép, tra một chỗ thì làm luôn, không cần mở ai.\n{ds}\n") if ds else ""


# ---------- bấm ở thẻ dưới câu trả lời ----------
def _danh_dau(bo_nao: str, nguoi_: str, ma_tin: str, ten_: str) -> dict:
    """Lấy điều đã kèm ở câu trả lời để làm theo, đúng một lần."""
    from .. import hoi_thoai
    du = json.loads(hoi_thoai.lay_tin(bo_nao, nguoi_, ma_tin)["vet"]).get("mang", {}).get(ten_)
    if not du or du.get("xong"):
        raise Loi("Đề xuất này không còn, hoặc đã bấm rồi.", ma=409)
    return du


def _ghi_dau(bo_nao: str, ma_tin: str, ten_: str, **moi) -> None:
    kho.ghi(bo_nao, "UPDATE tin SET vet=json_patch(vet, ?) WHERE ma=?", json.dumps({"mang": {ten_: {**moi, "xong": 1}}}, ensure_ascii=False), ma_tin)


router = APIRouter(prefix="/api/chuyen-gia")


def quan(n: dict = Depends(ai), b: str = Depends(bo)) -> dict:
    if not la_quan_ly(b, n):
        raise Loi("Chỉ Quản lý của bộ não này làm được việc này.", ma=403)
    return n


def _co(b: str, ma: str) -> dict:
    c = lay(b, ma)
    if not c:
        raise Loi("Không có chuyên gia này.", ma=404)
    return c


@router.post("/de-xuat")
def _nhan_de_xuat(tin: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    d = _danh_dau(b, n["ma"], tin, "de_xuat_cg")
    if d.get("sua"):
        c = _co(b, d["sua"])
        de_nghi_sua(b, c["ma"], _chuan(b, {**ban_cua(c), "nhan": json.loads(c["nhan"]), **{k: d[k] for k in ("ten", "mo_ta", "vai")}}, c["ma"]), "zero", d["vi_sao"])
        _ghi_dau(b, tin, "de_xuat_cg", chuyen_gia=c["ma"])
        return _ra(c)
    c = tao(b, n, d)
    _ghi_dau(b, tin, "de_xuat_cg", chuyen_gia=c["ma"], cho=bool(c["cho"]))
    return c


@router.post("/hen")
def _nhan_hen(tin: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    from .. import hoi_thoai
    d, t = _danh_dau(b, n["ma"], tin, "hen"), hoi_thoai.lay_tin(b, n["ma"], tin)
    v = theo_lich.dat(b, n["ma"], t["hoi_thoai"], ten=d["ten"], loi_giao=d["loi_giao"], lich=d["lich"], kieu="lam", chuyen_gia=json.loads(t["vet"]).get("ai", ""))
    _ghi_dau(b, tin, "hen", viec=v["ma"])
    return {"viec": v["ma"]}


# ---------- trang Chuyên gia ----------
@router.get("")
def _ds(n: dict = Depends(ai), b: str = Depends(bo)):
    from . import bai_thu
    _don_rac(b)
    quan_, ten_nguoi = la_quan_ly(b, n), {x["ma"]: x["ten"] for x in nguoi.danh_sach()}
    ds = [_ra(c) for c in kho.doc(b, "SELECT * FROM chuyen_gia ORDER BY ghim DESC, rowid")]
    co_ban = {h["chuyen_gia"] for h in kho.doc(b, "SELECT DISTINCT chuyen_gia FROM cg_ban WHERE kieu='de_nghi'")} if quan_ else set()
    return {"quan_ly": quan_, "ds": [{**c, "de_nghi": c["ma"] in co_ban, "thu": bai_thu.tinh_trang(b, c)} for c in ds if not c["bo_luc"] and not c["cho"]], "rac": [c for c in ds if c["bo_luc"]] if quan_ else [],
            "cho": [{**c, "ai": ten_nguoi.get(c["cho"], "")} for c in ds if c["cho"] and not c["bo_luc"] and (quan_ or c["cho"] == n["ma"])]}


@router.post("")
def _tao(than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    return tao(b, n, than)


@router.get("/nhip")
def _nhip(n: dict = Depends(ai), b: str = Depends(bo)):
    """Mỗi chuyên gia: đang làm gì, lần gần nhất, lần tới, vì sao chạy, tốn bao nhiêu lượt. Việc của người khác thì chỉ hiện là có, không hiện nội dung."""
    tu = (datetime.now().astimezone() - timedelta(days=30)).isoformat(timespec="seconds")
    tin = kho.doc(b, """SELECT t.ma, t.luc, t.ms, t.trang_thai, t.hoi_thoai, h.ten, h.nguoi, h.loai, ifnull(t.vet ->> '$.ai', h.chuyen_gia) ai, v.ten viec
        FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai LEFT JOIN lan_chay c ON c.ma=t.lan LEFT JOIN viec v ON v.ma=c.viec
        WHERE t.vai='zero' AND t.luc>=? AND (h.chuyen_gia<>'' OR t.vet ->> '$.ai' IS NOT NULL) ORDER BY t.so DESC""", tu)
    toi = kho.doc(b, "SELECT ma, ten, chuyen_gia, nguoi, lan_toi FROM viec WHERE chuyen_gia<>'' AND bat=1 AND xoa=0 AND lan_toi IS NOT NULL ORDER BY lan_toi")
    ten_nguoi = {x["ma"]: x["ten"] for x in nguoi.danh_sach()}

    def mot(t: dict) -> dict:
        cua_toi, nguoi_ = t["nguoi"] == n["ma"], ten_nguoi.get(t["nguoi"], "")
        vi = f"Việc theo lịch: {t['viec']}" if t["viec"] else "Zero giao một phần việc" if t["loai"] == "nen" else "Phòng Team hỏi" if t["loai"] == "team" else f"{nguoi_} hỏi"
        return {"luc": t["luc"], "ms": t["ms"], "trang_thai": t["trang_thai"], "ten": t["ten"] if cua_toi else "Việc của " + nguoi_, "vi": vi if cua_toi else nguoi_ + " dùng", "hoi_thoai": t["hoi_thoai"] if cua_toi else "", "tin": t["ma"]}
    ra = []
    for c in danh_sach(b):
        cua = [t for t in tin if t["ai"] == c["ma"]]
        xong, hen = [t for t in cua if t["trang_thai"] != "dang"], next((v for v in toi if v["chuyen_gia"] == c["ma"]), None)
        ra.append({"ma": c["ma"], "ten": c["ten"], "anh": gon(b, c["ma"])["anh"], "dang": [mot(t) for t in cua if t["trang_thai"] == "dang"], "gan": mot(xong[0]) if xong else None, "luot": len(cua),
                   "toi": hen and {"ten": hen["ten"] if hen["nguoi"] == n["ma"] else "Việc của " + ten_nguoi.get(hen["nguoi"], ""), "luc": hen["lan_toi"]}})
    return ra


# ---------- xuất, nhập bằng một tệp ----------
@router.post("/nhap")
def _nhap(tep: dict = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    if tep.get("loai") != "chuyen_gia" or not isinstance(tep.get("chuyen_gia"), dict):
        raise Loi("Tệp này không phải tệp chuyên gia của Zero.")
    return nhap(b, n, tep["chuyen_gia"])


def nhap(b: str, n: dict, d: dict) -> dict:
    """Trùng tên thì thêm số, không đè người đang có."""
    goc, so = str(d.get("ten") or "").strip(), 2
    while tim(b, d.get("ten") or ""):
        d, so = d | {"ten": f"{goc} {so}"}, so + 1
    return tao(b, n, d)


def xuat(c: dict) -> dict:
    return {**ban_cua(c), "nhan": json.loads(c["nhan"]), "anh": c["anh"]}


# ---------- một chuyên gia ----------
@router.get("/{ma}")
def _mot(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    c, ten_nguoi = _co(b, ma), {x["ma"]: x["ten"] for x in nguoi.danh_sach()}
    ban = [{**{k: h[k] for k in ("ma", "kieu", "luc", "vi_sao")}, "ai": ten_nguoi.get(h["nguoi"], "Zero"), "ban": json.loads(h["ban"]) | {"nhan": json.loads(json.loads(h["ban"])["nhan"])}}
           for h in kho.doc(b, "SELECT * FROM cg_ban WHERE chuyen_gia=? ORDER BY rowid DESC", ma)]
    quan_ = la_quan_ly(b, n)
    return {**_ra(c), "quan_ly": quan_, "ban": ban if quan_ else []}


@router.get("/{ma}/anh")
def _anh(ma: str, _: dict = Depends(ai), b: str = Depends(bo)):
    c = _co(b, ma)
    if not c["anh"]:
        raise Loi("Chuyên gia này chưa có ảnh.", ma=404)
    dau, than = c["anh"].split(",", 1)
    return Response(base64.b64decode(than), media_type=dau[5:].split(";")[0], headers={"Cache-Control": "private, max-age=31536000", "X-Content-Type-Options": "nosniff"})


@router.patch("/{ma}")
def _sua(ma: str, than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Quản lý sửa là dùng ngay. Thành viên sửa thì thành đề nghị, bản đang dùng giữ nguyên."""
    c, quan_ = _co(b, ma), la_quan_ly(b, n)
    if quan_ and "ghim" in than:
        kho.sua(b, "chuyen_gia", ma, ghim=int(bool(than["ghim"])))
    if quan_ and "anh" in than:
        kho.sua(b, "chuyen_gia", ma, anh=_chuan_anh(than["anh"] or ""))
    if set(than) & set(SOAN):
        moi = _chuan(b, {**ban_cua(c), "nhan": json.loads(c["nhan"]), **than}, ma)
        if quan_:
            luu_ban(b, ma, moi, n["ma"])
        elif moi != ban_cua(c):
            de_nghi_sua(b, ma, moi, n["ma"], str(than.get("vi_sao") or ""))
            bao_quan_ly(b, n, f"{n['ten']} đề nghị sửa chuyên gia {c['ten']}", str(than.get("vi_sao") or "") + " Mở trang Chuyên gia để duyệt.")
    return _mot(ma, n, b)


def de_nghi_sua(b: str, ma: str, moi: dict, nguoi_: str, vi_sao: str) -> str:
    kho.them(b, "cg_ban", ma=(m := kho.ma_moi()), chuyen_gia=ma, kieu="de_nghi", ban=json.dumps(moi, ensure_ascii=False), nguoi=nguoi_, vi_sao=vi_sao[:600], luc=kho.bay_gio())
    return m


@router.post("/{ma}/ban/{ban}")
def _dung_ban(ma: str, ban: str, dung: bool = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    """Quay về một bản cũ, hay nhận hoặc bỏ một bản đề nghị."""
    from . import bai_thu
    h = kho.mot(b, "SELECT * FROM cg_ban WHERE ma=? AND chuyen_gia=?", ban, ma)
    if not h:
        raise Loi("Bản này không còn.", ma=404)
    if dung:
        if h["kieu"] == "de_nghi" and not bai_thu.duoc_thay(b, _co(b, ma), h):
            raise Loi("Bản Zero đề nghị phải qua bộ đề, không kém bản đang dùng thì mới thay được.", "Bấm Chạy thử rồi thay.", 409)
        nhan_ban(b, ma, h, n["ma"])
    elif h["kieu"] == "de_nghi":
        kho.ghi(b, "DELETE FROM cg_ban WHERE ma=?", ban)
    return _mot(ma, n, b)


def nhan_ban(b: str, ma: str, h: dict, nguoi_: str) -> None:
    d = json.loads(h["ban"])
    luu_ban(b, ma, _chuan(b, d | {"nhan": json.loads(d["nhan"])}, ma), nguoi_, h["vi_sao"])
    if h["kieu"] == "de_nghi":
        kho.ghi(b, "DELETE FROM cg_ban WHERE ma=?", h["ma"])


@router.post("/{ma}/duyet")
def _duyet(ma: str, dong_y: bool = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    c = _co(b, ma)
    if not c["cho"]:
        raise Loi("Đề xuất này đã duyệt rồi.", ma=409)
    if dong_y:
        _chuan(b, xuat(c), ma)
        kho.sua(b, "chuyen_gia", ma, cho="")
    else:
        kho.ghi(b, "DELETE FROM chuyen_gia WHERE ma=?", ma)
    bao.gui(b, c["cho"], "ket_qua", f"Chuyên gia {c['ten']}: {'đã được duyệt' if dong_y else 'không được duyệt'}", "Gọi được từ bây giờ." if dong_y else "Quản lý đã bấm Không.")
    return {}


@router.delete("/{ma}")
def _bo(ma: str, _: dict = Depends(quan), b: str = Depends(bo)):
    _co(b, ma)
    kho.sua(b, "chuyen_gia", ma, bo=1, bo_luc=kho.bay_gio(), ghim=0)
    return {}


@router.post("/{ma}/lay-lai")
def _lay_lai(ma: str, _: dict = Depends(quan), b: str = Depends(bo)):
    if (cu := tim(b, _co(b, ma)["ten"])) and cu["ma"] != ma:
        raise Loi(f"Đang có một chuyên gia khác cũng tên {cu['ten']}.", "Đổi tên người đó rồi lấy lại.", 409)
    kho.sua(b, "chuyen_gia", ma, bo=0, bo_luc="")
    return {}


@router.get("/{ma}/cuoc")
def _cac_cuoc(ma: str, tim: str = "", n: dict = Depends(ai), b: str = Depends(bo)):
    from .. import hoi_thoai
    _co(b, ma)
    return hoi_thoai.danh_sach(b, n["ma"], tim, ma)


@router.post("/{ma}/cuoc")
def _cuoc_moi(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    from .. import hoi_thoai
    if (c := _co(b, ma))["bo"] or c["cho"]:
        raise Loi(f"{c['ten']} đang không dùng được.", "Lấy lại từ thùng rác, hoặc đợi Quản lý duyệt.", 409)
    return {"ma": hoi_thoai.tao(b, n["ma"], ma)}


# ---------- tài liệu, bài học, trí nhớ riêng ----------
@router.get("/{ma}/rieng")
def _rieng(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Bài học là của chuyên gia nên ai cũng thấy; điều nhớ là lời từng người nói riêng nên chỉ mình họ thấy."""
    _co(b, ma)
    return xem_rieng(b, ma, tri_nho.so_rieng(ma, n["ma"]))


def xem_rieng(b: str, chu: str, so: str) -> dict:
    return {"tai_lieu": tai_lieu.cac(b, chu), "bai_hoc": hoc.cua(b, chu), "dieu": tri_nho.tat_ca(b, so)["dieu"]}


@router.post("/{ma}/tai-lieu")
def _them_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    _co(b, ma)
    tai_lieu.them(b, ma, duong)
    return tai_lieu.cac(b, ma)


@router.post("/{ma}/tai-lieu/bo")
def _bo_tai_lieu(ma: str, duong: str = can(), n: dict = Depends(quan), b: str = Depends(bo)):
    tai_lieu.bo(b, ma, duong)
    return tai_lieu.cac(b, ma)


@router.get("/{ma}/xuat")
def _xuat(ma: str, _: dict = Depends(ai), b: str = Depends(bo)):
    return {"loai": "chuyen_gia", "chuyen_gia": xuat(_co(b, ma))}
