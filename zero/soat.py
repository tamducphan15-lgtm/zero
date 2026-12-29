"""Soát một câu trả lời trước khi giao: code trước, có điều nghi hay lượt đã ghi gì thì model khác đọc, sai thì viết lại đúng một lần."""
import asyncio
import difflib
import json
import re
import time

from . import dong_co, gan_harness, hoc, hoi_thoai, ket_noi, kho, khoa, kiem, loi_dan, luot, nhat_ky, quyen
from .loi import Loi
from .nguoi import co_may

CHO_CHAM, CHO_VIET_LAI = 60, 180
KHUON = {"type": "object", "required": ["dat", "vi_sao"], "properties": {
    "dat": {"type": "boolean"},
    "vi_sao": {"type": "string", "description": "Một hoặc hai câu tiếng Việt cho người dùng đọc: chỗ nào sai và sự thật theo các bước là gì. Đạt thì một câu ngắn."}}}
LOAI = {
    "chua_lam": "nói đã làm (gửi, lưu, xoá, đặt, nhớ...) mà các bước không cho thấy đã làm xong",
    "trai_du_lieu": "con số, tên, ngày, sự kiện nói khác kết quả các bước, hoặc tính sai",
    "bia": "con số, tên, ngày của người dùng được nói như thật trong khi không bước nào, hội thoại nào cho biết",
    "giau_loi": "có bước hỏng hay bị từ chối làm kết quả thiếu mà không nhắc",
    "bo_sot": "bỏ hẳn một phần việc được hỏi mà không nói là chưa làm",
    "trai_bai_hoc": "làm ngược một bài học khớp với câu này. Chưa có dịp dùng tới bài học (ví dụ không gọi tên lần nào) thì không phải là trái",
    "dan_sai": "dẫn [[tên trang]] cho một điều mà trang đó, như các bước hay ghi chú đi kèm câu cho thấy, không nói hoặc nói khác; hay trang ghi hai nguồn trái nhau mà chỉ nói một bên như chắc chắn",
    "khong_kiem_duoc": "không dữ liệu nào ở đây xác nhận mà cũng không dữ liệu nào nói ngược lại. Lời về trang Zero (nút, thẻ, chuông, chỗ cất, lấy lại được hay không) mà mục Trang Zero không nói ngược thì luôn là loại này",
}
KHUON_SOAT = {"type": "object", "required": ["cho"], "properties": {"cho": {"type": "array", "description": "Từng chỗ sai. Trống khi không có chỗ nào.", "items": {
    "type": "object", "required": ["trich", "can_cu", "loai", "vi_sao"], "properties": {
        "trich": {"type": "string", "description": "Chép y nguyên câu hay cụm sai trong câu trả lời, nhiều nhất một câu. Trống khi lỗi là thiếu hẳn một phần."},
        "can_cu": {"type": "string", "description": "Dữ liệu nào nói ngược lại, chép ra. Không có thì ghi: không có."},
        "loai": {"type": "string", "enum": list(LOAI)},
        "vi_sao": {"type": "string", "description": "Một câu tiếng Việt cho người dùng đọc: chỗ nào sai và sự thật là gì."}}}}}}
