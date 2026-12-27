"""Phiếu chốt sau khi nạp: mỗi chỗ Zero thấy bản mới khác điều đang có là một dòng, người bấm "Theo bản mới" hay "Giữ bản cũ". Một lần bấm sửa cùng lúc Wiki, điều đã dặn và điều bot biết, hoàn tác một lần cho cả ba: sửa một nơi rồi quên hai nơi kia là gốc của chuyện "Zero chưa biết bên nào đúng".
Không hỏi model. Chỗ lệch lấy từ mục Mâu thuẫn mà câu đó vừa ghi vào trang, và từ điều đã dặn nói cùng một chuyện mà khác số.
Đứng cạnh nó: trang vừa ghi có chuyện riêng trong bộ não có người khác thì nói thẳng ai đang xem được, bấm một cái là trang cùng tài liệu gốc sang bộ não riêng."""
import errno
import json
import re
import shutil
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

from fastapi import APIRouter, Body, Depends

from .. import ghi_chu, kho, kiem_khach, nhat_ky, tai_lieu
from ..duong import ai, bo, can
from ..loi import Loi
from . import bo_nao, bot_khach, chia_se, cong_su, gia_moi, tep, tri_nho, wiki

# phieu_chot.lui: {nho: [mã điều], trang: [{duong, chu}]} để đưa về như cũ; phần tệp nằm ở wiki_ban với đúng mã của phiếu.
BANG = ["CREATE TABLE phieu_chot(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, khoa TEXT NOT NULL, giu TEXT NOT NULL, dong TEXT NOT NULL, lui TEXT NOT NULL, nguoi TEXT NOT NULL, luc TEXT NOT NULL, UNIQUE(tin, khoa))"]
CUNG_CHUYEN = 0.6  # hai câu chung từng này từ thì là nói về một chuyện, như lúc ghi Wiki


def _trang_cua(b: str, tin: str) -> dict[str, str]:
    """Các trang câu này đã ghi, kèm chữ của trang trước đó."""
    ra: dict[str, str] = {}
    for h in kho.doc(b, "SELECT duong, truoc FROM wiki_ban WHERE ma=? ORDER BY so", tin):
        if h["duong"].startswith(ghi_chu.WIKI + "/"):
            ra.setdefault(h["duong"], h["truoc"] or "")
    return ra


def _chu(b: str, duong: str) -> str:
    return ghi_chu._thu_doc(ghi_chu.goc_tep(b) / duong) or ""


def _ve(chu: str) -> list[str]:
    return [v for v in re.split(r"(?<=[^\d])[.;](?=\s|$)|(?<=\d)[.;](?=\s+\D|$)|\n", chu) if v.strip()]


def _cung_chuyen(a: str, b: str) -> bool:
    return wiki._giong(a, b) >= CUNG_CHUYEN


_SO = re.compile(r"\d{1,2}\s*(?:giờ|h\b|:)\s*\d{0,2}|\d+(?:[.,]\d+)*")  # 6 giờ 30 là một con số
_HET = re.compile(r"hết (?:áp dụng|hiệu lực)|không còn (?:áp dụng|đúng|dùng)|(?:quy định|giá|bản) cũ\b", re.I)


def _tu(chu: str) -> set[str]:
    return {t for t in ghi_chu.tu_chinh(chu) if not t.isdigit()}


def _thay_duoc(thua: str, thang: str) -> bool:
    """Câu này thay trọn được câu kia: cùng nói một điều, và không mất con số nào của câu bị thay."""
    a, b = _tu(thua), _tu(thang)
    return bool(a and b) and len(a & b) / max(len(a), len(b)) >= 0.5 and len(_SO.findall(thua)) <= len(_SO.findall(thang))


def _phan_thua(v: str, y: str) -> str:
    """Phần của câu đã dặn `v` mà ý mới `y` thay được, trống là không có. Câu dặn nói nhiều điều một lúc (bán chạy, giá bán, giá vốn) thì chỉ đúng vế nói cùng điều đó."""
    if any(_nhu(x, y) for x in re.split(r",\s+", v)):  # đã dặn đúng điều này rồi
        return ""
    if _thay_duoc(v, y):
        return v.strip()
    ve = [x for x in re.split(r",\s+", v) if x.strip()]
    can_co = (_tu(y) & _tu(v)) - _tu(ve[0])  # tên món thường chỉ nằm ở vế đầu
    hop = sorted((len(_tu(x) - _tu(y)), x) for x in ve if can_co and can_co <= _tu(x) and len(_SO.findall(x)) == len(_SO.findall(y)) == 1)
    return hop[0][1].strip() if hop and (len(hop) == 1 or hop[0][0] < hop[1][0]) else ""


