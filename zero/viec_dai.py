"""Việc dài: chia thành mục, mỗi đợt vài mục một phiên Claude mới, cả việc vẫn là một câu trả lời. Sổ giữ mục nào xong nên dừng, tắt, hết lượt đều làm tiếp được."""
import asyncio
import json
import re
import time
from datetime import datetime, timedelta

from . import bao, dong_co, hoi_thoai, kho, khoa, kiem, loi_dan, luot, mang, nguoi, nhat_ky, soat, telegram
from .loi import Loi

DOT = 8  # mục mỗi phiên
IT_NHAT, NHIEU_NHAT = 5, 1000
NGHI = (60, 300, 900)  # giây đợi giữa các lần thử khi Claude hết lượt hay mất mạng
DEM_CO_LAI = 5  # giây sau giờ Claude báo có lượt lại mới gọi, phòng đồng hồ hai bên lệch nhau
HAN_NGHI = timedelta(hours=24)
BAO_KHI_QUA = 120  # giây: lâu hơn thế thì người dùng đã đi làm việc khác, xong thì báo chuông
CHI_KE_TEN = {"Glob", "Grep", "Bash", "WebSearch"}  # thấy tên mục trong kết quả của chúng chưa phải là đã làm mục đó
PHIEN = """\
[Việc dài "{ten}": {xong} trên {tong} mục đã xong. Mỗi đợt là một phiên mới, phiên này làm các mục ở cuối.]
# Việc {nguoi} giao
{giao}

# Cách làm mỗi mục
{cach_lam}{quy_uoc}{da_chay}

# Các mục của phiên này
{muc}

{dan}"""
DAN = """\
Làm lần lượt từng mục trong danh sách này bằng công cụ, rồi gọi `xong_muc` cho mục đó. Hết danh sách thì dừng, viết đúng một câu: hệ thống tự mở phiên sau cho mục còn lại."""
CUOI = """\
[Việc dài "{ten}" đã làm hết các mục. Viết câu trả lời cuối cho {nguoi}. Hệ thống tự ghi dòng đếm và tên mục bỏ qua ở đầu câu trả lời, đừng lặp lại số mục.
Lời giao còn đòi gì chung cho cả việc (bảng tổng, tệp gộp, nhận xét) mà chưa có thì làm nốt rồi mới viết. Số tổng phải tính bằng công cụ trên dữ liệu, không cộng nhẩm.]
{cu}
# Việc {nguoi} giao
{giao}

# Cách làm mỗi mục
{cach_lam}{quy_uoc}

# Kết quả từng mục
{muc}"""


# ---------- công cụ Zero gọi ----------
def chia(l: "luot.Luot", ten: str, muc: list[str], cach_lam: str) -> str:
    if l.thu:
        return "Đây là lượt chạy thử: không chia mục, làm vài mục đầu rồi trả lời."
    if l.nen and not l.lan:
        return "Đây là một phần việc giao riêng: làm lần lượt từng mục ngay trong phiên này, không chia."
    muc = list(dict.fromkeys(m.strip() for m in muc if m.strip()))
    if not l.dai:
        if len(muc) < IT_NHAT:
            return f"Có {len(muc)} mục thì không cần chia. Làm luôn trong lượt này."
        ma = kho.ma_moi()
        kho.them(l.bo_nao, "viec_dai", ma=ma, tin=l.ma, hoi_thoai=l.hoi_thoai, nguoi=l.nguoi["ma"], ten=ten.strip()[:100], cach_lam=cach_lam.strip(),
                 giao=luot.kem_tep(l.hoi["chu"], json.loads(l.hoi["tep"])), luc=kho.bay_gio())
    else:
        ma = l.dai["ma"]
    co = {m["ten"] for m in _muc(l.bo_nao, ma)}
    muc = [m for m in muc if m not in co][:NHIEU_NHAT - len(co)]
    with kho.mo(l.bo_nao) as con:
        con.executemany("INSERT INTO muc(viec, so, ten) VALUES(?,?,?)", [(ma, len(co) + i, m[:300]) for i, m in enumerate(muc, 1)])
    _phat(l, ma)
    l.dai_ten = _ten_muc(_dot(l.bo_nao, ma))
    return f"Đã chia thành {len(co) + len(muc)} mục, trang đang hiện tiến độ. {_dot_dau(l)}"


