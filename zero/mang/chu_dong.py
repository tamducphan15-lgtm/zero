"""Zero chủ động mà không tự tiện: mục tiêu theo dõi, gợi ý từ việc lặp trong chat, quy trình tự đề xuất phải qua bài thử, rà việc lặp 90 ngày một lần, việc nền chạy tốt thì xuống model nhẹ.

Mục tiêu theo dõi là một `viec` chỉ đọc, có thêm một dòng `muc_tieu`: tới giờ thì xem nguồn, có điều đáng nói mới gọi `neu_goi_y`, không có thì im."""
import asyncio
import json
import re
from datetime import datetime, timedelta

import mcp.types as mt
from fastapi import APIRouter, Depends

from .. import bao, dong_co, hoc, kho, lich, luot, nhat_ky, quyen, theo_lich, tien_bo
from ..duong import ai, bo, can
from ..loi import Loi
from . import bang_viec, cong_su, quy_trinh, team

BANG = ["""
    CREATE TABLE muc_tieu(viec TEXT PRIMARY KEY, phong TEXT NOT NULL DEFAULT '');
    CREATE TABLE cd_viec(viec TEXT PRIMARY KEY, sua_luc TEXT NOT NULL DEFAULT '', ra_moc TEXT NOT NULL DEFAULT '', ra_hoi TEXT NOT NULL DEFAULT '');
    """]
# muc_tieu.phong: mã phòng Team mà gợi ý thuộc về, trống là không gắn phòng nào.
# cd_viec: sua_luc là lần cuối đổi lời giao hay người làm (đếm lần tốt lại từ đó); ra_moc là mốc rà gần nhất, trống là lúc đặt việc; ra_hoi là lúc đã hỏi "còn cần không", trống là chưa hỏi.
RA_SAU = timedelta(days=90)  # câu 303
TOT_LIEN = 10  # câu 224: chạy tốt bấy nhiêu lần liền thì thử model nhẹ hơn
NHE = {"": "claude-sonnet-5-6", "claude-opus-5-6": "claude-sonnet-5-6", "claude-fable-5-2": "claude-sonnet-5-6", "claude-sonnet-5-6": "claude-haiku-5-5"}  # đang dùng model nào thì thử model nào
LAP_QT = 5  # một cách làm mở tới lần này mà có nhiều bước thì Zero soạn thử thành quy trình
SO_CA, SO_LAN = 3, 3  # câu 228: mỗi ca phải đúng cả ba lần thì mới tự bật
IM = "Không có gì mới"
router = APIRouter()
_khoa: dict[str, asyncio.Lock] = {}


# ---------- mục tiêu theo dõi ----------
def la_muc_tieu(bo_nao: str, viec: str) -> bool:
    return bool(kho.mot(bo_nao, "SELECT 1 FROM muc_tieu WHERE viec=?", viec))


def dan(bo_nao: str, v: dict) -> str:
    """Đoạn thêm vào lời dặn khi việc này là một mục tiêu theo dõi."""
    if not la_muc_tieu(bo_nao, v["ma"]):
        return ""
    da = "\n".join(f"- {g['ten']} [{g['khoa']}]" for g in kho.doc(bo_nao, "SELECT ten, khoa FROM goi_y WHERE tu_viec=? ORDER BY rowid DESC LIMIT 30", v["ma"]))
    return (f"[Đây là một mục tiêu theo dõi, chỉ xem, không làm. Xem nguồn trước. Mỗi điều đúng loại đáng nói mà chưa nêu thì gọi `neu_goi_y` một lần, kèm bằng chứng vừa đọc được và lời giao đủ để làm ngay, "
            f"rồi trả lời một câu là đã gợi ý gì. Không có gì đáng nói thì không gọi công cụ nào nữa, trả lời đúng một câu: {IM}. Không xem được nguồn thì nói rõ là chưa xem được, đừng nói không có gì.\n"
            f"Đã nêu trước đây, không nêu lại:\n{da or '(chưa có)'}]\n")