def _nhu(a: str, b: str) -> bool:
    """Cùng một điều, cùng số, dù khác cách viết."""
    return ghi_chu.chi_chu(a) == ghi_chu.chi_chu(b) or _cung_chuyen(a, b) and bool(so := ghi_chu.cac_so(a)) and so == ghi_chu.cac_so(b)


def _cac_cho(b: str, nguoi_: str, tin: str) -> list[dict]:
    """Chỗ lệch còn chờ người chọn: {khoa, ten, duong, cu, moi, dan}. `dan`: bên cũ là điều đã dặn, trống là một ý khác trong trang."""
    ra, nho = {}, tri_nho._song(b, nguoi_)
    for duong, truoc in _trang_cua(b, tin).items():
        chu, ten = _chu(b, duong), Path(duong).stem
        da_co = set(truoc.split("\n"))
        for d in chu.split("\n"):
            if d not in da_co and (m := ghi_chu.MAU_THUAN.match(d)):
                ra[(duong, m[1], m[3])] = {"ten": ten, "duong": duong, "cu": m[1], "moi": m[3], "dan": ""}
        y_cu = {ghi_chu.chi_chu(y["chu"]) for y in wiki.cac_y(truoc)}
        muc = lambda i: next((x for x in reversed(chu.split("\n")[:i]) if x.startswith("#")), "")  # noqa: B023, E731
        for y in wiki.cac_y(chu):
            if ghi_chu.chi_chu(y["chu"]) in y_cu or any(k[2] == y["chu"] for k in ra) or _HET.search(muc(y["dong"])) or _HET.search(y["chu"]):
                continue
            for d in nho:
                for v in _ve(f"{d['ten']}: {d['chu']}" if d["ten"] else d["chu"]):
                    if _cung_chuyen(v, y["chu"]) and ghi_chu.cac_so(v) and ghi_chu.cac_so(y["chu"]) and wiki._khac(v, y["chu"]) and (thua := _phan_thua(v, y["chu"])):
                        ra.setdefault((duong, thua, y["chu"]), {"ten": ten, "duong": duong, "cu": thua, "moi": y["chu"], "dan": d["ma"]})
    return [{**x, "khoa": ghi_chu.bam_chu(json.dumps(k, ensure_ascii=False))[:16], "sap": (sap := kiem_khach._gia_chua_toi(x["moi"]) and not kiem_khach._gia_chua_toi(x["cu"])),
             "hai_dieu": not sap and not _thay_duoc(x["cu"], x["moi"]) and not x["dan"]} for k, x in ra.items()]


def _sua_wiki(b: str, x: dict, giu: str, ma: str) -> None:
    chu = _chu(b, x["duong"])
    if not x["dan"]:
        cho = [m for m in map(ghi_chu.MAU_THUAN.match, chu.split("\n")) if m]
        so = next((i for i, m in enumerate(cho) if (m[1], m[3]) == (x["cu"], x["moi"])), None)
        if so is None:
            raise Loi("Chỗ này đã được xử lý.", ma=409)
        return wiki._chon(b, x["duong"], so, giu, chu, ma)
    if giu == "cu":
        dong = chu.split("\n")
        for y in wiki.cac_y(chu):
            if ghi_chu.chi_chu(y["chu"]) == ghi_chu.chi_chu(x["moi"]):
                dong[y["dong"]] = f"- ~~{y['chu']}~~ (không còn đúng, chốt ngày {date.today():%d/%m/%Y}) {y['nguon']}".rstrip()
        ghi_chu.ghi_tep(b, x["duong"], "\n".join(dong), ma)


def _thay_ve(chu: str, thua: str, thang: str) -> str:
    """Đổi đúng vế nói điều đã thua, phần còn lại của câu giữ nguyên."""
    for v in _ve(chu):
        for x in (v, *re.split(r",\s+", v)):
            if _nhu(x, thua) and _thay_duoc(x, thang) or ghi_chu.chi_chu(x) == ghi_chu.chi_chu(thua):
                dau = re.match(r"\s*(?:[-*•]\s+)?", x)[0]
                chu = chu.replace(x, dau + thang.rstrip(".;"))
                break
    return chu


