"""Tạo chatbot một mạch: chọn nơi trực, bot nói gì, thử, nối kênh, bật. Chỉ giữ chỗ đang làm dở và ghép ba thứ đã có: kênh (`khach.py`), tài liệu trong một việc của thư mục trợ lý (`viec_khach.py`) hay của một chuyên gia ở cách cũ (`cong_su.py`), bot (`bot_khach.py`)."""
import re
from collections import defaultdict
from pathlib import Path

from fastapi import APIRouter, Body, Depends

from .. import ghi_chu, kho, kiem_khach, nhat_ky, so_gia, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from . import bot_khach, cong_su, khach, thu_muc, viec_khach

router = APIRouter(prefix="/api/tao-chatbot")
# Đang làm dở tới đâu, một bản cho cả bộ não, ở kh_dat: {loai, kenh, kenh_them, bot, lap, dien, tep, thu}. lap: bot do chính mạch này lập. kenh_them: các Trang nối cùng lúc, cùng về bot đó. dien: các ô về tiệm. tep: tệp Zero đã viết từ các ô đó.
O_TIEM = (("ban", "Bảng giá"), ("gio", "Giờ mở cửa"), ("dia_chi", "Địa chỉ"), ("giao", "Giao hàng"), ("khac", "Khách hay hỏi gì nữa"))


def _dang_tao(b: str) -> dict:
    """Bản dở, bỏ thứ không còn, kèm bước phải làm tiếp: 1 chọn nơi trực, 2 bot nói gì, 3 thử, 4 nối kênh, 5 bật. Thấy bot nói đúng giá tiệm mình rồi thì mới có sức qua chỗ nối khó."""
    t = khach.dat(b, "tao_bot") or {}
    k = t.get("kenh") and kho.mot(b, "SELECT ma, loai, ten, bot FROM kh_kenh WHERE ma=? AND xoa=0", t["kenh"])
    x = t.get("bot") and kho.mot(b, "SELECT ma, ten FROM bk_bot WHERE ma=? AND xoa=0", t["bot"])
    t = {**t, "kenh": k["ma"] if k else "", "bot": x["ma"] if x else ""}
    buoc = 1 if not (t.get("loai") or k) else 2 if not x else 3 if not t.get("thu") else 4 if not k else 5
    return {**t, "buoc": buoc, "ten_kenh": k["ten"] if k else "", "co_san": bool(x) and t.get("lap") != x["ma"], "dang_do": bool(t.get("loai") or k or x)}


@router.get("")
def _xem_tao(n: dict = Depends(ai), b: str = Depends(bo)):
    return _dang_tao(b) if cong_su.la_quan_ly(b, n) else {"buoc": 1, "dang_do": False}  # nhân viên không thấy thư mục của Chủ


@router.put("", dependencies=[Depends(cong_su.quan)])
def _dat_tao(t: dict = Body(), b: str = Depends(bo)):
    """Ghi lại một bước. Đổi nơi trực thì kênh của nơi cũ bỏ ra khỏi mạch, kênh đó vẫn còn nối."""
    cu = khach.dat(b, "tao_bot") or {}
    moi = {k: t[k] for k in ("loai", "kenh", "kenh_them", "bot", "thu") if k in t}
    if moi.get("kenh"):
        h = khach._lay_kenh(b, moi["kenh"])
        moi |= {"loai": h["loai"], "kenh_them": [str(x) for x in moi.get("kenh_them") or []]}
    elif "loai" in moi and moi["loai"] != cu.get("loai"):
        if moi["loai"] not in khach.cac_kenh():
            raise Loi("Không có loại kênh này.", ma=404)
        moi |= {"kenh": "", "kenh_them": []}
    khach.ghi_dat(b, "tao_bot", cu | moi)
    return _giao_kenh(b)


def _gach(chu: str) -> str:
    """Mỗi dòng một gạch đầu dòng: chỗ đọc bảng giá nhờ đó biết đâu là tên mục, đâu là món."""
    return "\n".join("- " + re.sub(r"^[-*•]\s+", "", d.strip()) for d in kiem_khach.SO_NGUON.sub("", chu).splitlines() if d.strip())


