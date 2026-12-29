"""Quy định: điều người dùng đã sửa hoặc dặn, đi vào lời dẫn của mọi lượt sau.

Cột `nguoi` là bài của ai: trống là cả bộ não, mã người là riêng người đó, mã chuyên gia hay mã phòng Team là chỉ người đó, phòng đó làm theo. `rieng`: các mã chuyên gia, phòng của lượt đang chạy (`l.rieng`)."""
import json
import re
from datetime import datetime, timedelta

from harness.chu import noi_long

from . import cach_lam, dong_co, kho, luot, nhat_ky, tien_bo
from .loi import Loi
from .mang import cong_su

TRAN_LOI_DAN = 16_000
LAU, DU_CAU, GAN_GIONG = timedelta(days=90), 20, 0.7  # bao lâu không khớp câu nào thì gọi là lâu không dùng; ít câu hơn thì chưa đủ để nói; chung bao nhiêu phần chữ là gần giống
KHUON_CHAM = {"type": "object", "required": ["dat", "vi_sao"],
              "properties": {"dat": {"type": "boolean"}, "vi_sao": {"type": "string"}}}
KHUON_TRUNG = {"type": "object", "required": ["ma"], "properties": {"ma": {"type": "string", "description": "Mã quy định bị nhắc lại, trống nếu không có."}}}
LOI_TRUNG = ("Người dùng vừa sửa một trợ lý. Cho biết lời sửa này có đang nhắc lại một quy định trợ lý đã có không. Nhắc lại nghĩa là: nếu trợ lý làm đúng "
             "quy định cũ thì đã không bị sửa lần này. Lời sửa thêm yêu cầu mới, đổi yêu cầu, hay nói ngược bài cũ thì không phải nhắc lại. Không chắc thì để trống.")
_TU_DEM = set("là và thì mà cho của với nhé nha ạ à ơi đi phải cần nên hãy được rồi mới cũng một các những này đó kia khi lúc trong ngoài chứ nữa lại vào ra như "
              "theo sẽ đang đã có câu trả lời anh chị em tôi bạn mình zero".split())
LOI_CHAM = (
    "Bạn chấm xem câu trả lời của một trợ lý đã làm đúng điều người dùng dặn chưa. Chỉ xét đúng điều dặn đó, và chỉ xét lời trợ lý tự viết cho người dùng. "
    "Chữ chép nguyên từ nơi khác (khối mã, nội dung tệp, kết quả công cụ, trích dẫn, tên tệp, tên cột) giữ dạng gốc là đúng, không tính là trái điều dặn. "
    "Điều dặn không khớp tình huống nên không cần áp dụng thì đạt. Chỗ thiếu, chỗ sai, chỗ dở không thuộc điều dặn thì bỏ qua. "
    "vi_sao: một câu tiếng Việt, chỉ ra chỗ đúng hoặc chỗ sai.")


def ra(h: dict) -> dict:
    lan = h.get("lan_thu")
    if lan is None and "lan_luc" in h:
        lan = {"dat": bool(h["lan_dat"]), "luc": h["lan_luc"], "vi_sao": h["lan_vi_sao"]} if h["lan_luc"] else None
    return {**{k: h[k] for k in ("ma", "khi_nao", "dung_la", "sai_gi", "cau_hoi", "luc", "nguon", "tai_pham")}, "khoa": json.loads(h["khoa"] or "{}"), "bat": bool(h["bat"]), "lan_thu": lan}


_COT = """b.*, t.dat lan_dat, t.luc lan_luc, t.vi_sao lan_vi_sao, (SELECT count(*) FROM tai_pham WHERE bai_hoc=b.ma) tai_pham"""
_LAN_THU = "LEFT JOIN lan_thu t ON t.rowid=(SELECT max(rowid) FROM lan_thu WHERE bai_hoc=b.ma)"
_DOC = f"SELECT {_COT} FROM bai_hoc b {_LAN_THU} WHERE b.nguoi IN ('', ?)"