def _sua_dan(b: str, nguoi_: str, thua: str, thang: str, ma: str) -> list[str]:
    doi = []
    for d in tri_nho._song(b, nguoi_):
        if (moi := _thay_ve(d["chu"], thua, thang)) != d["chu"]:
            tri_nho.thay(b, nguoi_, d["ma"], tin=ma, chu=moi)
            doi.append(d["ma"])
    return doi


def _sua_bot(b: str, thua: str, thang: str, ma: str) -> tuple[list[dict], bool]:
    """Tài liệu đã giao cho bot, và các dòng Wiki bot đang được phép nói. Bên thắng chỉ tới bot khi bot đang nói bên thua: bấm ở phiếu không cho bot biết thêm chuyện mới nào."""
    doi, cu = False, []
    for d in {h["duong"] for x in kho.doc(b, "SELECT DISTINCT chuyen_gia FROM bk_bot WHERE xoa=0") for h in tai_lieu.cac(b, x["chuyen_gia"]) if h["kieu"] == "tep" and h["duong"].endswith((".md", ".txt")) and not h["duong"].startswith(ghi_chu.WIKI + "/")}:
        chu = _chu(b, d)
        moi = _thay_ve(chu, thua, thang)
        if moi != chu and "\ufffd" not in chu:  # bảng mã lạ: ghi lại là hỏng chữ, để chỗ đổi số lo
            ghi_chu.ghi_tep(b, d, moi, ma)
            doi = True
    for t in kho.doc(b, "SELECT duong, chu FROM bk_trang"):
        dong = t["chu"].split("\n")
        if any(_nhu(x.lstrip("-* "), thua) for x in dong) and (them := [x for x in bot_khach._dong_trang(_chu(b, t["duong"])) if x not in dong and _nhu(x.lstrip("-* "), thang)]):
            cu.append(dict(t))
            kho.ghi(b, "UPDATE bk_trang SET chu=? WHERE duong=?", "\n".join([*(x for x in dong if not _nhu(x.lstrip("-* "), thua)), *them]), t["duong"])
    return cu, doi or bool(cu)


def chot(b: str, n: dict, tin: str, khoa: str, giu: str) -> dict:
    with ghi_chu.khoa_ghi[b]:  # hai người chốt ngược nhau cùng lúc: người sau thấy chỗ này đã xong
        return _chot_mot(b, n, tin, khoa, giu)


def _chot_mot(b: str, n: dict, tin: str, khoa: str, giu: str) -> dict:
    if giu not in ("moi", "cu", "ca_hai"):
        raise Loi("Chọn theo bản mới hay giữ bản cũ.")
    x = next((x for x in _cac_cho(b, n["ma"], tin) if x["khoa"] == khoa), None)
    if not x:
        raise Loi("Chỗ này đã được xử lý.", ma=409)
    ma, quan = kho.ma_moi(), cong_su.la_quan_ly(b, n)
    thang, thua = (x["moi"], x["cu"]) if giu == "moi" else (x["cu"], x["moi"])
    sap = giu == "moi" and x["sap"]  # bản mới chưa tới ngày: cả hai cùng đúng, điều đã dặn và bot vẫn nói bản đang dùng
    chi_wiki = sap or giu == "ca_hai" or x["hai_dieu"]  # hai điều khác nhau: thay câu này bằng câu kia trong điều đã dặn là mất hẳn một điều
    _sua_wiki(b, x, "ca_hai" if sap else giu, ma)
    nho = [] if chi_wiki else _sua_dan(b, n["ma"], thua, thang, ma)
    trang, bot = ([], False) if chi_wiki or not quan or not bot_khach.co_bot(b) else _sua_bot(b, thua, thang, ma)
    try:
        khac = [] if chi_wiki or not quan else gia_moi.theo_phieu(b, n, thua, thang, x["ten"], ma, tin)  # bảng giá, thực đơn, trang khác cũng đang ghi số cũ đó
    except Loi:  # một tệp đang mở ở Excel: chưa chốt gì cả, kẻo tiệm có hai số
        _dua_ve(b, n["ma"], ma, nho, trang)
        raise
    x |= {"da_sua": list(dict.fromkeys(["Wiki", *(["điều đã dặn"] if nho or any(g["noi"] == "nho" for g in khac) else []), *(["điều bot biết"] if bot else []), *(g["ten"] for g in khac if g["noi"] == "tep")]))}
    kho.them(b, "phieu_chot", ma=ma, tin=tin, khoa=khoa, giu=giu, dong=json.dumps(x, ensure_ascii=False), lui=json.dumps({"nho": nho, "trang": trang}, ensure_ascii=False), nguoi=n["ma"], luc=kho.bay_gio())
    nhat_ky.ghi(b, "Chốt chỗ lệch sau khi nạp", f"{x['ten']}: {thang[:200]}")
    return {**x, "da": giu, "ma": ma}