def lam_tiep(l: "luot.Luot", dan_them: str = "") -> str:
    """Việc đang dừng trong hội thoại này chuyển sang câu trả lời đang viết."""
    d = _dang_dung(l.bo_nao, l.hoi_thoai)
    if l.dai or not d:
        return "Việc này đang chạy rồi." if l.dai else "Hội thoại này không có việc dài nào đang dừng."
    _chuyen_sang(l, d)
    if dan_them.strip():
        _dat(l, quy_uoc=f"{d['quy_uoc']}\n{dan_them.strip()}".strip())
    d = _lay(l.bo_nao, d["ma"])
    return (f"Làm tiếp \"{d['ten']}\", {l.dai['xong']} trên {l.dai['tong']} mục đã xong.\nLời giao gốc: {d['giao']}\nCách làm mỗi mục: {d['cach_lam']}"
            f"{_quy_uoc(d)}{_da_chay(l, _dot(l.bo_nao, d['ma']))}\n\n{_dot_dau(l)}")


def _chuyen_sang(l: "luot.Luot", d: dict) -> None:
    kho.sua(l.bo_nao, "viec_dai", d["ma"], tin=l.ma, tin_cu=json.dumps([*json.loads(d["tin_cu"]), d["tin"]]), trang_thai="dang")
    _phat(l, d["ma"])
    l.dai_ten = _ten_muc(_dot(l.bo_nao, d["ma"]))
    if not l.vet.get("doi_model") and (doi := json.loads(kho.mot(l.bo_nao, "SELECT vet FROM tin WHERE ma=?", d["tin"])["vet"]).get("doi_model")):  # đã đổi model cho cả việc thì câu làm tiếp vẫn theo
        luot.dat_model(l, doi)


def _dot_dau(l: "luot.Luot") -> str:
    return f"Làm ngay các mục sau, chỉ các mục này:\n{_ke(_dot(l.bo_nao, l.dai['ma']))}\n\n{DAN}"


def ghi_muc(l: "luot.Luot", muc: list[dict], quy_uoc: str = "") -> str:
    if not l.dai:
        return "Chưa có việc nào chia mục. Gọi `chia_muc` trước."
    ma, ra = l.dai["ma"], []
    so_co = {m["so"]: m for m in _muc(l.bo_nao, ma)}
    for x in muc:
        m, chu = so_co.get(x.get("so")), khoa.che(str(x.get("ket_qua") or "").strip(), l.bi_mat)[:4000]
        if not m:
            ra.append(f"[{x.get('so')}] không có mục số này.")
        elif m["trang_thai"] != "cho":
            ra.append(f"[{m['so']}] đã ghi sổ từ trước, không làm lại.")
        elif x["ket"] == "xong" and not _co_buoc(l, m["ten"]):
            ra.append(f"[{m['so']}] CHƯA GHI: phiên này chưa thấy bước nào làm mục \"{m['ten']}\". Làm thật bằng công cụ (việc chỉ có chữ thì ghi kết quả ra tệp) rồi gọi lại.")
        elif x["ket"] == "hong" and not m["lan_hong"]:
            _ghi(l.bo_nao, ma, m["so"], lan_hong=1, ket_qua=chu)
            ra.append(f"[{m['so']}] hỏng lần đầu, để cuối làm lại ở phiên khác. Qua mục sau.")
        else:
            _ghi(l.bo_nao, ma, m["so"], trang_thai="xong" if x["ket"] == "xong" else "bo", ket_qua=chu, luc=datetime.now().astimezone().isoformat(timespec="milliseconds"))
            ra.append(f"[{m['so']}] đã ghi: {'xong' if x['ket'] == 'xong' else 'bỏ qua'}.")
    da_chot = {x.get("so") for x in muc}
    l.dai_viet, l.dai_ghi = l.dai_viet - da_chot, l.dai_ghi - da_chot
    d = _lay(l.bo_nao, ma)
    if quy_uoc.strip() and quy_uoc.strip() not in d["quy_uoc"]:
        kho.sua(l.bo_nao, "viec_dai", ma, quy_uoc=f"{d['quy_uoc']}\n{quy_uoc.strip()}".strip()[-6000:])
    _phat(l)
    return "\n".join(ra) + f"\nTất cả: {l.dai['xong']} trên {l.dai['tong']} mục xong."