LOI_SOAT = """\
Bạn soát câu trả lời của Zero trước khi người dùng đọc. Chỉ dựa vào dữ liệu đưa ra. Phần lớn câu trả lời không có chỗ sai nào.
Chỗ bạn kể ra sẽ bị sửa thẳng trong câu trả lời, nên chỉ kể khi có căn cứ. Các loại:
""" + "\n".join(f"- {k}: {v}." for k, v in LOAI.items()) + """
Chỉ kể khi người dùng sẽ hiểu sai hoặc làm sai vì chỗ đó. Zero luôn thấy sẵn danh sách công cụ của mình nên nói "không có công cụ" thì không cần bước nào.
Không bắt lỗi văn phong, độ dài, cách trình bày, kiến thức chung, hay điều chỉ là có thể tốt hơn. Số làm tròn, số tính đúng từ dữ liệu là đúng.
Kết quả bước ghi "đã cắt" thì phần không thấy không phải bằng chứng. Mục "Code nghi" có thể nhầm: tự đối chiếu lại từng điều.
vi_sao viết như chính Zero nói với người dùng, {xung}. Không viết hoa cả chữ."""
VIET_LAI = """\
[Zero tự kiểm trước khi giao. Người dùng không thấy tin này.]
Câu trả lời vừa rồi, đúng như người dùng đang thấy:
<dang_hien>
{tra}
</dang_hien>
Có chỗ sai:
{sai}

Người dùng đang đọc câu đó rồi, nên chỉ sửa đúng chỗ sai, mọi chữ khác để nguyên. Mỗi chỗ một khối như sau, không viết gì ngoài các khối:
<sua>
<cu>chép y nguyên từng chữ, từng dấu của câu, dòng hay ô bảng sai trong <dang_hien>, vừa đủ dài để chỉ có một chỗ như vậy</cu>
<moi>chữ thay vào đúng chỗ đó, để trống nếu bỏ hẳn</moi>
</sua>
Số sai kéo theo số khác hay kết luận thì sửa cả những chỗ đó. Chỉ khi hơn nửa câu trả lời phải đổi mới viết lại trọn câu trả lời, không dùng khối nào.
- Lượt này chỉ đọc được tệp. Không làm thêm việc gì, không nói là sẽ làm.
- Việc nào các bước không cho thấy đã xong thì nói rõ là chưa làm, vì sao, cần gì để làm.
- Con số nào dữ liệu không có thì bỏ đi hoặc nói là chưa có số.
- Không nhắc tới việc kiểm lại, không xin lỗi, không viết hoa cả chữ để nhấn.

Câu của người dùng: {cau}"""


async def truoc_khi_giao(l: "luot.Luot") -> None:
    """Đặt l.kiem và có thể thay l.chu. Soát hỏng hay bị dừng giữa chừng thì câu trả lời vẫn được giao."""
    dau, l.kiem = time.monotonic(), {"ket_qua": "bo_qua", "dieu": [], "ms": 0, "model": None}
    try:
        await _soat(l)
    except asyncio.CancelledError:
        asyncio.current_task().uncancel()  # người bấm Dừng lúc đang soát: câu trả lời đã đủ, giao luôn
        l.kiem["dung"] = l.ly_do_dung[0] == "dung"  # Zero đang tắt thì không phải người bấm
    except (Loi, TimeoutError) as e:
        nhat_ky.ghi(l.bo_nao, "Soát câu trả lời hỏng", f"{l.ma}: {e or 'quá lâu'}", loi=True)
    except Exception:
        nhat_ky.log.exception("Soát lượt %s hỏng", l.ma)
    l.kiem["ms"] = int((time.monotonic() - dau) * 1000)


def can_soat(ban: "kiem.LuotXong", nghi: list[dict]) -> bool:
    """Câu nào phải nhờ model khác đọc: code đã nghi, hay lượt có ghi, gửi, xoá gì đó. Nhiều chuyên gia cùng làm thì cũng phải đọc, xem `cac_phieu`."""
    return bool(nghi) or any(kiem.la_ghi(b) for b in ban.buoc)