def lui(b: str, n: dict, ma: str) -> None:
    p = kho.mot(b, "SELECT * FROM phieu_chot WHERE ma=? AND nguoi=?", ma, n["ma"])
    if not p:
        raise Loi("Lần chốt này không còn để hoàn tác.", ma=404)
    cu = json.loads(p["lui"])
    if any((h := kho.mot(b, "SELECT tin FROM dieu WHERE ma=?", d)) is None or h["tin"] != ma for d in cu["nho"]):  # xem trước khi đụng tới tệp, để không lui được một nửa
        raise Loi("Điều đã dặn vừa được sửa tiếp nên không hoàn tác được.", "Mở trang Trí nhớ để sửa tay.", 409)
    with ghi_chu.khoa_ghi[b]:
        khac = gia_moi.lui_phieu(b, ma, True)
        for x in kho.doc(b, "SELECT duong, sau FROM wiki_ban WHERE so IN (SELECT max(so) FROM wiki_ban WHERE ma=? GROUP BY duong)", ma):
            if x["duong"] not in khac and ghi_chu.bam_chu(_chu(b, x["duong"])) != x["sau"]:
                raise Loi(f"Ghi chú {Path(x['duong']).stem} đã được sửa sau lần đó nên không hoàn tác được.", "Mở ghi chú để sửa tay.", 409)
        gia_moi.lui_phieu(b, ma, False)
        _dua_ve(b, n["ma"], ma, cu["nho"], cu["trang"])
        kho.ghi(b, "DELETE FROM phieu_chot WHERE ma=?", ma)


def _dua_ve(b: str, nguoi_: str, ma: str, nho: list[str], trang: list[dict]) -> None:
    ghi_chu.hoan_tac(b, ma)
    for d in nho:
        tri_nho.hoan_tac(b, nguoi_, d, ma)
    for t in trang:
        kho.ghi(b, "UPDATE bk_trang SET chu=? WHERE duong=?", t["chu"], t["duong"])


# ---------- chuyện riêng ----------
def nguoi_khac(b: str, n: str) -> list[str]:
    """Tên những ai khác đang xem được bộ não này."""
    co = {h["nguoi"] for h in kho.doc("", "SELECT nguoi FROM vai WHERE bo_nao=?", b)} - {n}
    return [h["ten"] for h in kho.doc("", "SELECT ma, ten FROM nguoi ORDER BY luc, rowid") if h["ma"] in co]


def _kin(b: str, tin: str) -> list[dict]:
    return [{"duong": d, "ten": Path(d).stem, "vi_sao": vi} for d in _trang_cua(b, tin) if (vi := kiem_khach.chuyen_kin(_chu(b, d)))]


def nhac_kin(b: str, n: dict, ten: str, duong: str) -> str:
    """Lời kèm kết quả ghi Wiki, để Zero nói đúng ai đang xem được thay vì nói chưa kiểm được."""
    if not (vi := kiem_khach.chuyen_kin(_chu(b, duong))) or not (ai_ := nguoi_khac(b, n["ma"])):
        return ""
    return f"\nTrang [[{ten}]] có chuyện riêng ({vi}). Ngoài {n['ten']}, đang xem được bộ não này: {', '.join(ai_)}. Nói thẳng điều đó trong câu trả lời. Ngay dưới câu trả lời đã có nút Để ở bộ não riêng, đừng tự gỡ trang."


def _nao_rieng(n: dict, tru: str) -> dict:
    """Bộ não chỉ có mình người này. Chưa có thì Chủ được lập luôn một cái."""
    if co := next((x for x in bo_nao.danh_sach(n)["ds"] if x["cua_toi"] and x["ma"] != tru and [v["ma"] for v in x["nguoi"]] == [n["ma"]]), None):
        return {"ma": co["ma"], "ten": co["ten"]}
    if not n["la_chu"]:
        raise Loi("Chưa có bộ não nào chỉ một mình xem.", "Nhờ Chủ lập một bộ não riêng rồi bấm lại.", 409)
    return {"ma": bo_nao.tao(n, "Chuyện riêng", None)["ma"], "ten": "Chuyện riêng"}