_CUA_CHUNG = ", (SELECT ma FROM chuyen_gia WHERE ma=b.nguoi), (SELECT phong FROM phong_nguoi WHERE phong=b.nguoi AND nguoi=?)"  # chuyên gia là của cả bộ não, phòng thì phải ở trong phòng


def cua(bo_nao: str, chu: str) -> list[dict]:
    """Bài riêng của một chuyên gia hay một phòng, mới trước."""
    return [ra(h) for h in kho.doc(bo_nao, f"SELECT {_COT} FROM bai_hoc b {_LAN_THU} WHERE b.nguoi=? AND b.xoa=0 ORDER BY b.rowid DESC", chu)]


def danh_sach(bo_nao: str, nguoi: str) -> list[dict]:
    ds, goi_y = kho.doc(bo_nao, _DOC + " AND b.xoa=0 ORDER BY b.rowid DESC", nguoi), _nen_don(bo_nao, nguoi)
    ngoai = {b["ma"] for b in ngoai_loi_dan(bo_nao, nguoi)}
    return [{**ra(h), "goi_y": goi_y.get(h["ma"]), "ngoai": h["ma"] in ngoai} for h in ds]


_MOI_LUC = set("tra loi viet noi luc moi bat ky lam viec nguoi dung hoi cau khach gi ai".split())


def _nen_don(bo_nao: str, nguoi: str) -> dict[str, dict]:
    """Bài nên gộp hay tắt, chỉ để người xem rồi bấm: gần giống một bài cũ hơn, hoặc ba tháng nay không câu hỏi nào khớp."""
    moc = (datetime.now().astimezone() - LAU).isoformat(timespec="seconds")
    ds = [b for b in kho.doc(bo_nao, """SELECT b.*, (SELECT max(luc) FROM tai_pham WHERE bai_hoc=b.ma) nhac FROM bai_hoc b WHERE bat=1 AND xoa=0 AND nguoi IN ('', ?) ORDER BY rowid""", nguoi)]
    tu = {b["ma"]: tu_chinh(b["dung_la"]) for b in ds}
    ra_: dict[str, dict] = {}
    for i, b in enumerate(ds):
        cu = next((c for c in ds[:i] if len(tu[b["ma"]] & tu[c["ma"]]) >= GAN_GIONG * len(tu[b["ma"]] | tu[c["ma"]] or {1}) and max(b["giu_luc"], c["giu_luc"]) < moc), None)
        if cu:
            ra_[b["ma"]] = {"kieu": "trung", "voi": cu["ma"], "dung_la": cu["dung_la"], "khi_nao": cu["khi_nao"]}
    lau = [b for b in ds if b["ma"] not in ra_ and max(b["luc"], b["giu_luc"], b["nhac"] or "") < moc and tu_chinh(b["khi_nao"]) - _MOI_LUC]
    if lau:
        cau = [tu_chinh(t["chu"][:2000]) for t in kho.doc(bo_nao, "SELECT chu FROM tin WHERE vai='nguoi' AND luc>=?", moc)]
        for b in lau if len(cau) >= DU_CAU else ():
            khi = tu_chinh(b["khi_nao"]) - _MOI_LUC
            if not any(len(khi & c) >= min(2, len(khi)) for c in cau):
                ra_[b["ma"]] = {"kieu": "lau"}
    return ra_