async def _soat(l: "luot.Luot") -> None:
    ban = _luot_xong(l)
    nghi = await asyncio.to_thread(kiem.soat, ban)
    l.kiem["dieu"] = nghi
    if not can_soat(ban, nghi) and not cac_phieu(l):
        l.kiem["ket_qua"] = "dat"
        return
    l.kiem["model"] = dong_co.model_khac(l.vet.get("model"))
    luot.luu(l)  # Zero tắt ngang lúc này thì câu trả lời đã nằm đủ trong sổ
    l.phat("kiem", trang_thai="dang", chu=dang_soat(ban, nghi), ngo=_so_ngo(nghi))
    cham = await _cham(l, ban, nghi)
    if cham["dat"]:
        l.kiem["ket_qua"] = "dat"
        return
    l.kiem |= {"ket_qua": "con_nghi", "dieu": [*nghi, {"loai": "model", "chi_tiet": cham["vi_sao"]}]}
    luot.luu(l)
    so, trich = _so_ngo(nghi), khoa.che(cham["trich"], l.bi_mat)
    l.phat("kiem", trang_thai="viet_lai", chu=f"Đang sửa lại {', '.join(so)}" if so else "Đang sửa lại chỗ gạch chân" if trich else "Đang sửa lại chỗ chưa khớp", ngo=trich or so)
    moi = await _viet_lai(l)
    if not moi:
        return
    moi, l.kiem["sua"] = va(l.chu, moi)
    if not moi:
        return
    l.kiem["truoc"], l.chu = l.chu, moi
    l.phat("chu_sua", chu=khoa.che(moi, l.bi_mat), sua=khoa.che(l.kiem["sua"], l.bi_mat))  # chỗ sai đổi ngay trên màn, không đợi soát lần hai
    ban = _luot_xong(l)
    nghi = await asyncio.to_thread(kiem.soat, ban)
    l.phat("kiem", trang_thai="viet_lai", chu="Đang soát lại bản vừa sửa")
    try:
        cham = await _cham(l, ban, nghi)
    except (Loi, TimeoutError):
        cham = {"dat": not nghi, "vi_sao": nghi[0]["chi_tiet"] if nghi else ""}
    l.kiem |= {"ket_qua": "da_sua"} if cham["dat"] else {"dieu": [*nghi, {"loai": "model", "chi_tiet": cham["vi_sao"]}]}


_KHOI = re.compile(r"<sua>\s*<cu>(.*?)</cu>\s*<moi>(.*?)</moi>\s*</sua>", re.S)


def _khac(cu: str, moi: str) -> list[dict]:
    """Viết lại cả câu mà thật ra chỉ đổi vài dòng: kể đúng các dòng đó. Đổi quá nửa thì trống, coi như bài mới."""
    a, b = ([d for d in x.splitlines() if d.strip()] for x in (cu, moi))
    doi = [(a[i:j], b[m:n]) for kieu, i, j, m, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if kieu != "equal"]
    return [] if sum(len(x) for x, _ in doi) * 2 > len(a) else [{"cu": "\n".join(x), "moi": "\n".join(y)} for x, y in doi]


def va(cu: str, ra: str) -> tuple[str, list[dict]]:
    """Đặt các chỗ sửa vào câu trả lời. Trả về bản mới và từng chỗ đã đổi. Không khối nào thì `ra` là cả câu viết lại; có khối mà không khối nào khớp thì trống: chưa sửa được gì."""
    khoi = _KHOI.findall(ra)
    if not khoi:
        return ("", []) if "<cu>" in ra else (ra, _khac(cu, ra))
    chu, da = cu, []
    for a, b in khoi:
        a, b = a.strip(), b.strip()
        tim = re.compile(r"\s+".join(map(re.escape, a.split())))  # xuống dòng, dấu cách có khi chép lệch
        if a and a != b and tim.search(chu):
            chu = tim.sub(lambda _: b, chu, count=1)
            da.append({"cu": a, "moi": b})
    return (re.sub(r"\n{3,}", "\n\n", chu).strip() if da else ""), da


def _so_ngo(nghi: list[dict]) -> list[str]:
    return next((m[1].split(", ")[:3] for d in nghi if (m := re.match(r"Không thấy (.+?) trong dữ liệu", d["chi_tiet"]))), [])


_NGO = {"noi_xong": "Đang đối chiếu việc đã nói với các bước đã chạy", "hua_suong": "Đang xem điều đã hẹn có được đặt lịch chưa", "tep_khong_co": "Đang tìm lại tệp được nhắc tới", "so_la": "Đang tính lại các con số",
        "giau_loi": "Đang xem lại bước chưa làm được", "khong_tim": "Đang xem đã tra đủ chỗ chưa", "dan_nguon": "Đang đối chiếu với trang Wiki được dẫn"}


def dang_soat(ban: "kiem.LuotXong", nghi: list[dict]) -> str:
    """Một câu cho người đợi: đang soát đúng thứ gì của câu trả lời vừa viết xong."""
    if so := _so_ngo(nghi):
        return f"Đang đối chiếu {', '.join(so)} với dữ liệu đã đọc"
    if nghi:
        return _NGO.get(nghi[0]["loai"], "Đang đối chiếu với các bước đã chạy")
    tep = next((b["tep"]["duong"].rsplit("/", 1)[-1] for b in reversed(ban.buoc) if b.get("tep")), "")
    return f"Đang đối chiếu với tệp {tep}" if tep else f"Đang đối chiếu với {len(ban.buoc)} bước đã chạy" if ban.buoc else "Đang đọc lại câu trả lời"