def _co_buoc(l: "luot.Luot", ten: str) -> bool:
    """Phiên này có bước chạy được nào nhắc tới mục đó không: trong điều gửi đi, hay trong nội dung đọc về.
    Bước của mục thường là bước vừa chạy và nhắc tên mục ngay trong điều gửi đi, nên xem từ cuối lên và chỉ tách từ nội dung đọc về khi cần: hàm này chạy trên vòng sự kiện, nội dung có khi cả trăm nghìn chữ."""
    tu = _tu(ten)
    so = {t for t in tu if re.search(r"\d", t)}
    du = lambda chu: so <= chu and len(tu & chu) >= 0.6 * len(tu)
    for b in reversed(list(l.buoc.values())[l.dai_tu:]):
        if b["trang_thai"] != "xong" or kiem.viec_rieng(b):
            continue
        gui = _tu(json.dumps(b["tham_so"], ensure_ascii=False))
        if du(gui) or b["ten"] not in CHI_KE_TEN and du(gui | _tu(l.du.get(b["ma"], str(b["ket_qua"])))):
            return True
    return False


def _tu(chu: str) -> set[str]:
    return {t for t in re.split(r"[\W_]+", kho.bo_dau(chu)) if t}


def _ten_muc(dot: list[dict]) -> dict[int, set[str]]:
    return {m["so"]: _tu(m["ten"]) for m in dot}


def xem_buoc(l: "luot.Luot", b: dict) -> None:
    """Model hay làm xong cả đợt rồi mới gọi `xong_muc` một lần, nên sổ đứng im rồi nhảy. Trang đếm thêm mục mà bước ghi nêu đích danh đã chạy xong và Zero đã sang mục khác. Sổ, báo cáo và phiên sau vẫn chỉ tin `xong_muc`."""
    gui = _tu(" ".join(v for v in b["tham_so"].values() if isinstance(v, str) and len(v) <= 300)) if isinstance(b["tham_so"], dict) else set()  # đường dẫn, tên, nguồn; bài viết dài nhắc tới gì cũng có thể trùng
    khop = sorted(((len(t), so) for so, t in l.dai_ten.items() if t and t <= gui), reverse=True)
    if not khop or len(khop) > 1 and khop[0][0] == khop[1][0]:
        return
    so = khop[0][1]
    if b["trang_thai"] == "dang":
        l.dai_nay = so
    elif b["trang_thai"] == "xong" and kiem.la_ghi(b):
        l.dai_viet.add(so)
    l.dai_ghi |= l.dai_viet - {l.dai_nay}
    if l.dai and len(l.dai_ghi) != l.dai["ghi"]:
        l.dai = {**l.dai, "ghi": len(l.dai_ghi)}
        l.phat("dai", dai=l.dai)


# ---------- sổ ----------
def _lay(bo_nao: str, ma: str) -> dict:
    return kho.mot(bo_nao, "SELECT * FROM viec_dai WHERE ma=?", ma)