def _giao_kenh(b: str) -> dict:
    """Đủ cả bot lẫn kênh thì bot trực các kênh đó ngay. Bot mới còn tắt nên chưa soạn gì."""
    if (r := _dang_tao(b))["bot"] and r["kenh"]:
        for k in (r["kenh"], *r.get("kenh_them", [])):
            kho.ghi(b, "UPDATE kh_kenh SET bot=? WHERE ma=? AND xoa=0", r["bot"], k)
    return r


@router.delete("", dependencies=[Depends(cong_su.quan)])
def _bo_tao(b: str = Depends(bo)):
    khach.ghi_dat(b, "tao_bot", {})
    return {}


def _ten_tep(goc: Path, cho: str, shop: str) -> str:
    ten = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", f"Thông tin {shop}").strip(". ")
    return next(d for i in range(1, 1000) if not (goc / (d := f"{cho}/{ten}{f' {i}' if i > 1 else ''}.md")).exists())


def _viet_tep(p: Path, shop: str, dien: dict[str, str]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"---\nghi chú: Bot đọc tệp này để trả lời khách. Đừng ghi chuyện trong nhà ở đây.\n---\n# {shop}\n" + "".join(f"\n## {ten}\n{_gach(dien[k])}\n" for k, ten in O_TIEM if dien[k]), "utf-8")


@router.post("/tep", dependencies=[Depends(cong_su.quan)])
def _them_tep(duong: str = can(), b: str = Depends(bo)):
    """Tệp vừa thả vào `_du-lieu/` của việc trong mạch này: ghi vào mục Nguồn, để Zero cũng biết lấy giá ở đó."""
    viec = viec_khach.cua(b, bot_khach.lay(b, _dang_tao(b)["bot"]))
    if duong not in viec_khach.cac_tep(b, viec):
        raise Loi("Bot chưa đọc được loại tệp này.", "Dùng Word, Excel, PDF, csv hoặc tệp chữ.")
    viec_khach.ghi_nguon(b, viec, Path(duong).stem, duong)
    return {}