def dat_muc_tieu(l, a: dict) -> str:
    bo_nao, ma = l.bo_nao, a.get("ma") or ""
    giao = f"Theo dõi: {a['nguon'].strip()}\nĐáng nói khi: {a['dang_noi'].strip()}"
    cot = {"ten": a["ten"], "loi_giao": giao, "lich": a["lich"], "chuyen_gia": a.get("chuyen_gia"), "quyen": "doc"}
    if ma and not la_muc_tieu(bo_nao, ma):
        raise Loi("Không có mục tiêu này. Gọi xem_viec để lấy đúng mã.")
    phong = team.tim(bo_nao, l.nguoi["ma"], a["phong"]) if (a.get("phong") or "").strip() else ""
    v = theo_lich.sua(bo_nao, l.nguoi["ma"], ma, **cot) if ma else theo_lich.dat(bo_nao, l.nguoi["ma"], l.hoi_thoai, **cot)
    kho.ghi(bo_nao, "INSERT OR REPLACE INTO muc_tieu(viec, phong) VALUES(?,?)", v["ma"], phong)
    return (f"Đã {'sửa' if ma else 'đặt'} mục tiêu {theo_lich.mot_dong(bo_nao, v)}{bang_viec.loi_cong_tac(bo_nao, v)} Nói lại cho người dùng: xem gì, lúc nào, điều gì mới báo, ai xem. "
            "Có gì đáng nói thì nằm ở phần Gợi ý của [trang Việc](#/viec), họ bấm mới làm. Mã chỉ để gọi công cụ, đừng nói ra.")


def _neu_goi_y(l, a: dict) -> str:
    v = l.goc.lan and theo_lich.cua_lan(l.bo_nao, l.goc.lan)
    ma = bang_viec.goi_y(l.bo_nao, l.nguoi["ma"], a["ten"], a["loi_giao"], a["vi_sao"], a.get("nguon") or (v["ten"] if v else "Trò chuyện"),
                         (c := cong_su.tim(l.bo_nao, a["chuyen_gia"])) and c["ma"] or "" if a.get("chuyen_gia") else v["chuyen_gia"] if v else "", a.get("khoa") or "", tu_viec=v["ma"] if v else "")
    return f"Đã đưa \"{a['ten']}\" vào phần Gợi ý ở trang Việc. Chưa làm gì, người dùng bấm mới chạy." if ma else "Chuyện này đã nêu trước đây rồi nên không nêu lại. Coi như không có gì mới."


# ---------- việc lặp trong chat ----------
def nhip(luc: list[datetime]) -> dict | None:
    """Các lần nhờ gần nhất có đều không: bốn ngày liền (nghỉ cuối tuần được), ba tuần cùng một thứ, hay ba tháng cùng một ngày. Có thì trả lịch, giờ là giờ sớm nhất đã nhờ."""
    ngay = sorted({t.date() for t in luc}, reverse=True)
    som = min((t for t in luc), key=lambda t: (t.hour, t.minute), default=None)
    if not som:
        return None
    gio = f"{som.hour:02}:{som.minute // 15 * 15:02}"
    if len(ngay) >= 4 and all((a - b).days == 1 or (a - b).days <= 3 and a.weekday() == 0 for a, b in zip(ngay[:4], ngay[1:4])):
        return {"kieu": "tuan", "thu": [0, 1, 2, 3, 4], "gio": gio} if all(d.weekday() < 5 for d in ngay[:4]) and any((a - b).days > 1 for a, b in zip(ngay[:4], ngay[1:4])) else {"kieu": "ngay", "gio": gio}
    if len(ngay) >= 3 and all((a - b).days == 7 for a, b in zip(ngay[:3], ngay[1:3])):
        return {"kieu": "tuan", "thu": [ngay[0].weekday()], "gio": gio}
    if len(ngay) >= 3 and ngay[0].day == ngay[1].day == ngay[2].day and all(27 < (a - b).days < 32 for a, b in zip(ngay[:3], ngay[1:3])):
        return {"kieu": "thang", "ngay": ngay[0].day, "gio": gio}
    return None


def _lan_dung(bo_nao: str, nguoi_: str, cach: str) -> list[dict]:
    """Những câu trong chat đã làm theo cách làm này, mới nhất trước. Bản đã cất của một câu không phải một lần nhờ nữa."""
    ra, da = [], set()
    for t in kho.doc(bo_nao, """SELECT t.ma, t.luc, t.chu, t.cac_buoc, t.tra_loi_cho, n.chu hoi FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai JOIN tin n ON n.ma=t.tra_loi_cho
            WHERE h.nguoi=? AND h.loai<>'ban' AND t.vai='zero' AND t.trang_thai='xong' AND t.bi_sua=0 AND t.lan IS NULL AND instr(t.cac_buoc, ?)>0 ORDER BY t.so DESC LIMIT 60""", nguoi_, cach):
        if t["tra_loi_cho"] not in da and any(b["ten"] == "mcp__zero__mo_cach_lam" and b["trang_thai"] == "xong" and b["tham_so"].get("ma") == cach for b in json.loads(t["cac_buoc"])):
            da.add(t["tra_loi_cho"])
            ra.append(t)
    return ra