def _kem(b: str, duong: list[str], ve: dict[str, str]) -> tuple[list[str], list[str]]:
    """Tài liệu gốc và ảnh nhúng của các trang này: (đi theo, chỗ khác còn dùng nên ở lại). `ve` là chữ của trang sẽ trả về như trước."""
    ghi_chu.dong_bo(b, True)  # ghi chú khác vừa trích cùng tài liệu mà chưa đọc lại là tài liệu bị dời oan

    goc = kho.that(ghi_chu.goc_tep(b))

    def dung(chu: str, d: str) -> set[str]:
        return {t for t in (*(n["tep"] for n in ghi_chu.nguon_cua(chu)), *chia_se._noi_toi(goc, b, chu, Path(d).parent.as_posix(), True)) if t and not re.match("https?:", t)}

    cua = {t for d in duong for t in dung(_chu(b, d), d) if t not in duong and (ghi_chu.goc_tep(b) / t).is_file()}
    con = {t for h in kho.doc(b, "SELECT duong FROM ghi_chu") if h["duong"] not in duong for t in dung(_chu(b, h["duong"]), h["duong"])}
    con |= {t for d, chu in ve.items() for t in dung(chu, d)} | {h["duong"] for h in kho.doc(b, "SELECT duong FROM rieng_tep")}
    return sorted(cua - con), sorted(cua & con)


def _go(sau: str, nay: str, truoc: str) -> str:
    """Gỡ khỏi `nay` đúng điều một lần ghi đã làm (từ `truoc` thành `sau`), giữ điều người khác viết thêm từ đó."""
    a, x, y = sau.splitlines(), nay.splitlines(), truoc.splitlines()
    giu, chen, doi, thay = [True] * len(a), {}, {}, set()
    for viec, i, i2, j, j2 in SequenceMatcher(None, a, x, False).get_opcodes():
        if viec != "equal":
            chen[i], giu[i:i2] = x[j:j2], [False] * (i2 - i)
            thay |= set(range(i, i2))
    for viec, i, i2, j, j2 in SequenceMatcher(None, a, y, False).get_opcodes():
        if viec != "equal":
            doi[i], giu[i:i2] = [] if thay & set(range(i, i2)) else y[j:j2], [False] * (i2 - i)
    ra = []
    for i in range(len(a) + 1):
        ra += doi.get(i, []) + chen.get(i, []) + (a[i:i + 1] if i < len(a) and giu[i] else [])
    return "\n".join(ra) + "\n"


def _bo_phan_rieng(b: str, tin: str, d: str, truoc: str) -> str:
    """Chữ của trang chung sau khi gỡ phần câu này đã thêm."""
    dau, nay = kho.mot(b, "SELECT sau FROM wiki_ban WHERE ma=? AND duong=? ORDER BY so DESC LIMIT 1", tin, d)["sau"], _chu(b, d)
    if ghi_chu.bam_chu(nay) == dau:
        return truoc
    cu = (p.read_text("utf-8", "replace") for x in kho.doc(b, "SELECT ma FROM tep_ban WHERE duong=?", d) if (p := tep._rieng(b, "ban_cu") / x["ma"]).is_file())
    cu = [x["truoc"] or "" for x in kho.doc(b, "SELECT truoc FROM wiki_ban WHERE duong=?", d)] + list(cu)
    sau = next((x for x in (y.replace("\r\n", "\n") for y in cu) if ghi_chu.bam_chu(x) == dau), None)
    ra = sau and _go(sau, nay, truoc)
    if not ra or kiem_khach.chuyen_kin(ra):
        raise Loi(f"{Path(d).stem} đã được viết thêm sau lần đó nên Zero không tự tách được phần riêng.", "Chưa dời gì. Mở trang, cắt phần riêng rồi dán sang bộ não của riêng mình.", 409)
    return ra