@router.post("/bot", dependencies=[Depends(cong_su.quan)])
def _tao_mot_mach(t: dict = Body(), b: str = Depends(bo)):
    """Bước 2: từ mấy ô về tiệm thành một tệp thông tin và một bot đọc tệp đó. Quay lại sửa thì ghi đè đúng tệp và bot đó. Tệp chỉ có chữ người vừa viết cho khách đọc."""
    dang, shop = khach.dat(b, "tao_bot") or {}, str(t.get("shop") or "").strip()[:80]
    dien = {k: str(t.get(k) or "").strip()[:6000 if k == "ban" else 1000] for k, _ in O_TIEM}
    cg, nen = str(t.get("chuyen_gia") or ""), thu_muc.cua_bo_nao(b)
    if not shop:
        raise Loi("Chưa ghi tên tiệm.", "Bot viết câu trả lời theo giọng của tiệm này.")
    if not cg and not any(dien.values()) and not (nen and (t.get("viec") not in (None, "", "moi") or t.get("co_tep"))):
        raise Loi("Bot chưa có gì để nói.", f"Viết ít nhất vài món kèm giá, hoặc {'thêm tệp bảng giá' if nen else 'chọn một chuyên gia đã có tài liệu'}.")
    x = dang.get("lap") and dang["lap"] == dang.get("bot") and kho.mot(b, "SELECT * FROM bk_bot WHERE ma=? AND xoa=0", dang["bot"])  # chỉ ghi đè bot do chính mạch này lập
    goc = kho.thu_muc_tep(b)
    if nen:
        viec = viec_khach.chon(b, str(t.get("viec") or "moi"))
        if any(dien.values()):
            tep = dang["tep"] if x and str(dang.get("tep")).startswith(viec + "/") else _ten_tep(goc, f"{viec}/_du-lieu", shop)
            _viet_tep(goc / tep, shop, dien)
            viec_khach.ghi_nguon(b, viec, "Thông tin tiệm", tep)
            dang |= {"tep": tep}
    elif not cg:
        ten_cg = next(t_ for i in range(1, 1000) if not cong_su.tim(b, t_ := f"Tư vấn {shop}"[:50] + (f" {i}" if i > 1 else "")))  # không mượn chuyên gia trùng tên: tài liệu riêng của người đó sẽ tới tay bot
        cg = x["chuyen_gia"] if x and dang.get("tep") else cong_su.them(b, ten_cg, "Trả lời khách của tiệm.", bot_khach.VAI_SAN)
        tep = dang.get("tep") if x and dang.get("tep") else ""
        tep = tep or _ten_tep(goc, "Tài liệu", shop)
        _viet_tep(goc / tep, shop, dien)
        tai_lieu.them(b, cg, tep)
        dang |= {"tep": tep}
    than = {"ten": str(t.get("ten") or "").strip() or f"Bot {shop}"[:60], **({"dat": {"shop": shop, "viec": viec}} if nen else {"chuyen_gia": cg, "dat": {"shop": shop}})}
    if x:
        kho.sua(b, "bk_bot", x["ma"], **bot_khach._chuan(b, than, bot_khach._mo(x)))
        ma = x["ma"]
    else:
        ma = kho.ma_moi()
        kho.them(b, "bk_bot", ma=ma, luc=kho.bay_gio(), **bot_khach._chuan(b, than, None))
        nhat_ky.ghi(b, "Thêm bot khách", than["ten"])
    khach.ghi_dat(b, "tao_bot", dang | {"bot": ma, "lap": ma, "dien": {**dien, "shop": shop, "ten": than["ten"], "viec": viec if nen else "", "chuyen_gia": "" if dang.get("tep") and not t.get("chuyen_gia") else cg}, "thu": False})
    return _giao_kenh(b)


@router.post("/xong", dependencies=[Depends(cong_su.quan)])
async def _xong_tao(b: str = Depends(bo)):
    """Bước 5: bot bắt đầu soạn sẵn cho khách ở các kênh đã giao."""
    r = _dang_tao(b)
    if not r["bot"] or not r["kenh"]:
        raise Loi("Chưa có bot nào để bật." if not r["bot"] else "Chưa nối kênh nên bot chưa có chỗ trực.", ma=409)
    await bot_khach._sua(r["bot"], {"che_do": "soan"}, b)
    khach.ghi_dat(b, "tao_bot", {})
    return {"bot": r["bot"], "kenh": r["kenh"]}


# ---------- điền hộ ----------
def _dong_trang(chu: str) -> list[str]:
    """Các dòng của một ghi chú Wiki, bỏ phần đầu trang, số nguồn, phần nguồn, mục "Liên quan", "Mâu thuẫn" và ý đã gạch."""
    ra, phu = [], False
    for d in ghi_chu.CHAN.sub("", ghi_chu.tach_dau(chu)[1]).split("\n"):
        if d.startswith("#"):
            phu = d.strip() in ghi_chu.PHU
        d = " ".join(bot_khach.NOI_WIKI.sub(r"\1", ghi_chu.nfc(d)).split())
        if d and not phu and not re.match(r"[-*] ~~", d):
            ra.append(d)
    return ra