def sau_luot(l, trang_thai: str) -> None:
    if trang_thai != "xong" or l.nen or l.thu:
        return
    for ma in {b["tham_so"].get("ma") for b in l.buoc.values() if b["ten"] == "mcp__zero__mo_cach_lam" and b["trang_thai"] == "xong"}:
        if c := kho.mot(l.bo_nao, "SELECT * FROM cach_lam WHERE ma=? AND nguoi=? AND xoa=0", ma, l.nguoi["ma"]):
            tien_bo.chay_nen(xem_cach_lam(l.bo_nao, l.nguoi, c))


async def xem_cach_lam(bo_nao: str, n: dict, c: dict) -> None:
    """Chạy nền sau câu trả lời: việc này lặp có nhịp thì gợi ý đặt lịch, lặp nhiều và nhiều bước thì soạn thử thành quy trình. Mỗi cách làm chỉ nêu một lần."""
    lan = await asyncio.to_thread(_lan_dung, bo_nao, n["ma"], c["ma"])
    if l := nhip([datetime.fromisoformat(t["luc"]) for t in lan]):
        bang_viec.goi_y(bo_nao, n["ma"], f"Tự làm \"{c['ten']}\"", f"{lan[0]['hoi']}\n\nLàm theo cách làm đã lưu \"{c['ten']}\" (mở bằng mo_cach_lam, mã {c['ma']}). Ngày, tháng thì tính theo hôm nay.",
                        f"{n['ten']} đã nhờ việc này {len(lan)} lần, đều đặn {lich.bang_loi(l).lower()}. Bấm nhận thì từ nay tới giờ là tự làm.", "Việc lặp trong trò chuyện", khoa=f"lich {c['ma']}", lich=l)
    if len(lan) >= LAP_QT and len(re.findall(r"^\s*\d+[.)]", c["cac_buoc"], re.M)) >= 3 and bang_viec.che_do(bo_nao) == "chay":
        async with _khoa.setdefault(bo_nao, asyncio.Lock()):
            if not kho.mot(bo_nao, "SELECT 1 FROM quy_trinh WHERE nguon=?", f"zero {c['ma']}"):
                await soan_quy_trinh(bo_nao, n, c, lan)


# ---------- quy trình Zero tự đề xuất ----------
KHUON_QT = {"type": "object", "required": ["dang", "ten", "mo_ta", "buoc", "ca"], "properties": {
    "dang": {"type": "boolean", "description": "Việc này có từ ba bước rõ ràng trở lên, tách ra thì dễ kiểm hơn. Không thì false."}, "ten": {"type": "string"}, "mo_ta": {"type": "string"},
    "buoc": {"type": "array", "items": {"type": "object", "required": ["ten", "loai", "giao", "can_co"], "properties": {
        "ten": {"type": "string"}, "loai": {"type": "string", "enum": ["lam", "kiem", "duyet"]}, "giao": {"type": "string"}, "can_co": {"type": "array", "items": {"type": "string"}}}}},
    "ca": {"type": "array", "items": {"type": "object", "required": ["vao", "dung"], "properties": {
        "vao": {"type": "string", "description": "Đầu vào của ca này, chép từ một lần đã nhờ."}, "dung": {"type": "string", "description": "Kết quả phải có gì thì là đúng, lấy từ câu trả lời đã được dùng, xem được là đạt hay chưa."}}}}}}
LOI_QT = f"""\
Một việc đã được làm nhiều lần theo cùng một cách. Viết lại cách làm đó thành quy trình, và lấy các lần đã làm ra làm bài thử.
Bước lam: lời giao đủ để người chưa biết gì làm được. Bước kiem: chấm bước làm ngay trước, mỗi dòng can_co một tiêu chí xem được. Bước duyet: chỉ đặt trước chỗ gửi hay đăng ra ngoài.
Không thêm bước không có trong cách làm. Đầu vào từng lần (ngày, tên, tệp) không viết cứng vào bước. `ca`: đúng {SO_CA} ca khác nhau, thiếu thì lấy hết số đang có. Viết tiếng Việt, câu ngắn."""