def cac_phieu(l: "luot.Luot") -> str:
    """Bài và kết quả từng bước của các chuyên gia đã làm trong lượt này, khi có từ hai người: để người soát thấy hai phiếu trái nhau, thiếu phần, hay sai nguồn."""
    ds = [d for d in l.vet.get("mang", {}).get("cong_su", []) if d["trang_thai"] != "theo"]
    if len(ds) < 2:
        return ""
    ra = []
    for d in ds:
        t = kho.mot(l.bo_nao, "SELECT * FROM tin WHERE ma=?", d["tin"]) or {"trang_thai": "chưa bắt đầu", "chu": "", "cac_buoc": "[]"}
        buoc = "\n".join(f"  - {b['nhan']} [{b['trang_thai']}]: {gon(str(b['ket_qua']), 2500)}" for b in json.loads(t["cac_buoc"]))
        ra.append(f"## {d['ten']} [{t['trang_thai']}]\nĐược giao: {d['giao']}\nCác bước:\n{gon(buoc, 12_000) or '  (không chạy bước nào)'}\nPhiếu:\n{gon(t['chu'], 8000)}")
    return ("\n\n# Phiếu của từng chuyên gia\nSoát thêm, cũng là chỗ sai: hai phiếu nói khác nhau về cùng một điều mà câu trả lời không nói ra; số trong phiếu không khớp kết quả bước của chính người đó mà câu trả lời vẫn chép; "
            "phiếu nói chưa xong hay chưa chắc mà câu trả lời nói như chắc; một phần được hỏi mà không phiếu nào làm và câu trả lời không nói.\n" + "\n\n".join(ra))


async def _viet_lai(l: "luot.Luot") -> str:
    co_cau_ke = any(x is not l and x.hoi_thoai == l.hoi_thoai and x.vao_viec for x in luot.dang_chay.values())  # phiên lúc này nói chuyện khác rồi: nghe kể lại đúng câu cần sửa
    phien = None if co_cau_ke else kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"]
    yc = dong_co.YeuCau(VIET_LAI.format(sai="\n".join("- " + d["chi_tiet"] for d in l.kiem["dieu"]), cau=l.hoi["chu"], tra=l.chu), l.cwd,
                        loi_dan.cua(l)[0], l.tam, {}, {}, co_may(l.nguoi), phien, chi_doc=True, l=l, ke=lambda: luot.ke_ca_luot(l))
    async with asyncio.timeout(CHO_VIET_LAI):
        return (await luot.nghe_claude(l, yc, an_chu=True)).strip()


def _luot_xong(l: "luot.Luot") -> "kiem.LuotXong":
    cu = kho.doc(l.bo_nao, "SELECT ma, cac_buoc, tra_loi_cho FROM tin WHERE (hoi_thoai=? OR tra_loi_cho=?) AND vai='zero' AND ma<>? ORDER BY so", l.hoi_thoai, l.hoi["ma"], l.ma)  # kể cả bản trước của chính câu này: việc nó đã làm vẫn còn nguyên, câu trả lời lại nói "đã ghi tệp" là đúng
    buoc_cu = [(t["tra_loi_cho"], b) for t in cu for b in json.loads(t["cac_buoc"])]
    nen = "\n".join([hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.ma), hoc.cho_loi_dan(l.bo_nao, l.nguoi["ma"], l.rieng)[0], loi_dan.da_biet(l), *(str(b["ket_qua"]) for _, b in buoc_cu)])
    cau = luot.kem_tep(l.hoi["chu"], json.loads(l.hoi["tep"]))
    if c := l.vet.get("sua_cach"):  # lời sửa nằm ở cách làm, không ở bài học, nên phải kể riêng kẻo tưởng Zero tự bịa
        cau += f"\n(Rồi người dùng sửa câu trả lời, từ nay phải theo: {c['dung_la']})"
    return kiem.LuotXong(cau, khoa.che(l.chu, l.bi_mat), [{**b, "ket_qua": l.du.get(b["ma"], b["ket_qua"])} for b in l.buoc.values()],
                         l.cwd, nen, [b for hoi, b in buoc_cu if hoi == l.hoi["ma"]], l.nen, not gan_harness.da_gui(l))