O_CUA = {"giờ mở cửa": "gio", "địa chỉ": "dia_chi", "giao hàng": "giao", "khuyến mãi": "khac", "đặt bàn": "khac", "thanh toán": "khac", "chỗ để xe": "khac", "món và dị ứng": "khac", "đổi trả": "khac"}  # chuyện khách hay hỏi → ô nào ở bước 2
_DAN_NHAU = re.compile(r"\b(xin loi|goi y|bao gia|nghe het|khach neu|khi khach|hoi truoc|nhan vien)\b")  # câu dặn người làm cách tiếp khách, không phải câu nói với khách
_CHUYEN_BAN = re.compile(r"\b(ban thu|thu ban|ket qua|so voi (?:tuan|thang|hom)|doanh thu|ban chay|chay thu|hieu qua)\b|(?<!mua )(?<!lay )\b(?:them|tang|giam) \d+ (?:ly|phan|cai|don|khach|luot)\b")  # số liệu tiệm tự xem, không phải lời mời khách
def _gop_gia(ghi: list[tuple[str, dict[str, tuple[str, float]], str]]) -> list[dict]:
    """Giá của một món ghi ở nhiều nơi: [{chu, tu}], mỗi phần tử là một cách hiểu. Một phần tử là mọi nơi nói như nhau, hay bù cỡ cho nhau; từ hai trở lên là có nơi ghi khác, phải hỏi người.
    `ghi`: (tên, {cỡ: (chữ gọi cỡ, giá)}, nơi ghi)."""
    ra, gop = {}, []
    for ten, co, tu in ghi:  # cỡ vừa một dòng, cỡ lớn một dòng ở cùng một trang là một lời
        if gop and gop[-1][2] == tu and all(gop[-1][1].get(k, v)[1] == v[1] for k, v in co.items()):
            gop[-1][1].update(co)
        else:
            gop.append((ten, dict(co), tu))
    ghi = gop
    for ten, co, tu in ghi:
        if "" in co and any(co[""][1] in {g for k, (_, g) in khac.items() if k} for _, khac, _ in ghi if "" not in khac):
            continue  # "Muối Mây 39.000" cạnh bảng có cỡ vừa 39.000: cùng một giá
        het = dict(co)
        for _, khac, _ in ghi:
            for k, v in khac.items():
                if k and "" not in het:
                    het.setdefault(k, v)
        thu = sorted(het, key=lambda k: list(so_gia._TEN_CO).index(k) if k in so_gia._TEN_CO else 9)
        chu = f"{ten}: " + ", ".join(f"{het[k][0]} {bot_khach.tien_viet(het[k][1])}".strip() for k in thu)
        ra.setdefault(tuple((k, het[k][1]) for k in thu), {"chu": chu, "tu": tu})
    return list(ra.values())


def _trai_so(a: str, b: str) -> bool:
    """Hai câu cho khách nói cùng một điều (phí giao, giờ mở, giờ đóng) mà khác số. Phí theo hai quãng đường khác nhau thì không trái."""
    km = [set(re.findall(r"(\d+(?:[.,]\d+)?)\s?km", c, re.I)) for c in (a, b)]
    x, y = ({s.khoa: s.gia for s in [*so_gia.gio_trong_dong(c, "Giờ mở cửa" if so_gia.cac_gio(c) else ""), *(s for s in so_gia.phi_trong_dong(c, "Phí giao") if not (km[0] and km[1] and km[0] != km[1]))]} for c in (a, b))
    return any(x[k] != y[k] for k in x.keys() & y.keys())


TRAN_O = {"gio": 2, "dia_chi": 2, "giao": 4, "khac": 8}


def _ten_shop(b: str) -> str:
    return (kho.mot(b, "SELECT dat ->> '$.shop' shop FROM bk_bot WHERE xoa=0 ORDER BY rowid LIMIT 1") or kho.mot("", "SELECT ten shop FROM bo_nao WHERE ma=?", b))["shop"]


