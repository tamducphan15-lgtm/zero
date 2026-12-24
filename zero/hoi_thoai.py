"""Hội thoại và tin nhắn."""
import json
import re

from . import cach_lam, hoc, kho, luot, telegram, viec_dai
from . import nguoi as nguoi_
from .loi import Loi
from .mang import cong_su

TEN_TRONG = "Hội thoại mới"


def danh_sach(bo_nao: str, nguoi: str, tim: str = "", chuyen_gia: str = "") -> list[dict]:
    """Các cuộc với Zero, hay với một chuyên gia. Tìm ở chỗ Zero thì thấy cả cuộc với chuyên gia, kèm tên người đó."""
    lenh = """SELECT h.ma, h.ten, h.luc, ifnull(c.ten, '') chuyen_gia, EXISTS(SELECT 1 FROM tin WHERE hoi_thoai=h.ma AND trang_thai='dang') dang_chay
        FROM hoi_thoai h LEFT JOIN chuyen_gia c ON c.ma=h.chuyen_gia WHERE h.nguoi=? AND h.an=0 AND h.loai=''"""
    tham = [nguoi]
    if chuyen_gia or not tim.strip():
        lenh += " AND h.chuyen_gia=?"
        tham.append(chuyen_gia)
    if tim.strip():
        lenh += """ AND (instr(bo_dau(h.ten), ?)>0 OR EXISTS(SELECT 1 FROM tin WHERE hoi_thoai=h.ma AND instr(bo_dau(chu), ?)>0))"""
        tham += [kho.bo_dau(tim.strip())] * 2
    return [{**h, "ten": h["ten"] or TEN_TRONG, "dang_chay": bool(h["dang_chay"])}
            for h in kho.doc(bo_nao, lenh + " ORDER BY h.luc DESC, h.rowid DESC", *tham)]


def tao(bo_nao: str, nguoi: str, chuyen_gia: str = "", loai: str = "", ten: str = "") -> str:
    ma = kho.ma_moi()
    kho.them(bo_nao, "hoi_thoai", ma=ma, nguoi=nguoi, chuyen_gia=chuyen_gia, loai=loai, ten=ten, luc=kho.bay_gio())
    return ma


# Cuộc của mình, phòng Team mình ở, và phiên riêng làm phần việc của phòng đó. Ba dấu hỏi là cùng một người.
_DUOC = "(h.nguoi=? AND h.loai<>'team' OR h.ma IN (SELECT phong FROM phong_nguoi WHERE nguoi=?) OR h.ma IN (SELECT c.con FROM phong_con c JOIN phong_nguoi n ON n.phong=c.phong WHERE n.nguoi=?))"


def lay(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = kho.mot(bo_nao, f"SELECT * FROM hoi_thoai h WHERE ma=? AND {_DUOC}", ma, nguoi, nguoi, nguoi)
    if not h:
        raise Loi("Không có hội thoại này.", ma=404)
    return h


def doi(bo_nao: str, nguoi: str, ma: str, **cot) -> None:
    if lay(bo_nao, nguoi, ma)["loai"] == "team":
        raise Loi("Đổi tên hay bỏ phòng thì làm ở trang Team.", ma=409)
    kho.sua(bo_nao, "hoi_thoai", ma, **cot)


def mo(bo_nao: str, nguoi: str, ma: str) -> dict:
    h = lay(bo_nao, nguoi, ma)
    return {"ma": ma, "ten": h["ten"] or TEN_TRONG, "chuyen_gia": cong_su.gon(bo_nao, h["chuyen_gia"]), "loai": h["loai"], "dau": luot.dau(bo_nao, ma), "tin": tin_ra(bo_nao, *kho.doc(bo_nao, "SELECT * FROM tin WHERE hoi_thoai=? ORDER BY so", ma)),
            "the": [the_ra(t) for t in kho.doc(bo_nao, "SELECT * FROM the WHERE hoi_thoai=? ORDER BY rowid", ma)]}


def tin_ra(bo_nao: str, *tin: dict) -> list[dict]:
    ma = [t["ma"] for t in tin]
    bai, dai, cach = hoc.cua_tin(bo_nao, ma), viec_dai.cua_tin(bo_nao, ma), cach_lam.cua_tin(bo_nao, ma)
    ai = {m: cong_su.gon(bo_nao, m) for t in tin if (m := json.loads(t["vet"]).get("ai"))}
    ten = {n["ma"]: n["ten"] for n in nguoi_.danh_sach()} if any("nguoi" in json.loads(t["vet"]) for t in tin) else {}
    return [{**_mot_tin(t), "nguoi": ten.get(json.loads(t["vet"]).get("nguoi"), ""), "ai": ai.get(json.loads(t["vet"]).get("ai")), "bai_hoc": bai.get(t["ma"], []), "dai": dai.get(t["ma"]), "hoi_luu": cach.get(t["ma"]), "sua_cach": json.loads(t["vet"]).get("sua_cach")} for t in tin]


def _mot_tin(t: dict) -> dict:
    """Tin đang chạy để trống chữ và bước: luồng sự kiện phát lại từ đầu sẽ dựng đủ."""
    dang = t["trang_thai"] == "dang"
    return {"ma": t["ma"], "vai": t["vai"], "chu": "" if dang else t["chu"], "buoc": [] if dang else json.loads(t["cac_buoc"]),
            "trang_thai": t["trang_thai"], "loi": t["loi"], "ms": t["ms"], "luc": t["luc"], "tep": json.loads(t["tep"]), "tra_loi_cho": t["tra_loi_cho"],
            "mang": {} if dang else json.loads(t["vet"]).get("mang", {}),
            "kiem": json.loads(t["kiem"]) if t["kiem"] and not dang else None,
            "theo_lich": json.loads(t["vet"]) if t["lan"] and t["vai"] == "nguoi" else None}


def the_ra(t: dict) -> dict:
    het = t["trang_thai"] == "cho_muon" and t["luc"] < luot.moc_the()
    return {**{k: t[k] for k in ("ma", "tin", "nhan", "cong_cu", "trang_thai", "buoc", "luc")}, "tham_so": json.loads(t["tham_so"]), **({"trang_thai": "het_han"} if het else {})}


def lay_tin(bo_nao: str, nguoi: str, ma: str) -> dict:
    t = kho.mot(bo_nao, "SELECT t.* FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.ma=? AND " + _DUOC, ma, nguoi, nguoi, nguoi)
    if not t:
        raise Loi("Không có tin này.", ma=404)
    return t


def them_tin(bo_nao: str, hoi_thoai: str, vai: str, chu: str = "", tep: list | None = None, tra_loi_cho: str | None = None,
             lan: str | None = None, vet: dict | None = None, tg: dict | None = None) -> dict:
    """`tg`: {chat, so} khi câu trả lời này phải gửi về Telegram, `so` là các tin nhắn tới đã gom thành câu hỏi."""
    ma, luc = kho.ma_moi(), kho.bay_gio()
    with kho.mo(bo_nao) as con:
        con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, tep, trang_thai, luc, tra_loi_cho, lan, vet) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (ma, hoi_thoai, vai, chu, json.dumps(tep or [], ensure_ascii=False), "xong" if vai == "nguoi" else "dang", luc, tra_loi_cho, lan, json.dumps(vet or {})))
        con.execute("UPDATE hoi_thoai SET luc=? WHERE ma=?", (luc, hoi_thoai))
        if tg:
            telegram.ghi_cung(con, tg, ma)
    return kho.mot(bo_nao, "SELECT * FROM tin WHERE ma=?", ma)