def lay(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = kho.mot(bo_nao, _DOC.replace("('', ?)", f"('', ?{_CUA_CHUNG})") + " AND b.ma=?", nguoi, nguoi, ma)
    if not h:
        raise Loi("Không có quy định này.", ma=404)
    return h


def them(bo_nao: str, khi_nao: str, dung_la: str, sai_gi: str = "", cau_hoi: str = "", tin_sai: str | None = None,
         nguon: str = "nguoi", tin_nho: str | None = None, chu: str = "", khoa: dict | None = None) -> dict:
    """Lời người dùng thì dùng ngay. Điều model tự rút ra là bản nháp, tắt tới khi người bật."""
    if not dung_la.strip():
        raise Loi("Chưa viết thế nào mới đúng.", ma=400)
    ma = kho.ma_moi()
    kho.them(bo_nao, "bai_hoc", ma=ma, khi_nao=khi_nao.strip(), dung_la=dung_la.strip(), sai_gi=sai_gi.strip(), cau_hoi=cau_hoi.strip(),
             tin_sai=tin_sai, tin_nho=tin_nho, nguoi=chu, khoa=goi_khoa(khoa), luc=kho.bay_gio(), nguon=nguon, bat=int(nguon == "nguoi"))
    nhat_ky.ghi(bo_nao, "Thêm quy định", dung_la)
    return ra(lay(bo_nao, chu, ma))


def cua_ai(bo_nao: str, nguoi: dict) -> str:
    """Lời dặn của Chủ, Quản lý là của cả bộ não. Người khác dặn thì chỉ áp cho chính họ, không thành luật của mọi người."""
    return "" if cong_su.la_quan_ly(bo_nao, nguoi) else nguoi["ma"]


def sua(bo_nao: str, nguoi: str, ma: str, **cot) -> dict:
    lay(bo_nao, nguoi, ma)
    giu, khoa = cot.pop("giu", None), cot.pop("khoa", None)
    cot = {k: int(v) if k == "bat" else v.strip() for k, v in cot.items() if v is not None} | ({"giu_luc": kho.bay_gio()} if giu else {}) | ({"khoa": goi_khoa(khoa)} if khoa is not None else {})
    if cot:
        kho.sua(bo_nao, "bai_hoc", ma, **cot)
    return ra(lay(bo_nao, nguoi, ma))


def dat_xoa(bo_nao: str, nguoi: str, ma: str, xoa: bool) -> None:
    """Xoá là ẩn khỏi trang và khỏi lời dẫn, lấy lại được."""
    lay(bo_nao, nguoi, ma)
    kho.sua(bo_nao, "bai_hoc", ma, xoa=int(xoa))


# ---------- lời sửa này là điều mới hay điều đã dặn ----------
def tu_chinh(chu: str) -> set[str]:
    return {kho.bo_dau(t) for t in re.findall(r"\w+", (chu or "").lower()) if t not in _TU_DEM}


async def tim_trung(bo_nao: str, nguoi: str, dung_la: str, cau_hoi: str, hoi_model: bool = True, rieng: tuple = ()) -> str | None:
    """Mã bài đang bật mà lời sửa này nhắc lại. So chữ trước; giống một phần, hoặc cùng câu hỏi, mới nhờ model phân xử."""
    moi, ngo = tu_chinh(dung_la), []
    for b in kho.doc(bo_nao, f"SELECT ma, khi_nao, dung_la, cau_hoi FROM bai_hoc WHERE bat=1 AND xoa=0 AND nguoi IN ('', ?{', ?' * len(rieng)}) ORDER BY rowid DESC", nguoi, *rieng):
        cu = tu_chinh(b["dung_la"])
        if len(moi) > 1 and moi <= cu:
            return b["ma"]
        chung = len(moi & (cu | tu_chinh(b["khi_nao"]))) / len(moi or {1})
        if chung >= 0.25 or cau_hoi and tu_chinh(cau_hoi) == tu_chinh(b["cau_hoi"]):
            ngo.append((chung, b))
    if not ngo or not hoi_model:
        return None
    ds = [b for _, b in sorted(ngo, key=lambda x: -x[0])[:8]]
    cu = "\n".join(f"[{b['ma']}] {b['khi_nao']}: {b['dung_la']}" for b in ds)
    try:
        ra_ = await dong_co.hoi_json(f"# Quy định đã có\n{cu}\n\n# Câu đã hỏi\n{cau_hoi}\n\n# Lời sửa mới\n{dung_la}", LOI_TRUNG, KHUON_TRUNG, kho.goc, bo_nao=bo_nao)
    except Loi as e:  # không phân xử được thì ghi thành bài mới, không mất lời người dùng
        nhat_ky.ghi(bo_nao, "Không so được quy định trùng", e.loi, loi=True)
        return None
    return next((b["ma"] for b in ds if b["ma"] in ra_["ma"]), None)


def cua_tin(bo_nao: str, tin: list[str]) -> dict[str, list[dict]]:
    """Quy định đã nhớ, hay đã bị nhắc lại, ở từng tin: để dòng "Đã nhớ" còn đó khi mở lại."""
    cho = f"({','.join('?' * len(tin))})"
    ra_: dict[str, list[dict]] = {}
    for h in kho.doc(bo_nao, f"""SELECT {_COT}, b.tin_nho o_tin, 0 lan FROM bai_hoc b {_LAN_THU} WHERE b.xoa=0 AND b.tin_nho IN {cho}
            UNION ALL SELECT {_COT}, p.tin, (SELECT count(*) FROM tai_pham WHERE bai_hoc=b.ma AND rowid<=p.rowid)
            FROM tai_pham p JOIN bai_hoc b ON b.ma=p.bai_hoc {_LAN_THU} WHERE b.xoa=0 AND p.tin IN {cho}""", *tin, *tin):
        ra_.setdefault(h["o_tin"], []).append({**ra(h), "lan": h["lan"]})
    return ra_


def _dang_bat(bo_nao: str, nguoi: str, rieng: tuple = ()) -> list[dict]:
    """Bài đang bật, cũ trước, kèm chữ sẽ vào lời dẫn và cờ `vao`: hết chỗ thì giữ bài đã phải nhắc lại, rồi bài mới."""
    ds = kho.doc(bo_nao, f"""SELECT b.*, (SELECT count(*) FROM tai_pham WHERE bai_hoc=b.ma) lan, (SELECT loi FROM tai_pham WHERE bai_hoc=b.ma ORDER BY rowid DESC LIMIT 1) nhac
            FROM bai_hoc b WHERE bat=1 AND xoa=0 AND nguoi IN ('', ?{', ?' * len(rieng)}) ORDER BY rowid""", nguoi, *rieng)
    for h in ds:
        h["dong"] = f"- [{h['ma']}] {h['khi_nao'].rstrip('.:')}: {h['dung_la']}" + (f" (Đã từng sai: {h['sai_gi']})" if h["sai_gi"] else "") + (
            f" (ĐÃ PHẢI NHẮC LẠI {h['lan']} LẦN, gần nhất: {h['nhac']})" if h["lan"] else "") + (" (máy giữ)" if h["khoa"] else "")
    dai = 0
    for h in sorted(reversed(ds), key=lambda h: -h["lan"]):
        dai += len(h["dong"])
        h["vao"] = dai <= TRAN_LOI_DAN
    return ds


# ---------- khoá: chữ mà cổng gửi giữ bằng máy, không trông vào model nhớ lời dặn ----------
def goi_khoa(k: dict | None) -> str:
    """{cam: [cụm chữ không được gửi], khi_co: cụm, phai_co: [một trong các cụm này phải có]} thành chữ để cất. Trống là không khoá."""
    cum = lambda ds: [s for x in ds or [] if (s := re.sub(r'["“”\[\]]', "", str(x)).strip())]  # noqa: E731
    k = k or {}
    khi, phai = (cum([k.get("khi_co")]) or [""])[0], cum(k.get("phai_co"))
    gon = {"cam": cum(k.get("cam"))} | ({"khi_co": khi, "phai_co": phai} if khi and phai else {})
    return json.dumps(gon, ensure_ascii=False) if gon["cam"] or khi and phai else ""


def _dong_quy_dinh(h: dict) -> str:
    k, bao = json.loads(h["khoa"] or "{}"), lambda ds: ", ".join(f'"{x}"' for x in ds)
    return " ".join(filter(None, [" ".join(f"- {h['khi_nao'].rstrip('.:')}: {h['dung_la']}".split()), k.get("cam") and f"[khoá: cấm {bao(k['cam'])}]",
                                  k.get("khi_co") and f"[khoá: có \"{k['khi_co']}\" thì phải có {bao(k['phai_co'])}]"]))


def quy_dinh(bo_nao: str, nguoi: str, rieng: tuple = ()) -> list[str]:
    """Quy định đang dùng, mỗi điều một dòng kèm khoá, đúng dạng phần canh đọc."""
    return [_dong_quy_dinh(h) for h in _dang_bat(bo_nao, nguoi, rieng)]


async def _xin_noi(l, ma: str, viec: str) -> str:
    """Quy định có khoá hay ghi "tuyệt đối" thì người bấm mới gỡ được. Trống là được gỡ, không thì là lời nói lại cho model."""
    h = lay(l.bo_nao, l.nguoi["ma"], ma)
    if not noi_long(_dong_quy_dinh(h), ""):
        return ""
    cho, ly_do = await luot.hien_the(l, f"{viec} quy định đang được giữ chặt", "xin_phep", {"noi_dung": h["dung_la"]})
    return "" if cho else ly_do


async def bo_trong_luot(l, ma: str) -> str:
    if ly_do := await _xin_noi(l, ma, "Tắt"):
        return ly_do
    sua(l.bo_nao, l.nguoi["ma"], ma, bat=False)
    return "Đã tắt quy định này."


def cho_loi_dan(bo_nao: str, nguoi: str, rieng: tuple = ()) -> tuple[str, list[str]]:
    """Chữ đưa vào lời dẫn và mã các bài đã đưa. Bài mới nằm cuối, để phần trước nó dùng lại được bộ nhớ đệm."""
    vao = [h for h in _dang_bat(bo_nao, nguoi, rieng) if h["vao"]]
    return "\n".join(h["dong"] for h in vao), [h["ma"] for h in vao]


def ngoai_loi_dan(bo_nao: str, nguoi: str, rieng: tuple = ()) -> list[dict]:
    """Bài đang bật mà lời dẫn hết chỗ: chỉ đi kèm câu hỏi nào khớp."""
    return [h for h in _dang_bat(bo_nao, nguoi, rieng) if not h["vao"]]


async def nho_trong_luot(l, a: dict) -> str:
    cua_nguoi = nguoi_co_noi(l.bo_nao, l.hoi_thoai, a.get("loi_nguoi_dung") or "")
    la_sua, sai = bool(a.get("sai_gi") or a.get("cau_hoi")), None
    if cua_nguoi and la_sua:
        sai = tien_bo.danh_dau_bi_sua(l.bo_nao, l.hoi_thoai, l.ma)
        if c := cach_lam.ghi_loi_sua(l.bo_nao, l.nguoi["ma"], sai, a["dung_la"]):
            l.vet["sua_cach"] = c
            return f"Đã ghi vào cách làm \"{c['ten']}\" mà câu trả lời đó đã dùng. Lần sau mở cách làm này ra là có."
        cu = a.get("da_co") or await tim_trung(l.bo_nao, l.nguoi["ma"], a["dung_la"], a.get("cau_hoi") or "", hoi_model=False, rieng=l.rieng)
        if cu:
            b = tien_bo.ghi_tai_pham(l.bo_nao, l.nguoi["ma"], cu, l.ma, a["dung_la"])
            l.phat("nho", bai_hoc=b)
            return f"Điều này đã có trong quy định [{cu}], đã ghi là bị nhắc lại lần {b['lan']}. Lần này làm đúng theo nó."
    cua_ = cua_ai(l.bo_nao, l.nguoi)
    if cua_nguoi and a.get("thay_cho") and (not cua_ or lay(l.bo_nao, l.nguoi["ma"], a["thay_cho"])["nguoi"]):  # người ít quyền không tắt được bài của cả bộ não
        if ly_do := await _xin_noi(l, a["thay_cho"], "Thay"):
            return ly_do
        sua(l.bo_nao, l.nguoi["ma"], a["thay_cho"], bat=False)
    b = them(l.bo_nao, a["khi_nao"], a["dung_la"], a.get("sai_gi") or "", a.get("cau_hoi") or "", tin_sai=sai, nguon="nguoi" if cua_nguoi else "ai", tin_nho=l.ma, chu=l.rieng[0] if l.rieng else cua_, khoa=a)
    l.phat("nho", bai_hoc={**b, "lan": 0})
    return f"Đã ghi quy định [{b['ma']}]. Từ câu sau sẽ áp dụng." + (" Máy sẽ chặn thứ gửi đi phạm điều này." if b["khoa"] else "") if cua_nguoi else (
        f"Chỉ ghi thành bản nháp [{b['ma']}], CHƯA áp dụng, vì không thấy câu đó trong lời người dùng ở hội thoại này. "
        "Nói rõ là bản nháp, bật ở trang Quy định thì mới dùng.")


def nguoi_co_noi(bo_nao: str, hoi_thoai: str, cau: str) -> bool:
    def gon(chu):
        return " ".join(re.findall(r"\w+", kho.bo_dau(chu)))
    cau = gon(cau)
    return len(cau) >= 6 and any(cau in gon(t["chu"]) for t in kho.doc(bo_nao, "SELECT chu FROM tin WHERE hoi_thoai=? AND vai='nguoi'", hoi_thoai))


async def thu(bo_nao: str, nguoi: dict, ma: str) -> dict:
    """Hỏi lại câu cũ ở lượt sạch có quy định, rồi nhờ model khác chấm."""
    b = lay(bo_nao, nguoi["ma"], ma)
    if not b["bat"]:
        raise Loi("Quy định này đang tắt.", "Bật lên rồi thử lại.", 409)
    cau = b["cau_hoi"] or f"Làm một ví dụ ngắn cho tình huống này: {b['khi_nao']}"
    cua_ai = kho.mot(bo_nao, "SELECT nguoi FROM bai_hoc WHERE ma=?", ma)["nguoi"]
    tra_loi, buoc, vet = await luot.chay_thu(bo_nao, nguoi, cau, cong_su.lay(bo_nao, cua_ai))
    cham = await cham_diem(f"Khi nào áp dụng: {b['khi_nao']}\nThế nào là đúng: {b['dung_la']}\nLần trước sai gì: {b['sai_gi'] or 'không ghi'}",
                           cau, tra_loi, buoc, bo_nao)
    kho.them(bo_nao, "lan_thu", ma=kho.ma_moi(), bai_hoc=ma, luc=kho.bay_gio(), tra_loi=tra_loi, dat=int(cham["dat"]), vi_sao=cham["vi_sao"],
             may=tien_bo.may(vet))
    return {"dat": bool(cham["dat"]), "tra_loi": tra_loi, "vi_sao": cham["vi_sao"]}


async def cham_diem(dieu_dan: str, cau: str, tra_loi: str, buoc: list[dict], bo_nao: str = "") -> dict:
    da_lam = "\n".join(f"- {b['nhan']} [{b['trang_thai']}]: {str(b['ket_qua'])[:1500]}" for b in buoc) or "(không dùng công cụ)"
    return await dong_co.hoi_json(f"# Điều dặn\n{dieu_dan}\n\n# Câu hỏi\n{cau}\n\n# Công cụ đã chạy và kết quả\n{da_lam}\n\n# Câu trả lời cần chấm\n{tra_loi}",
                                  LOI_CHAM, KHUON_CHAM, kho.goc, bo_nao=bo_nao)