def _doi_ban_cu(b: str, toi: str, d: str, den: str, sach: bool) -> None:
    """Bản trước của tệp, kể cả bản trong thùng rác và sổ hoàn tác của Wiki: tạo lại một trang cùng tên là mở ra đọc được hết. `sach`: trang còn ở đây, bản nào không có chuyện riêng thì ở lại."""
    for x in kho.doc(b, "SELECT * FROM tep_ban WHERE duong=? ORDER BY rowid", d):
        nguon, dich = (tep._rieng(m, "ban_cu") / x["ma"] for m in (b, toi))
        if sach and nguon.is_file() and not kiem_khach.chuyen_kin(nguon.read_text("utf-8", "replace")):
            continue
        if nguon.is_file() and not kho.mot(toi, "SELECT 1 FROM tep_ban WHERE ma=?", x["ma"]):
            dich.write_bytes(nguon.read_bytes())
            kho.them(toi, "tep_ban", **x | {"duong": den})
        tep._bo_ban(b, x["ma"])
    for x in kho.doc(b, "SELECT * FROM tep_rac WHERE duong=? AND thu_muc=0", d):
        nguon, dich = (tep._rieng(m, "thung_rac") / x["ma"] for m in (b, toi))
        if nguon.is_dir() and not dich.exists():
            shutil.copytree(nguon, dich)
            kho.them(toi, "tep_rac", **x)
        kho.ghi(b, "DELETE FROM tep_rac WHERE ma=?", x["ma"])
        shutil.rmtree(nguon, ignore_errors=True)


def _doi_so(b: str, toi: str, d: str, den: str, tin: str, sach: bool) -> None:
    """Sổ của Wiki theo sau khi trang đã rời đi: nút Để ở bộ não riêng dựa vào chính sổ này, bỏ sớm mà trang chưa đi được là mất nút."""
    for x in kho.doc(b, "SELECT * FROM wiki_ban WHERE duong=? ORDER BY so", d):
        if not sach or kiem_khach.chuyen_kin(x["truoc"] or ""):
            kho.them(toi, "wiki_ban", **{k: v for k, v in x.items() if k != "so"} | {"duong": den})
            kho.ghi(b, "DELETE FROM wiki_ban WHERE so=?", x["so"])
    kho.ghi(b, "DELETE FROM wiki_ban WHERE duong=? AND ma=?", d, tin)
    kho.ghi(b, "DELETE FROM bk_trang WHERE duong=?", d)
    kho.ghi(b, "DELETE FROM phieu_chot WHERE dong ->> '$.duong'=?", d)