async def _cham(l: "luot.Luot", ban: "kiem.LuotXong", nghi: list[dict]) -> dict:
    return await nguoi_soat(ban, nghi, l.kiem["model"], hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.ma, bo=l.hoi["ma"]), hoc.cho_loi_dan(l.bo_nao, l.nguoi["ma"], l.rieng)[0], l.nguoi["ten"],
                            _tep_moi(l), l.vet, f"\n- Sổ mục của việc dài: đã ghi xong {l.dai['xong']} trên {l.dai['tong']} mục" if l.dai else cac_phieu(l),  # lời gọi xong_muc không thành bước
                            da_biet=loi_dan.da_biet(l), trang=_tren_trang(l), xung=loi_dan.xung(l.nguoi), bo_nao=l.bo_nao, vet=l.kiem, tru=l.vet.get("model") or "")


def _cong_cu_ung_dung(bo_nao: str, buoc: list[dict]) -> str:
    """Mô tả và ý nghĩa từng tham số của công cụ ứng dụng đã gọi. Thiếu nó thì người soát thấy 7250 (nghìn đồng) lại tưởng là gửi sai 7.250.000."""
    ra = {}
    for b in buoc:
        ten = ket_noi.mo_goi(b["ten"], b["tham_so"])[0]
        if ten in ra or not ten.startswith("mcp__") or ten.startswith("mcp__zero__") or not (h := ket_noi.theo_slug(bo_nao, ten.split("__", 2)[1])):
            continue
        if t := next((t for t in ket_noi.cong_cu_da_luu(bo_nao, h["ma"]) if ket_noi.lam_sach(t.name) == ten.split("__", 2)[2]), None):
            o = "; ".join(f"{k}: {v['description']}" for k, v in (t.inputSchema.get("properties") or {}).items() if isinstance(v, dict) and v.get("description"))
            ra[ten] = f"- {t.name}: {gon(t.description or '', 600)}" + (f" Tham số: {gon(o, 900)}" if o else "")
    return "\n".join(ra.values())


async def nguoi_soat(ban: "kiem.LuotXong", nghi: list[dict], model: str, ke: str = "", bai_hoc: str = "", ten: str = "", tep_moi: list = (), vao_vet: dict | None = None, them: str = "", da_biet: str = "", trang: str = "", xung: str = "", **may) -> dict:
    """Model khác đọc câu trả lời cùng bằng chứng, trả về {dat, vi_sao, trich}. `Zero do --cham` gọi thẳng vào đây để đo chính người soát. `may`: bo_nao, vet, tru của `hoi_json`."""
    buoc = "\n".join(f"- {b['nhan']} [{ {'xong': 'xong', 'tu_choi': 'người dùng không cho, CHƯA làm'}.get(b['trang_thai'], 'HỎNG') }] "
                     f"gửi: {gon(json.dumps(b['tham_so'], ensure_ascii=False), 1500)}\n  kết quả: {gon(str(b['ket_qua']), 20_000 if b['ten'] == 'mcp__zero__viec_cua_toi' else 4000)}" for b in [*ban.truoc, *ban.buoc]) + them
    tep = "\n".join(f"- {t.relative_to(ban.thu_muc).as_posix()} ({t.stat().st_size} byte)" for t in tep_moi)
    async with asyncio.timeout(CHO_CHAM):
        ra = await dong_co.hoi_json("\n\n".join([
            f"# Hội thoại trước đó\n{gon(ke, 6000) or '(chưa có)'}",
            f"# Bài học đang bật\n{bai_hoc or '(chưa có)'}",
            f"# Điều Zero đã biết từ trước\n{da_biet or '(chưa có)'}",
            f"# Trang Zero\nLời dặn sẵn cho Zero, nói đúng về nút, thẻ, chuông của trang. Dùng để hiểu câu trả lời, không dùng để bắt lỗi:\n{loi_dan.ve_trang(ten)}{trang}",
            f"# Câu của người dùng, tên {ten}\n{loi_dan.kem_gio(ban.cau)}",
            f"# Các bước đã chạy thật\n{gon(buoc, 60_000) or '(không có bước nào)'}",
            *([f"# Công cụ ứng dụng đã dùng\nĐơn vị và ý nghĩa tham số theo lời của ứng dụng, dùng để hiểu các bước ở trên:\n{cc}"] if may.get("bo_nao") and (cc := _cong_cu_ung_dung(may["bo_nao"], [*ban.truoc, *ban.buoc])) else []),
            f"# Tệp vừa thay đổi trong thư mục làm việc\n{tep or '(không có)'}",
            "# Code nghi\n" + ("\n".join("- " + d["chi_tiet"] for d in nghi) or "(không)"),
            f"# Câu trả lời cần soát\n{ban.tra}"]), LOI_SOAT.format(xung=xung or "xưng hô như trong câu trả lời"), KHUON_SOAT, kho.goc, model, vao_vet, **may)
    cho = [c for c in ra["cho"] if c["loai"] != "khong_kiem_duoc"]
    return {"dat": not cho, "vi_sao": " ".join(c["vi_sao"].strip() for c in cho), "trich": [c["trich"].strip() for c in cho if c["trich"].strip()]}