async def soan_quy_trinh(bo_nao: str, n: dict, c: dict, lan: list[dict]) -> str:
    """Soạn bản nháp rồi chạy bài thử. Đúng hết thì tự bật, trượt thì để nháp kèm chỗ trượt cho người xem."""
    try:
        d = await dong_co.hoi_json(f"# Cách làm \"{c['ten']}\"\n{c['cac_buoc']}\n\n# Các lần đã làm\n" + "\n\n".join(f"## Người dùng nhờ\n{t['hoi'][:1500]}\n## Câu trả lời đã dùng\n{t['chu'][:1500]}" for t in lan[:SO_CA + 1]),
                                   LOI_QT, KHUON_QT, kho.goc, bo_nao=bo_nao)
        ca = [x for x in d["ca"] if x["vao"].strip() and x["dung"].strip()][:SO_CA]
        if not d["dang"] or not ca:
            return ""
        ten = d["ten"].strip()[:90] or c["ten"]
        q = quy_trinh.luu(bo_nao, n, f"{ten} (Zero soạn)" if quy_trinh.tim(bo_nao, ten) else ten, d["buoc"], d["mo_ta"], nguon=f"zero {c['ma']}", trang_thai="nhap", ca=json.dumps(ca, ensure_ascii=False))
    except Loi as e:  # lần nhờ sau sẽ thử lại
        nhat_ky.ghi(bo_nao, "Không soạn được quy trình", e.loi, loi=True)
        return ""
    await thu_quy_trinh(bo_nao, n, q["ma"])
    return q["ma"]


async def thu_quy_trinh(bo_nao: str, n: dict, ma: str) -> bool:
    """Mỗi ca chạy ba lần trên bản chép của thư mục làm việc, không gửi gì. Ca đầu tiên trượt là dừng, khỏi tốn thêm."""
    q, ket = quy_trinh.lay(bo_nao, ma), []
    for ca in q["ca"]:
        for i in range(SO_LAN):
            try:
                chu, buoc, _ = await luot.chay_thu(bo_nao, n, f"Làm lần lượt trọn các bước dưới đây, bước duyệt thì coi như đã được nhận, rồi trả lời bằng kết quả cuối.\n\n# Đầu vào\n{ca['vao']}\n\n# Các bước\n{q['mo_ta']}\n{quy_trinh.ke_buoc(bo_nao, q['buoc'])}")
                k = await hoc.cham_diem(ca["dung"], ca["vao"], chu, buoc, bo_nao=bo_nao)
            except Loi as e:
                k = {"dat": False, "vi_sao": e.loi}
            ket.append({"vao": ca["vao"][:200], "lan": i + 1, **{x: k[x] for x in ("dat", "vi_sao")}})
            if not k["dat"]:
                break
        if not ket[-1]["dat"]:
            break
    dat = bool(ket) and ket[-1]["dat"]
    if kho.ghi(bo_nao, "UPDATE quy_trinh SET ket_ca=?, trang_thai=? WHERE ma=? AND trang_thai='nhap'", json.dumps(ket, ensure_ascii=False), "dung" if dat else "nhap", ma):
        bao.gui(bo_nao, n["ma"], "ket_qua", f"Quy trình mới: {q['ten']}", f"Soạn từ việc hay nhờ. Thử {len(ket)} lần đều đúng nên đã bật." if dat else f"Soạn từ việc hay nhờ, thử chưa đạt nên chưa bật: {ket[-1]['vi_sao'] if ket else 'không có ca thử'}",
                viec=f"quy-trinh/{ma}")
    return dat


# ---------- rà 90 ngày ----------
def _dong(bo_nao: str, viec: str) -> dict:
    return kho.mot(bo_nao, "SELECT * FROM cd_viec WHERE viec=?", viec) or {"viec": viec, "sua_luc": "", "ra_moc": "", "ra_hoi": ""}


def _dat(bo_nao: str, viec: str, **cot) -> None:
    d = {**_dong(bo_nao, viec), **cot}
    kho.ghi(bo_nao, "INSERT OR REPLACE INTO cd_viec(viec, sua_luc, ra_moc, ra_hoi) VALUES(?,?,?,?)", viec, d["sua_luc"], d["ra_moc"], d["ra_hoi"])