def de_rieng(b: str, n: dict, tin: str, duong: list[str]) -> dict:
    """Chép sang bộ não riêng, so lại từng tệp rồi mới bỏ ở đây. Không để vào thùng rác: người khác trong bộ não mở thùng rác ra vẫn đọc được.

    Trang có từ trước, câu này mới thêm chuyện riêng: bản đầy đủ sang bên kia, trang ở đây về như trước câu này. Tệp kèm bỏ trước, trang bỏ sau cùng: đứt giữa chừng thì nút vẫn còn, bấm lại là làm nốt."""
    ds = [x["duong"] for x in _kin(b, tin) if x["duong"] in duong]
    if not ds:
        raise Loi("Các trang này không còn ở đây.", ma=409)
    toi, goc = _nao_rieng(n, b), ghi_chu.goc_tep(b)
    ve = {d: _bo_phan_rieng(b, tin, d, chu) for d, chu in _trang_cua(b, tin).items() if d in ds and chu and not kiem_khach.chuyen_kin(chu)}
    kem, o_lai = _kem(b, ds, ve)
    dich, lien_ket, sang = {}, 0, True  # sang: còn đang chép sang bên kia, chưa đụng gì ở đây
    for d in [*kem, *ds]:
        p = ghi_chu.goc_tep(toi["ma"]) / d
        if p.exists() and p.read_bytes() != (goc / d).read_bytes():
            if d in kem:
                raise Loi(f"Bộ não {toi['ten']} đã có một {p.name} khác.", "Đổi tên một trong hai rồi bấm lại.", 409)
            p = tep._khong_trung(p)
        dich[d] = p
    try:
        for d, p in dich.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            tam = p.with_name(f".{p.name}.{kho.ma_moi()}")
            tam.write_bytes((goc / d).read_bytes())
            kho.doi_cho(tam, p)
        sang = False
        for d, p in dich.items():
            if p.read_bytes() != (goc / d).read_bytes():
                raise OSError("tệp vừa đổi trong lúc chép")
            den = p.relative_to(ghi_chu.goc_tep(toi["ma"])).as_posix()
            lien_ket += chia_se.bo_tep(b, d, kiem_khach.chuyen_kin if d in ve else None)
            _doi_ban_cu(b, toi["ma"], d, den, d in ve)
            if d in ds:
                kho.ghi(b, "INSERT OR REPLACE INTO tep_doi_rieng(duong, dong, nguoi, luc) VALUES(?,?,?,?)", d, json.dumps(sorted(tep.dau_dong(_chu(b, d)) - tep.dau_dong(ve.get(d, "")))), n["ma"], kho.bay_gio())
            if d in ve:
                tam = (goc / d).with_name(f".{p.name}.{kho.ma_moi()}")
                tam.write_text(ve[d], "utf-8", newline="\n")
                kho.doi_cho(tam, goc / d)
            else:
                (goc / d).unlink()
            _doi_so(b, toi["ma"], d, den, tin, d in ve)
    except PermissionError as e:
        if sang and not str(e.filename or "").startswith(str(goc)):  # chép dở mà hỏng ở phía bên này là tệp gốc đang bị giữ
            raise Loi(f"Zero không ghi được vào bộ não {toi['ten']} nên chưa dời gì.", f"Máy đang không cho ghi vào thư mục {ghi_chu.goc_tep(toi['ma'])}. Xem ổ đĩa đó có đang khoá hay chỉ cho đọc không, rồi bấm lại.", 409) from None
        raise Loi(f"{Path(d).name} đang mở ở chương trình khác nên chưa dời được.", "Đóng tệp đó rồi bấm lại, Zero làm nốt phần còn lại.", 409) from None
    except OSError as e:
        if e.errno == errno.ENOSPC:
            raise Loi(f"Ổ đĩa của bộ não {toi['ten']} đã đầy nên chưa dời gì.", "Dọn bớt chỗ rồi bấm lại.", 409) from None
        raise Loi(f"Chưa dời xong sang bộ não {toi['ten']}: {e.strerror or e}.", "Bấm lại để Zero làm nốt phần còn lại.", 409) from None
    finally:
        for m in (b, toi["ma"]):
            ghi_chu.dong_bo(m, True)
    nhat_ky.ghi(b, "Để chuyện riêng sang bộ não khác", f"{len(ds)} trang, {len(kem)} tệp kèm")
    return {"bo_nao": toi, "trang": len(ds), "tai_lieu": len(kem), "lien_ket": lien_ket, "o_lai": [Path(x).name for x in o_lai], "ve_truoc": [Path(d).stem for d in ve]}


# ---------- đường web ----------
router = APIRouter(prefix="/api/phieu-chot")


@router.get("")
def _xem(tin: str, n: dict = Depends(ai), b: str = Depends(bo)):
    da = [{**json.loads(h["dong"]), "da": h["giu"], "ma": h["ma"]} for h in kho.doc(b, "SELECT * FROM phieu_chot WHERE tin=? AND nguoi=? ORDER BY rowid", tin, n["ma"])]
    cho = _cac_cho(b, n["ma"], tin)
    if cong_su.la_quan_ly(b, n):  # nói trước là bấm một cái thì những nơi nào đổi theo
        lo = gia_moi.the_lo(b, n, tin) if any(x["dan"] for x in cho) else {}
        cho = [x for x in cho if not (x["dan"] in lo and ghi_chu.cac_so(x["cu"]) - ghi_chu.cac_so(x["moi"]) <= lo[x["dan"]])]
        cho = [x if x["hai_dieu"] or x["sap"] else {**x, "se_doi": gia_moi.theo_phieu(b, n, x["cu"], x["moi"], x["ten"])} for x in cho]
    return {"dong": [*da, *cho], "kin": (k := _kin(b, tin)), "ai": nguoi_khac(b, n["ma"]) if k else []}


@router.post("")
def _chot(tin: str = can(), khoa: str = can(), giu: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    return chot(b, n, tin, khoa, giu)


@router.post("/hoan-tac")
def _lui(ma: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    lui(b, n, ma)
    return {}


@router.post("/de-rieng")
def _de_rieng(tin: str = can(), duong: list[str] = Body(), n: dict = Depends(cong_su.quan), b: str = Depends(bo)):
    with ghi_chu.khoa_ghi[b]:
        return de_rieng(b, n, tin, duong)