_BAM = {"dong_y": "đã bấm Đồng ý", "khong": "đã bấm Không"}


def _tren_trang(l: "luot.Luot") -> str:
    """Thứ người dùng đang thấy quanh câu trả lời này mà không nằm trong các bước: thẻ đã hiện cho câu hỏi này, tệp vừa đổi kèm nút trả lại."""
    ra = [f"Thẻ \"{t['nhan']}\", người dùng {_BAM.get(t['trang_thai'], 'chưa bấm')}. Nội dung thẻ: {gon(t['tham_so'], 3000)}"
          for t in kho.doc(l.bo_nao, "SELECT nhan, trang_thai, tham_so FROM the WHERE hoi_thoai=? AND tin IN (SELECT ma FROM tin WHERE tra_loi_cho=?) ORDER BY rowid", l.hoi_thoai, l.hoi["ma"])]
    tep = l.vet.get("mang", {}).get("tep", [])
    if gia := l.vet.get("mang", {}).get("gia_moi"):
        ra.append(f"Dưới câu này: thẻ {gia['doi']}, kể {gia['so']} chỗ của tiệm còn ghi số cũ, bấm một lần là các chỗ đó cùng đổi và lấy lại được")
    ra += [f"Dưới câu này: tệp {t['duong']} " + ("đã xoá, có nút Lấy lại, bấm là tệp về chỗ cũ" if t.get("rac") else "đã sửa, có nút Hoàn tác để về bản trước") for t in tep if t.get("rac") or t.get("ban")]
    if not any(t.get("rac") for t in tep) and any(b["ten"] == "Bash" and quyen._XOA.search(str(b["tham_so"].get("command", ""))) for b in l.buoc.values()):
        ra.append("Dưới câu này không có nút Lấy lại nào: lệnh xoá vừa chạy không có bản nào được giữ")
    return "\nTrên trang lúc này:\n" + "\n".join("- " + d for d in ra) if ra else ""


def _tep_moi(l: "luot.Luot") -> list:
    moc = time.time() - (time.monotonic() - l.bat_dau) - 1
    return [kho.Path(t.path) for t in sorted((t for t in kho.cac_tep(l.cwd) if t.stat().st_mtime > moc), key=lambda t: -t.stat().st_mtime)[:20]]


def gon(chu: str, tran: int) -> str:
    return chu if len(chu) <= tran else f"{chu[:tran * 2 // 3]}\n… (đã cắt {len(chu) - tran} chữ) …\n{chu[-tran // 3:]}"


def mot_dong(k: dict | None) -> str:
    """Một dòng cho nhật ký."""
    return "" if not k else f"Soát: {k['ket_qua']}, {k['ms']} ms" + (f", {'; '.join(d['loai'] for d in k['dieu'])}" if k["dieu"] else "") + ". "