def _muc(bo_nao: str, ma: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM muc WHERE viec=? ORDER BY so", ma)


def _ghi(bo_nao: str, ma: str, so: int, **cot) -> None:
    kho.ghi(bo_nao, f"UPDATE muc SET {', '.join(f'{k}=?' for k in cot)} WHERE viec=? AND so=?", *cot.values(), ma, so)


def _dot(bo_nao: str, ma: str) -> list[dict]:
    return kho.doc(bo_nao, "SELECT * FROM muc WHERE viec=? AND trang_thai='cho' ORDER BY lan_hong, so LIMIT ?", ma, DOT)


def _dang_dung(bo_nao: str, hoi_thoai_: str) -> dict | None:
    return kho.mot(bo_nao, "SELECT * FROM viec_dai WHERE hoi_thoai=? AND trang_thai='dung' ORDER BY rowid DESC LIMIT 1", hoi_thoai_)


def cua_tin(bo_nao: str, tin: list[str]) -> dict[str, dict]:
    """Tiến độ cho trang, theo mã tin."""
    ds = kho.doc(bo_nao, f"SELECT * FROM viec_dai WHERE tin IN ({','.join('?' * len(tin))})", *tin)
    return {d["tin"]: _xem(bo_nao, d) for d in ds}


def _xem(bo_nao: str, d: dict) -> dict:
    """`cho`: câu nói đang đợi gì, `nghi`: chính điều đó theo từng phần để trang vẽ (khuôn của `dong_co.phieu_nghi` thêm `tiep`: giờ tự làm tiếp). `ghi`: mục đã ghi mà chưa chốt sổ, xem `xem_buoc`."""
    muc, nghi = _muc(bo_nao, d["ma"]), json.loads(d["cho"]) if d["cho"].startswith("{") else None
    return {"ma": d["ma"], "ten": d["ten"], "trang_thai": d["trang_thai"], "cho": nghi["chu"] if nghi else d["cho"], "nghi": nghi, "ghi": 0, "tong": len(muc), "luc": max((m["luc"] for m in muc), default=""), "xong": sum(m["trang_thai"] == "xong" for m in muc),
            "bo": [{"ten": m["ten"], "vi_sao": m["ket_qua"]} for m in muc if m["trang_thai"] == "bo"]}


def cac_muc(bo_nao: str, nguoi_: str, ma: str) -> list[dict]:
    if not kho.mot(bo_nao, "SELECT 1 FROM viec_dai WHERE ma=? AND nguoi=?", ma, nguoi_):
        raise Loi("Không có việc này.", ma=404)
    return [{k: m[k] for k in ("so", "ten", "trang_thai", "ket_qua", "luc")} for m in _muc(bo_nao, ma)]


def _phat(l: "luot.Luot", ma: str = "") -> None:
    l.dai = _xem(l.bo_nao, _lay(l.bo_nao, ma or l.dai["ma"])) | {"ghi": len(l.dai_ghi)}
    l.phat("dai", dai=l.dai)


def _dat(l: "luot.Luot", **cot) -> None:
    kho.sua(l.bo_nao, "viec_dai", l.dai["ma"], **cot)
    _phat(l)


def nhac(bo_nao: str, hoi_thoai_: str) -> str:
    """Đi kèm câu hỏi khi hội thoại có việc dài đang dừng, để người dùng nói "làm tiếp" kiểu gì cũng hiểu."""
    d = _dang_dung(bo_nao, hoi_thoai_)
    if not d:
        return ""
    x = _xem(bo_nao, d)
    return f"[Việc dài \"{d['ten']}\" đang dừng ở {x['xong']} trên {x['tong']} mục. Câu dưới bảo làm tiếp việc đó thì gọi `lam_tiep`, không thì cứ trả lời như thường.]\n"


# ---------- chạy ----------
async def chay(l: "luot.Luot", khoa_ht: asyncio.Lock, loi: Loi | None) -> None:
    """Từ lúc phiên đầu đã chia mục tới câu trả lời cuối. Giữa hai phiên thì nhả hội thoại ra, nên câu hỏi khác vẫn được trả lời xen vào."""
    _moi_chu(l)
    dung_yen = nghi = 0
    while True:
        if isinstance(loi, dong_co.TamNghi):
            nghi += 1
            await _doi(l, loi, nghi)
        elif loi:
            nhat_ky.ghi(l.bo_nao, "Phiên của việc dài hỏng", f"{l.ma}: {loi.loi}", loi=True)
        dot = _dot(l.bo_nao, l.dai["ma"])
        if dung_yen >= 2:
            raise Loi(f"Hai phiên liền không xong thêm mục nào nên Zero dừng lại{f'. {loi.loi}' if loi else ''}.", "Xem lại việc này có chỗ nào không làm được không, rồi bấm Làm tiếp.", loai="model")
        async with khoa_ht:
            truoc = _dau(l)
            try:
                if not dot:
                    await _bao_cao(l)
                    return
                await _mot_phien(l, dot)
                loi = None
                luot.thoi_xin_doi(l)
            except Loi as e:
                loi = e
        if not isinstance(loi, dong_co.TamNghi):
            nghi, dung_yen = 0, 0 if _dau(l) != truoc else dung_yen + 1


def _dau(l: "luot.Luot") -> list:
    return [(m["trang_thai"], m["lan_hong"]) for m in _muc(l.bo_nao, l.dai["ma"])]


async def _doi(l: "luot.Luot", loi: Loi, lan: int) -> None:
    giay = NGHI[min(lan, len(NGHI)) - 1]
    if lan * NGHI[-1] > HAN_NGHI.total_seconds():
        raise loi
    con = (loi.co_lai - datetime.now().astimezone()).total_seconds() if loi.co_lai else 0
    if con > 0:  # Claude đã nói giờ có lượt lại: hẹn đúng giờ đó, đừng gõ cửa mỗi mười lăm phút
        giay = con + DEM_CO_LAI
    tiep = datetime.now().astimezone() + timedelta(seconds=giay)
    l.lam_ngay.clear()  # trước khi nút hiện ra, kẻo cú bấm sớm bị xoá mất
    chu = f"{loi.loi.split('. ')[0].rstrip('.')}. Zero tự " + ("làm tiếp lúc đó." if con > 0 else f"thử lại lúc {tiep:%H:%M}.")
    _dat(l, cho=json.dumps({"chu": chu, "tiep": tiep.isoformat(), **dong_co.phieu_nghi(l, loi)}, ensure_ascii=False))
    await dong_co.cho_lai(l, loi, giay)
    _dat(l, cho="")


async def _mot_phien(l: "luot.Luot", dot: list[dict]) -> None:
    d = _lay(l.bo_nao, l.dai["ma"])
    l.dai_tu, l.dai_ten = len(l.buoc), _ten_muc(dot)
    da = await asyncio.to_thread(_da_chay, l, dot)  # đọc lại mọi bước đã chạy, việc càng dài càng lâu
    yc = _yeu_cau(l, PHIEN.format(
        ten=d["ten"], xong=l.dai["xong"], tong=l.dai["tong"], nguoi=l.nguoi["ten"], giao=d["giao"], cach_lam=d["cach_lam"], quy_uoc=_quy_uoc(d), da_chay=da,
        muc=_ke(dot), dan=DAN))
    luot.thu_gon(l)
    await luot.nghe_claude(l, yc, an_chu=True)


async def _bao_cao(l: "luot.Luot") -> None:
    d = _lay(l.bo_nao, l.dai["ma"])
    l.dai_tu, l.dai_ten = len(l.buoc), {}
    _moi_chu(l)
    cu = hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.hoi["ma"])[-8000:]
    muc = _muc(l.bo_nao, d["ma"])
    moi = max(200, 60_000 // len(muc))
    await luot.nghe_claude(l, _yeu_cau(l, CUOI.format(
        ten=d["ten"], nguoi=l.nguoi["ten"], giao=d["giao"], cach_lam=d["cach_lam"], quy_uoc=_quy_uoc(d), cu=f"\n# Hội thoại trước đó\n{cu}\n" if cu else "",
        muc="\n".join(f"[{m['so']}] {m['ten']} ({'xong' if m['trang_thai'] == 'xong' else 'BỎ QUA'}): {m['ket_qua'][:moi]}" for m in muc))))
    _dat(l, trang_thai="xong")
    l.chu = f"{_dem(l.dai)}\n\n{l.chu.strip()}"
    await mang.truoc_giao(l)
    await soat.truoc_khi_giao(l)
    if not l.chu.startswith(_dem(l.dai)):  # bản viết lại không có dòng đếm
        l.chu = f"{_dem(l.dai)}\n\n{l.chu}"
    if time.monotonic() - l.bat_dau > BAO_KHI_QUA and not l.tg and not l.nen:
        bao.gui(l.bo_nao, l.nguoi["ma"], "ket_qua", f"Xong: {d['ten']}", _tron(_dem(l.dai)), hoi_thoai=l.hoi_thoai, tin=l.ma)


def _yeu_cau(l: "luot.Luot", vao: str) -> "dong_co.YeuCau":
    return luot.yeu_cau(l, loi_dan.kem_gio((loi_dan.TU_TELEGRAM + l.tg.get("kem", "") if l.tg else "") + vao), None)


def _moi_chu(l: "luot.Luot") -> None:
    l.chu = ""
    l.phat("chu_moi")


def _quy_uoc(d: dict) -> str:
    return f"\n\n# Quy ước đã chốt ở các mục trước, giữ y như vậy\n{d['quy_uoc']}" if d["quy_uoc"] else ""


def _ke(dot: list[dict]) -> str:
    return "\n".join(f"[{m['so']}] {m['ten']}" + (f" (lần trước hỏng: {m['ket_qua'][:300]})" if m["lan_hong"] else "") for m in dot)


def _da_chay(l: "luot.Luot", dot: list[dict]) -> str:
    """Bước đã đổi gì đó cho các mục này mà phiên trước chưa kịp ghi sổ, và thẻ của việc này còn chờ bấm."""
    cu = json.loads(_lay(l.bo_nao, l.dai["ma"])["tin_cu"])
    cho = f"({','.join('?' * len(cu))})"
    buoc_cu = [b for t in kho.doc(l.bo_nao, f"SELECT cac_buoc FROM tin WHERE ma IN {cho}", *cu) for b in json.loads(t["cac_buoc"])]
    ten = [_tu(m["ten"]) for m in dot]
    dong = [f"- {b['nhan']}: ĐÃ XONG" for b in [*buoc_cu, *l.buoc.values()] if b["trang_thai"] == "xong" and kiem.la_ghi(b)
            and (gui := _tu(json.dumps(b["tham_so"], ensure_ascii=False))) and any(t <= gui for t in ten)]
    dong += [f"- {t['nhan']} {t['tham_so'][:300]}: đang chờ {l.nguoi['ten']} bấm Đồng ý, KHÔNG gọi lại, ghi mục đó là khong_lam"
             for t in kho.doc(l.bo_nao, f"SELECT nhan, tham_so FROM the WHERE (tin=? OR tin IN {cho}) AND trang_thai='cho_muon'", l.ma, *cu)]
    return "\n\n# Đã chạy ở phiên trước, xem lại rồi ghi sổ, không làm lần nữa\n" + "\n".join(dong[-40:]) if dong else ""


def _dem(x: dict) -> str:
    """Dòng đếm lấy từ sổ, không phải từ lời của model."""
    bo = "".join(f"\n- {b['ten']}: {b['vi_sao'] or 'không rõ lý do'}" for b in x["bo"])
    return f"**Xong {x['xong']} trên {x['tong']} mục.**" + (f" Bỏ qua {len(x['bo'])} mục:{bo}" if bo else "")


def _tron(chu: str) -> str:
    return re.sub(r"\s+", " ", chu.replace("**", ""))


# ---------- dừng, tắt, mở lại ----------
def chot(l: "luot.Luot", trang_thai: str) -> None:
    """Lượt hết mà việc chưa xong: sổ ghi là đang dừng, câu trả lời nói rõ đã tới đâu."""
    if l.dai["trang_thai"] == "xong":
        return
    l.dai_ten, l.dai_viet, l.dai_ghi = {}, set(), set()  # đã dừng thì chỉ còn số trong sổ, đúng bằng số trong câu trả lời
    _dat(l, trang_thai="dung", cho="")
    con = l.dai["tong"] - l.dai["xong"] - len(l.dai["bo"])
    l.chu = f"{_dem(l.dai)}\n\n" + (f"Còn {con} mục chưa làm. Bấm Làm tiếp, hoặc nhắn \"làm tiếp\", thì Zero làm nốt, không làm lại mục đã xong." if con
                                    else "Các mục đã làm hết, chỉ chưa viết báo cáo cuối. Bấm Làm tiếp để Zero viết.")
    if trang_thai == "loi" and not l.nen and not l.tg:
        bao.gui(l.bo_nao, l.nguoi["ma"], "hong", f"Dừng giữa chừng: {l.dai['ten']}", _tron(l.chu), hoi_thoai=l.hoi_thoai, tin=l.ma)


def nhan_lai(l: "luot.Luot", tin_cu: str) -> None:
    """Bấm Làm tiếp ở câu trả lời đã dừng: việc của nó chuyển sang lượt này."""
    if d := kho.mot(l.bo_nao, "SELECT * FROM viec_dai WHERE tin=? AND trang_thai='dung'", tin_cu):
        _chuyen_sang(l, d)


async def mo_lai() -> None:
    """Zero vừa mở: việc dài đang chạy lúc tắt thì chạy tiếp trong đúng câu trả lời đó."""
    for bo in kho.moi_bo_nao():
        for d in kho.doc(bo, "SELECT v.ma, v.tin, v.nguoi FROM viec_dai v JOIN tin t ON t.ma=v.tin WHERE v.trang_thai='dang' AND t.trang_thai='dang'"):
            tin, chat = kho.mot(bo, "SELECT * FROM tin WHERE ma=?", d["tin"]), telegram.chat_doi(bo, d["tin"])
            l = luot.Luot(bo, nguoi.theo_ma(d["nguoi"]), tin["hoi_thoai"], tin["ma"], hoi=kho.mot(bo, "SELECT * FROM tin WHERE ma=?", tin["tra_loi_cho"]), lan=tin["lan"],
                          tg={"chat": chat} if chat else None)
            l.buoc = {b["ma"]: b if b["trang_thai"] != "dang" else {**b, "trang_thai": "loi", "ket_qua": "Zero tắt lúc bước này đang chạy."} for b in json.loads(tin["cac_buoc"])}
            for b in l.buoc.values():
                l.phat("buoc", buoc=b)
            if doi := json.loads(tin["vet"]).get("doi_model"):
                l.vet["doi_model"] = doi
            kho.sua(bo, "viec_dai", d["ma"], cho="")  # lúc tắt đang đợi lượt thì giờ chạy lại ngay
            _phat(l, d["ma"])
            l.dai_ten = _ten_muc(_dot(bo, d["ma"]))
            for b in list(l.buoc.values())[-60:]:
                xem_buoc(l, b)
            await luot.chay_tiep(l)