@router.get("/dien-ho", dependencies=[Depends(cong_su.quan)])
def _dien_ho(b: str = Depends(bo)):
    """Chữ để sẵn trong các ô, lấy từ điều Zero đã biết về tiệm, cho người soát rồi mới lưu. 
    Chuyện trong nhà thì không lấy: dòng nào có dấu hiệu thì bỏ dòng đó cùng chỗ nó nói tới (`kiem_khach.loc_dong`), dòng còn lại vẫn phải nói đúng chuyện khách hay hỏi. `bo`: mỗi ô, trang nào có dòng chưa lấy và vì sao. `lech`: hai nơi ghi hai giá, hai phí, hai giờ thì không để cái nào vào ô, người chọn một."""
    if thu_muc.cua_bo_nao(b):  # bot ở thư mục trợ lý đọc thẳng tài liệu của việc, không có gì phải chép sang ô
        return {"shop": _ten_shop(b), "o": {}, "bo": {}, "lech": []}
    ghi_chu.dong_bo(b)
    goc = ghi_chu.goc_tep(b)
    trang = [(h["ten"], h["duong"], "\n".join(_dong_trang(ghi_chu._thu_doc(goc / h["duong"]) or ""))) for h in kho.doc(b, "SELECT ten, duong FROM ghi_chu WHERE duong LIKE ? ORDER BY duong", ghi_chu.WIKI + "/%")]
    for x in kho.doc(b, "SELECT DISTINCT chuyen_gia FROM bk_bot WHERE xoa=0"):  # tài liệu đang giao cho bot khác
        tep: dict[str, str] = {}
        for d in tai_lieu._cac_doan(b, x["chuyen_gia"]):
            if not d["duong"].startswith(ghi_chu.WIKI + "/"):
                tep[d["ten"]] = f"{tep.get(d['ten'], '')}\n{d['chu']}"
        trang = [*((ten, "", chu) for ten, chu in tep.items()), *trang]
    goi, cua = defaultdict(set), []  # tệp Bảng giá và trang Wiki Bảng giá trùng tên thì phải gọi cho rõ là cái nào
    sach, o, bo_, lech = [], {}, {}, []  # lech: chỗ hai nơi ghi khác nhau, để người chọn một: [{o, ten, chon: [{chu, tu}]}]
    for ten, duong, chu in trang:
        giu, thoi = kiem_khach.loc_dong(ten, bot_khach.NOI_WIKI.sub(r"\1", chu))
        sach.append((ten, "\n".join(giu)))
        goi[ten].add("Wiki" if duong else "tệp")
        cua.append(f"{'Wiki' if duong else 'tệp'} {ten}")
        hoi = kiem_khach.khach_hay_hoi(ten)
        if thoi and duong and not kiem_khach.chuyen_trong_nha(ten) and (cho := "ban" if "giá bán" in hoi else next((O_CUA[h] for h in hoi if h in O_CUA), "")):  # trang mang tên chuyện khách hay hỏi mà không lấy đủ: phải nói ra
            bo_.setdefault(cho, []).append({"ten": ten, "duong": duong, "vi_sao": thoi[0][1], "so": len(thoi), "ca": not giu})

    tu_cua: dict[str, str] = {}

    def them(cho: str, dong: str, tu: str) -> None:
        x, chu = o.setdefault(cho, {"chu": [], "tu": []}), set(kiem_khach.gon(dong).split())
        cu = [set(kiem_khach.gon(d).split()) for d in x["chu"]]
        if cho in ("gio", "giao") and (trai := next((d for d in x["chu"] if _trai_so(d, dong)), None) or (nhom := next((n for n in lech if n["o"] == cho and any(_trai_so(c["chu"], dong) for c in n["chon"])), None))):
            if isinstance(trai, str):
                nhom = {"o": cho, "ten": "Giờ mở cửa" if cho == "gio" else "Giao hàng", "chon": [{"chu": trai, "tu": tu_cua.get(trai, tu)}]}
                x["chu"].remove(trai)
                lech.append(nhom)
            if all(kiem_khach.gon(c["chu"]) != kiem_khach.gon(dong) for c in nhom["chon"]):
                nhom["chon"].append({"chu": dong, "tu": tu})
            return
        trung = any(chu == c if cho == "ban" else len(chu & c) >= 0.7 * min(len(chu), len(c)) for c in cu)  # một ý ghi ở hai trang thì lấy một
        if not trung and len(x["chu"]) < TRAN_O.get(cho, 60):
            x["chu"].append(dong)
            tu_cua[dong] = tu
            x["tu"] += [tu] if tu not in x["tu"] else []
    mon, gia_mon, ghi_gia = [], {}, {}
    for i, (ten, chu) in enumerate(sach):
        for m in kiem_khach.doc_nguon(chu).mon if "giá bán" in kiem_khach.khach_hay_hoi(ten) else ():  # chỉ trang mang tên bảng giá, thực đơn
            if m.hang and m.gia:
                mon.append(" ".join(m.tu))
                gia_mon.setdefault(frozenset(m.tu), set()).update(m.gia)
                ten_mon = kiem_khach._CO_CUOI.sub("", m.ten).strip(" :,(-") or m.ten
                doc = {so_gia.ten_co(x.co): x.gia for x in so_gia.gia_trong_dong(m.dong, so_gia.SoMon({ten_mon: ten_mon}))} if len(m.cot) < 2 else {}
                co_ten = m.cot if len(m.cot) > 1 else doc or {"": m.gia[0]}
                ghi_gia.setdefault(kiem_khach.gon(ten_mon), []).append((ten_mon, {next(iter(kiem_khach.cac_co(c)), kiem_khach.gon(c)): (c.lower(), g) for c, g in co_ten.items()}, cua[i] if len(goi[ten]) > 1 else ten))
    dan = [("điều đã dặn Zero", f"{d['ten']}: {d['chu']}" if d["ten"] else d["chu"]) for d in bot_khach._dieu_tiem(b, "") if d["loai"] in bot_khach.CHO_KHACH]
    so_mon = so_gia.SoMon({v[0][0]: v[0][0] for v in ghi_gia.values()})
    for ten, chu in dan:  # điều đã dặn nói giá khác bảng giá thì cũng phải hỏi, không lặng lẽ bỏ
        for x in so_gia.gia_trong_dong(chu, so_mon):
            if not x.ngo and x.ten in ghi_gia:
                ghi_gia[x.ten].append((ghi_gia[x.ten][0][0], {x.co: (so_gia.ten_co(x.co), x.gia)}, ten))
    for ghi in ghi_gia.values():
        if len(cach := _gop_gia(ghi)) == 1:
            them("ban", cach[0]["chu"], cach[0]["tu"])
        elif cach:
            lech.append({"o": "ban", "ten": ghi[0][0], "chon": cach})

    def lech_gia(dong: str) -> bool:
        """Câu nói một giá khác bảng giá: để cả hai vào là bot gặp hai giá cho một món."""
        tu, so = set(kiem_khach.gon(dong).split()), {float(re.sub(r"\D", "", x)) for x in re.findall(r"\d{1,3}(?:[.,]\d{3})+", dong)}
        khop = [g for k, g in gia_mon.items() if k and k <= tu]
        return bool(so and khop) and not so <= set().union(*khop)

    for ten, chu in [*dan, *sach]:
        cua_trang = {O_CUA[h] for h in kiem_khach.khach_hay_hoi(ten) if h in O_CUA}
        for dong in (re.sub(r"^[-*>\s]+|(?<=: )[-*] ", "", d).strip() for d in chu.split("\n") if not d.startswith("#")):
            if len(dong) < 8 or "|" in dong or "\t" in dong or _DAN_NHAU.search(tron := kho.bo_dau(dong).lower()) or _CHUYEN_BAN.search(tron) or lech_gia(dong) or not kiem_khach.noi_duoc_voi_khach(dong, mon):
                continue
            if cho := next(iter(cua_trang)) if len(cua_trang) == 1 else next((O_CUA[h] for h in kiem_khach.khach_hay_hoi(dong) if h in O_CUA), ""):  # "Miễn phí trong 2 km" ở trang Giao hàng là chuyện giao hàng, không phải khuyến mãi
                them(cho, dong[:200], ten)
    return {"shop": _ten_shop(b), "o": {k: {"chu": ("\n" if k in ("ban", "khac") else ". ").join(v["chu"]), "tu": v["tu"][:2]} for k, v in o.items() if v["chu"]}, "bo": bo_, "lech": lech}