def so_lieu(bo_nao: str, v: dict) -> dict:
    """Từ mốc rà trước: chạy mấy lần, mấy lần có ích (xong, có điều để nói, không bị sửa), tốn bao nhiêu."""
    r = {"chay": 0, "co_ich": 0, "tien": 0.0, "tu": _dong(bo_nao, v["ma"])["ra_moc"] or v["luc"]}
    for c in kho.doc(bo_nao, "SELECT c.ma, c.trang_thai, t.chu, t.bi_sua, t.vet FROM lan_chay c LEFT JOIN tin t ON t.ma=c.tin WHERE c.viec=? AND c.luc>=?", v["ma"], r["tu"]):
        tin = [c["vet"]] if not v["quy_trinh"] else [t["vet"] for t in kho.doc(bo_nao, "SELECT t.vet FROM qt_buoc b JOIN tin t ON t.hoi_thoai=b.hoi_thoai AND t.vai='zero' WHERE b.lan=?", c["ma"])]
        r["chay"] += 1
        r["co_ich"] += c["trang_thai"] == "xong" and not c["bi_sua"] and not (c["chu"] or "").strip().startswith(IM)
        r["tien"] += sum(json.loads(x).get("tien") or 0 for x in tin if x)
    return r | {"tien": round(r["tien"], 2)}


def ra_viec(bo_nao: str) -> None:
    """Việc lặp quá hạn rà thì hỏi còn cần không. Không ai trả lời thì việc vẫn chạy, hết một hạn nữa mới nhắc lại."""
    nay = theo_lich.dong_ho()
    for v in kho.doc(bo_nao, "SELECT * FROM viec WHERE bat=1 AND xoa=0 AND kieu='lam'"):
        d = _dong(bo_nao, v["ma"])
        if lich.mot_lan(json.loads(v["lich"])) or nay - datetime.fromisoformat(d["ra_hoi"] or d["ra_moc"] or v["luc"]).replace(tzinfo=None) < RA_SAU:
            continue
        _dat(bo_nao, v["ma"], ra_hoi=nay.isoformat(timespec="seconds"))
        s = so_lieu(bo_nao, v)
        bao.gui(bo_nao, v["nguoi"], "can_quyet", f"Còn cần việc \"{v['ten']}\" không?", f"Đã chạy {s['chay']} lần, {s['co_ich']} lần có ích. Chưa trả lời thì việc vẫn chạy.", viec=v["ma"])


def can_ra(bo_nao: str, nguoi_: str) -> list[dict]:
    return [{"kieu": "ra", "viec": v["ma"], "ten": v["ten"], **so_lieu(bo_nao, v)} for v in
            kho.doc(bo_nao, "SELECT v.* FROM viec v JOIN cd_viec d ON d.viec=v.ma WHERE v.nguoi=? AND v.xoa=0 AND v.bat=1 AND d.ra_hoi<>''", nguoi_)]


async def chay_nen() -> None:
    while True:
        for b in kho.moi_bo_nao():
            try:
                await asyncio.to_thread(ra_viec, b)
            except Exception:
                nhat_ky.log.exception("Rà việc lặp hỏng")
        await asyncio.sleep(3600)