def ten_tu_cau(chu: str) -> str:
    dong = re.sub(r"\s+", " ", next((d for d in chu.splitlines() if d.strip()), "")).strip(" .,:;-")
    if len(dong) > 60:
        ngan = dong[:60].rsplit(" ", 1)[0]
        dong = (ngan if len(ngan) > 30 else dong[:60]) + "…"
    return dong[:1].upper() + dong[1:]


_THAY = re.compile(r"\A\*[^*\n]+ nên (?:câu|việc) này [^*\n]+\.\*\n\n|\n\n\*[^*\n]+ nên việc này [^*\n]+\.\*\Z")  # dòng báo model dự phòng: model đọc lại thì bắt chước


def ke_lai(bo_nao: str, hoi_thoai: str, truoc: str = "", bo: str = "") -> str:
    """Chép hội thoại (tới trước một tin, nếu có) thành chữ, bỏ tin `bo`. Quá 40.000 chữ thì giữ phần gần nhất."""
    ra, dai = [], 0
    for t in kho.doc(bo_nao, """SELECT vai, chu, vet ->> '$.ai' ai, vet ->> '$.nguoi' nguoi, tra_loi_cho FROM tin WHERE hoi_thoai=? AND chu<>'' AND trang_thai<>'dang' AND ma<>?
            AND so<ifnull((SELECT so FROM tin WHERE ma=?), 1e18) ORDER BY so DESC""", hoi_thoai, bo, truoc):
        dai += len(t["chu"])
        if dai > 40_000:
            break
        ai = (t["nguoi"] and (kho.mot("", "SELECT ten FROM nguoi WHERE ma=?", t["nguoi"]) or {}).get("ten") or "Người dùng") if t["vai"] == "nguoi" else cong_su.ten(bo_nao, t["ai"]) or "Zero"
        ra.append(ai + (" (vừa trả lời chính câu đang hỏi)" if bo and t["tra_loi_cho"] == bo else "") + ": " + _THAY.sub("", t["chu"]))
    return "\n\n".join(reversed(ra))


def tim_cho_model(bo_nao: str, nguoi: str, tu_khoa: str, ma: str, tru: str) -> str:
    if ma:
        h = lay(bo_nao, nguoi, ma)
        return f"# {h['ten']} ({h['luc'][:10]})\n\n" + ke_lai(bo_nao, ma)
    tu = kho.bo_dau(tu_khoa).split()
    if not tu:
        return "Cần vài từ khoá."
    dk = " AND ".join(["instr(bo_dau(t.chu), ?)>0"] * len(tu))
    thay = kho.doc(bo_nao, f"""SELECT t.chu, t.vai, t.luc, h.ten, h.ma FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai
        WHERE h.nguoi=? AND h.ma<>? AND h.an=0 AND h.loai<>'nen' AND {dk} ORDER BY t.so DESC LIMIT 12""", nguoi, tru, *tu)
    if not thay:
        return "Không tìm thấy. Thử ít từ hơn hoặc từ khác."
    return "\n\n".join(f"[hội thoại {t['ma']} \"{t['ten']}\", {t['luc'][:16].replace('T', ' ')}] "
                       f"{'Người dùng' if t['vai'] == 'nguoi' else 'Zero'}: {_quanh(t['chu'], tu[0])}" for t in thay)


def _quanh(chu: str, tu: str) -> str:
    i = max(kho.bo_dau(chu).find(tu) - 200, 0)
    return ("…" if i else "") + chu[i:i + 600] + ("…" if len(chu) > i + 600 else "")