@router.post("/api/bang-viec/viec/{ma}/ra")
def tra_loi_ra(ma: str, con_can: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    theo_lich._lay(b, n["ma"], ma)
    if not con_can:
        theo_lich.sua(b, n["ma"], ma, bat=False)
    _dat(b, ma, ra_moc=theo_lich.dong_ho().isoformat(timespec="seconds"), ra_hoi="")
    return {}


# ---------- việc nền xuống model nhẹ ----------
def da_sua(bo_nao: str, viec: str) -> None:
    """Đổi lời giao hay người làm thì mười lần tốt cũ không còn nói lên gì."""
    _dat(bo_nao, viec, sua_luc=kho.bay_gio())


def dang_nhe(bo_nao: str, viec: str) -> bool:
    """Mười lần chạy gần nhất đều xong, máy kiểm không ngờ gì, không bị sửa. Một lần hỏng là trở lại model chính cho tới khi đủ mười lần mới."""
    ds = kho.doc(bo_nao, """SELECT c.trang_thai, t.bi_sua, json_extract(t.kiem, '$.ket_qua') kiem FROM lan_chay c LEFT JOIN tin t ON t.ma=c.tin
        WHERE c.viec=? AND c.luc>? AND c.trang_thai<>'dang' ORDER BY c.rowid DESC LIMIT ?""", viec, _dong(bo_nao, viec)["sua_luc"], TOT_LIEN)
    return len(ds) == TOT_LIEN and all(c["trang_thai"] == "xong" and not c["bi_sua"] and c["kiem"] != "con_nghi" for c in ds)


def ten_nhe(bo_nao: str, v: dict) -> str:
    """Tên model nhẹ việc này đang chạy, cho thẻ việc. Trống là model chính."""
    from . import model
    c = model.cac_may(bo_nao)[0]
    if lich.mot_lan(json.loads(v["lich"])) or c["may"] not in ("claude", "claude_api") or c["model"] not in NHE or not dang_nhe(bo_nao, v["ma"]):
        return ""
    return next(m["ten"] for m in model.CLAUDE if m["ma"] == NHE[c["model"]])


def model_nhe(l, chinh: dict) -> str:
    """Model nhẹ hơn cho lượt này, trống là dùng model chính. Bước kiểm của quy trình luôn dùng model chính."""
    if not l.goc.lan or l.kiem or chinh["may"] not in ("claude", "claude_api") or chinh["model"] not in NHE:
        return ""
    b = quy_trinh._cua_luot(l.bo_nao, l.goc.lan, l.goc.hoi_thoai)
    return "" if b and b["buoc"]["loai"] == "kiem" or not dang_nhe(l.bo_nao, theo_lich.cua_lan(l.bo_nao, l.goc.lan)["ma"]) else NHE[chinh["model"]]


# ---------- công cụ Zero gọi ----------
CONG_CU = [
    mt.Tool(name="dat_muc_tieu", description=(
        "Đặt hoặc sửa một mục tiêu theo dõi: cứ tới giờ thì xem một nguồn, có điều đáng nói mới đưa thành gợi ý kèm lời giao soạn sẵn, không có thì im. Dùng khi người dùng bảo 'theo dõi', 'để ý giúp', 'có gì thì báo'. "
        "Chỉ xem, không tự làm gì. Cần làm một việc đều đặn thì dùng dat_viec. Một trang web thì dùng canh_trang. Xoá, tắt thì dùng bo_viec, sua_viec như việc thường."),
        inputSchema={"type": "object", "required": ["ten", "nguon", "dang_noi", "lich"], "properties": {
            "ten": {"type": "string", "description": "Tên ngắn."}, "nguon": {"type": "string", "description": "Xem ở đâu: tệp nào, ứng dụng nào, trang nào. Đủ để người chưa đọc hội thoại này tìm ra."},
            "dang_noi": {"type": "string", "description": "Điều gì xảy ra thì đáng nói, có ngưỡng nếu người dùng nêu."}, "lich": lich.KHUON, "chuyen_gia": {"type": "string", "description": "Chuyên gia phụ trách. Trống là Zero."},
            "phong": {"type": "string", "description": "Tên phòng Team lo mục tiêu này, chỉ khi người dùng nêu. Gợi ý được nhận thì cả phòng đó làm."}, "ma": {"type": "string", "description": "Mã mục tiêu cần sửa. Trống là đặt mới."}}}),
    mt.Tool(name="neu_goi_y", description=(
        "Đưa một việc nên làm vào phần Gợi ý ở trang Việc, người dùng bấm mới chạy. Dùng khi đang theo dõi mà thấy điều đáng nói, hoặc khi người dùng bảo ghi lại để quyết sau. Không dùng thay cho việc người dùng vừa bảo làm."),
        inputSchema={"type": "object", "required": ["ten", "loi_giao", "vi_sao"], "properties": {
            "ten": {"type": "string", "description": "Tên việc nên làm, bắt đầu bằng động từ."}, "loi_giao": {"type": "string", "description": "Lời giao đủ để người chưa đọc gì làm được ngay."},
            "vi_sao": {"type": "string", "description": "Bằng chứng vừa đọc được: con số, câu chữ, ngày giờ. Hai câu."}, "nguon": {"type": "string", "description": "Thấy ở đâu: tên tệp, ứng dụng."},
            "chuyen_gia": {"type": "string", "description": "Ai nên làm. Trống là người đang làm việc này."},
            "khoa": {"type": "string", "description": "Dấu riêng của chuyện này để không nêu hai lần, như mã đơn kèm loại chuyện: 'don 1042 tre'. Cùng một chuyện thì lần nào cũng phải ra cùng một dấu."}}}),
]
NHAN = {"dat_muc_tieu": ("Đặt mục tiêu theo dõi", "ten"), "neu_goi_y": ("Gợi ý một việc", "ten")}
GHI = {"dat_muc_tieu", "neu_goi_y"}


def goi(l, ten: str, a: dict) -> str:
    if l.thu:
        return quyen.CHAY_THU
    if ten == "neu_goi_y":
        return _neu_goi_y(l, a)
    if l.goc.nen:
        raise Loi("Đang chạy nền nên không đặt thêm việc.")
    return dat_muc_tieu(l, a)
