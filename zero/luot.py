"""Lượt đang chạy: chạy nền, gom sự kiện để phát lại, thẻ chờ người bấm, dừng, chốt kết quả."""
import asyncio
import json
import secrets
import shutil
import time
from collections import OrderedDict

from . import dong_co, hoc, hoi_thoai, ket_noi, kho, khoa, loi_dan, nhat_ky, quyen, soat, tien_bo
from .loi import Loi

cong = 7801
dang_chay: dict[str, "Luot"] = {}
vua_xong: OrderedDict[str, "Luot"] = OrderedDict()
_the_cho: dict[str, asyncio.Future] = {}
_khoa_hoi_thoai: dict[str, asyncio.Lock] = {}
CAT_CHU = 6000


class Luot:
    def __init__(self, bo_nao: str, nguoi: dict, hoi_thoai: str = "", ma: str = "", thu: bool = False, hoi: dict | None = None):
        self.bo_nao, self.nguoi, self.hoi_thoai, self.thu = bo_nao, nguoi, hoi_thoai, thu
        self.hoi = hoi  # tin của người mà lượt này trả lời
        self.ma = ma or kho.ma_moi()
        self.chia = secrets.token_urlsafe(24)
        self.tam = kho.goc / "tam" / self.ma
        self.cwd = kho.thu_muc_tep(bo_nao)
        self.su_kien: list[dict] = []
        self.moi = asyncio.Event()
        self.chu, self.buoc, self.the, self.vet, self.bi_mat = "", {}, {}, {}, []
        self.du: dict[str, str] = {}  # kết quả đủ chữ của từng bước, để kiểm; sổ chỉ giữ bản cắt
        self.tu_choi: set[str] = set()  # bước mà người không bấm Đồng ý
        self.kiem: dict | None = None
        self.doan_moi = False
        self.bat_dau = self.luu_luc = time.monotonic()
        self.ly_do_dung = ("dung", None)
        self.viec: asyncio.Task | None = None

    def phat(self, kieu: str, **kem) -> None:
        self.su_kien.append({"n": len(self.su_kien) + 1, "kieu": kieu, **kem})
        cu, self.moi = self.moi, asyncio.Event()
        cu.set()


def theo_chia(chia: str) -> Luot | None:
    return next((l for l in dang_chay.values() if secrets.compare_digest(l.chia, chia)), None)


async def gui(bo_nao: str, nguoi: dict, ma_ht: str, chu: str, tep: list[str]) -> dict:
    h = hoi_thoai.lay(bo_nao, nguoi["ma"], ma_ht)
    if not chu.strip() and not tep:
        raise Loi("Chưa có chữ nào để gửi.")
    for t in tep:
        if not duong_tep(bo_nao, t).is_file():
            raise Loi(f"Không thấy tệp {t}.", "Gửi lại tệp rồi thử lại.", 404)
    hoi = hoi_thoai.them_tin(bo_nao, ma_ht, "nguoi", chu, tep)
    dap = hoi_thoai.them_tin(bo_nao, ma_ht, "zero", tra_loi_cho=hoi["ma"])
    l = Luot(bo_nao, nguoi, ma_ht, dap["ma"], hoi=hoi)
    if not h["ten"]:
        ten = hoi_thoai.ten_tu_cau(chu) or f"Tệp {tep[0].rsplit('/', 1)[-1]}"
        kho.sua(bo_nao, "hoi_thoai", ma_ht, ten=ten)
        l.phat("ten", ten=ten)
    await _bat_dau(l, kem_tep(chu, tep))
    return dict(zip(("tin_nguoi", "tin_zero"), hoi_thoai.tin_ra(bo_nao, hoi, dap)))


async def sua_va_tra_loi_lai(bo_nao: str, nguoi: dict, ma_tin: str, dung_la: str, khi_nao: str) -> dict:
    """Người bấm Sửa: ghi bài học kèm câu đã hỏi, hoặc ghi là bài cũ bị nhắc lại, rồi trả lời lại chính câu đó."""
    tin = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], ma_tin)
    if tin["vai"] != "zero" or tin["trang_thai"] == "dang":
        raise Loi("Chỉ sửa được câu trả lời đã xong của Zero.", ma=409)
    hoi = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], tin["tra_loi_cho"])
    if not dung_la.strip():
        raise Loi("Chưa viết thế nào mới đúng.")
    trung = await hoc.tim_trung(bo_nao, nguoi["ma"], dung_la, hoi["chu"])
    kho.sua(bo_nao, "tin", ma_tin, bi_sua=1)
    dap = hoi_thoai.them_tin(bo_nao, tin["hoi_thoai"], "zero", tra_loi_cho=hoi["ma"])
    if trung:
        bai = tien_bo.ghi_tai_pham(bo_nao, nguoi["ma"], trung, dap["ma"], dung_la)
    else:
        bai = hoc.them(bo_nao, khi_nao.strip() or f"Khi được hỏi câu như \"{hoi_thoai.ten_tu_cau(hoi['chu'])}\"", dung_la, cau_hoi=hoi["chu"], tin_sai=ma_tin,
                       tin_nho=dap["ma"]) | {"lan": 0}
    await _bat_dau(Luot(bo_nao, nguoi, tin["hoi_thoai"], dap["ma"], hoi=hoi), (
        f"Câu trả lời vừa rồi chưa đúng. Đúng phải là: {dung_la}\n(Đã ghi thành bài học, không cần ghi lại.)\n\n"
        f"Trả lời lại từ đầu cho câu này, viết trọn câu trả lời mới, không nhắc lại chuyện vừa sửa:\n{kem_tep(hoi['chu'], json.loads(hoi['tep']))}"))
    return {"bai_hoc": bai, "tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0]}


async def thu_lai(bo_nao: str, nguoi: dict, ma_tin: str) -> dict:
    """Trả lời lại câu bị lỗi hay bị dừng. Không ghi thêm tin của người. Lượt hỏng mà chưa làm gì thì bỏ hẳn, đã làm gì thì giữ lại làm vết."""
    tin = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], ma_tin)
    if tin["trang_thai"] not in ("loi", "dung") or kho.mot(bo_nao, "SELECT 1 FROM tin WHERE tra_loi_cho=? AND trang_thai='dang'", tin["tra_loi_cho"]):
        raise Loi("Câu này không có gì để thử lại, hoặc đang được trả lời lại.", ma=409)
    hoi, buoc = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], tin["tra_loi_cho"]), json.loads(tin["cac_buoc"])
    if not buoc and not tin["chu"].strip():
        kho.ghi(bo_nao, "DELETE FROM tin WHERE ma=?", ma_tin)
    dap = hoi_thoai.them_tin(bo_nao, tin["hoi_thoai"], "zero", tra_loi_cho=hoi["ma"])
    da = "\n".join(f"- {b['nhan']}: {'ĐÃ XONG' if b['trang_thai'] == 'xong' else 'chưa xong'}" for b in buoc)
    nhac = f"[Lần trả lời trước cho câu này bị đứt giữa chừng. Các bước đã chạy:\n{da}\nViệc đã xong thì không làm lại, chỉ làm tiếp phần còn thiếu.]\n" if buoc else ""
    await _bat_dau(Luot(bo_nao, nguoi, tin["hoi_thoai"], dap["ma"], hoi=hoi), nhac + kem_tep(hoi["chu"], json.loads(hoi["tep"])))
    return {"tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0]}


async def chay_thu(bo_nao: str, nguoi: dict, cau: str) -> tuple[str, list[dict], dict]:
    """Một lượt sạch, không vào sổ, làm trên bản chép của thư mục làm việc. Trả về câu trả lời, các bước, và vết (model, bản Claude Code)."""
    l = Luot(bo_nao, nguoi, thu=True)
    nguon, l.cwd = l.cwd, l.tam / "tep"
    await asyncio.to_thread(shutil.copytree, nguon, l.cwd, ignore=lambda d, ten: [t for t in ten if (kho.Path(d) / t).stat().st_size > 20_000_000])
    await _bat_dau(l, loi_dan.KHI_THU + cau)
    await l.viec
    cuoi = l.su_kien[-1]["tin"]
    if cuoi["trang_thai"] != "xong":
        raise Loi(cuoi["loi"] or "Lượt thử bị dừng.", ma=503)
    return cuoi["chu"], cuoi["buoc"], l.vet


def duong_tep(bo_nao: str, duong: str):
    goc = kho.thu_muc_tep(bo_nao).resolve()
    tep = (goc / duong).resolve()
    if not tep.is_relative_to(goc):
        raise Loi("Tệp này nằm ngoài bộ não đang mở.", ma=403)
    return tep


def kem_tep(chu: str, tep: list[str]) -> str:
    return chu if not tep else f"{chu}\n\n[Tệp gửi kèm, nằm trong thư mục làm việc: {', '.join(tep)}]"


async def _bat_dau(l: Luot, vao: str) -> None:
    dang_chay[l.ma] = l
    l.viec = asyncio.create_task(_chay(l, vao))
    await asyncio.sleep(0)  # vào tới khối try rồi mới trả về, để Dừng sớm mấy cũng có chỗ chốt


async def _chay(l: Luot, vao: str) -> None:
    trang_thai, loi = "loi", None
    try:
        async with _khoa_hoi_thoai.setdefault(l.hoi_thoai or l.ma, asyncio.Lock()):
            l.bat_dau = time.monotonic()
            await _hoi_claude(l, vao)
            trang_thai = "xong"
            if not l.thu:
                await soat.truoc_khi_giao(l)
    except asyncio.CancelledError:
        trang_thai, loi = l.ly_do_dung
        if trang_thai == "loi":
            l.vet["loai_loi"] = "zero"
    except Loi as e:
        loi, l.vet["loai_loi"] = f"{e.loi.rstrip(' .')}. {e.cach_sua or ''}".strip(), e.loai
    except Exception as e:
        nhat_ky.log.exception("Lượt %s hỏng", l.ma)
        l.vet["loai_loi"] = "zero"
        loi = f"Zero gặp lỗi lúc trả lời ({type(e).__name__}: {e}). Gửi lại câu này, nếu vẫn lỗi thì xem zero.log trong thư mục dữ liệu."
    _chot(l, trang_thai, loi)


async def _hoi_claude(l: Luot, vao: str) -> None:
    may_chu, bien, l.bi_mat = ket_noi.cau_hinh(l.bo_nao)
    may_chu["zero"] = {"type": "http", "url": f"http://127.0.0.1:{cong}/mcp/{l.chia}", "alwaysLoad": True}
    phien = None if l.thu else kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"]
    dan, l.vet["bai_hoc"] = loi_dan.dung(l.bo_nao, l.nguoi)
    yc = dong_co.YeuCau(loi_dan.kem_gio(vao), l.cwd, dan, l.tam, may_chu, bien, bool(l.nguoi["la_chu"]), phien)
    try:
        await nghe_claude(l, yc)
    except dong_co.MatPhien:
        yc.phien = None
        cu = hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.ma)
        yc.chu = f"[Hội thoại trước đó, chép lại]\n{cu}\n\n[Câu cần trả lời bây giờ]\n{yc.chu}"
        await nghe_claude(l, yc)
    if not l.chu.strip():
        raise Loi("Claude chạy xong nhưng không viết câu trả lời nào.", "Gửi lại câu này.", loai="model")


async def nghe_claude(l: Luot, yc: dong_co.YeuCau, viet_lai: bool = False) -> str:
    """Đưa từng sự kiện của Claude vào lượt, trả về đoạn chữ cuối. Viết lại thì chữ chưa hiện ra: người đọc chỉ thấy bản đã chốt."""
    cuoi = ""
    async for kieu, *d in dong_co.chay(yc):
        if kieu == "xong":
            cuoi = d[0]
        if viet_lai and kieu in ("chu", "doan", "vet", "xong", "may_chu"):
            continue
        if kieu == "chu":
            them = ("\n\n" if l.doan_moi and l.chu else "") + d[0]
            l.doan_moi = False
            l.chu += them
            l.phat("chu", them=khoa.che(them, l.bi_mat))
        elif kieu == "doan":
            l.doan_moi = True
        elif kieu == "goi" and d[1] not in quyen.BUOC_AN:
            _doi_buoc(l, d[0], ten=d[1], nhan=quyen.nhan_buoc(l.bo_nao, d[1], d[2]), tham_so=_cat(d[2]), ket_qua="", trang_thai="dang")
        elif kieu == "kq" and d[0] in l.buoc:
            l.du[d[0]] = khoa.che(d[1], l.bi_mat)
            _doi_buoc(l, d[0], ket_qua=_cat(d[1]), trang_thai="tu_choi" if d[0] in l.tu_choi else "loi" if d[2] else "xong")
        elif kieu == "vet":
            l.vet |= d[0]
        elif kieu == "phien" and not l.thu:
            kho.sua(l.bo_nao, "hoi_thoai", l.hoi_thoai, phien=d[0])
        elif kieu == "may_chu":
            for s in d[0]:
                if s.get("status") not in ("connected", "pending") and s["name"] != "zero":
                    ten = ket_noi.hong_luc_chay(l.bo_nao, s["name"])
                    _doi_buoc(l, "noi-" + s["name"], ten="ket_noi", nhan=f"Không nối được ứng dụng {ten}", tham_so={},
                              ket_qua="Mở trang Ứng dụng để xem lý do.", trang_thai="loi")
        elif kieu == "xong" and not l.chu.strip():
            l.chu = d[0]
            l.phat("chu", them=khoa.che(d[0], l.bi_mat))
        if not l.thu and (kieu in ("goi", "kq") or time.monotonic() - l.luu_luc > 2):
            l.luu_luc = time.monotonic()
            luu(l)
    return cuoi


def _doi_buoc(l: Luot, ma: str, **doi) -> None:
    l.buoc[ma] = khoa.che({**l.buoc.get(ma, {"ma": ma}), **doi}, l.bi_mat)
    l.phat("buoc", buoc=dict(l.buoc[ma]))


def _cat(vat):
    if isinstance(vat, str):
        return vat if len(vat) <= CAT_CHU else vat[:CAT_CHU] + f"\n… (còn {len(vat) - CAT_CHU} chữ)"
    if isinstance(vat, dict):
        return {k: _cat(v) for k, v in vat.items()}
    return [_cat(v) for v in vat] if isinstance(vat, list) else vat


def luu(l: Luot, **cot) -> None:
    kho.sua(l.bo_nao, "tin", l.ma, chu=khoa.che(l.chu, l.bi_mat), cac_buoc=json.dumps(list(l.buoc.values()), ensure_ascii=False),
            kiem=json.dumps(khoa.che(l.kiem, l.bi_mat), ensure_ascii=False) if l.kiem else None, **cot)


def _chot(l: Luot, trang_thai: str, loi: str | None) -> None:
    for ma in l.the:
        _dong_the(l, ma, "het_han")
    for b in list(l.buoc.values()):
        if b["trang_thai"] == "dang":
            _doi_buoc(l, b["ma"], trang_thai="loi", ket_qua=b["ket_qua"] or "Chưa xong thì lượt dừng.")
    ms = int((time.monotonic() - l.bat_dau) * 1000)
    if l.thu:
        tin = {"ma": l.ma, "vai": "zero", "chu": khoa.che(l.chu, l.bi_mat), "buoc": list(l.buoc.values()), "trang_thai": trang_thai, "loi": loi, "ms": ms}
    else:
        try:
            luu(l, trang_thai=trang_thai, loi=khoa.che(loi, l.bi_mat), ms=ms, vet=json.dumps(l.vet))
            kho.sua(l.bo_nao, "hoi_thoai", l.hoi_thoai, luc=kho.bay_gio())
        finally:
            tin = hoi_thoai.tin_ra(l.bo_nao, kho.mot(l.bo_nao, "SELECT * FROM tin WHERE ma=?", l.ma))[0]
    l.phat("xong", tin=tin)
    dang_chay.pop(l.ma, None)
    l.du.clear()
    vua_xong[l.ma] = l
    if len(vua_xong) > 100:
        vua_xong.popitem(last=False)
    shutil.rmtree(l.tam, ignore_errors=True)
    nhat_ky.ghi(l.bo_nao, "Lượt " + trang_thai, f"{l.ma} {ms} ms, {len(l.buoc)} bước. {soat.mot_dong(l.kiem)}{loi or ''}", loi=trang_thai == "loi")


async def nghe(bo_nao: str, ma: str, tu: int):
    """Phát lại từ sự kiện `tu` rồi chạy tiếp tới dòng xong."""
    l = dang_chay.get(ma) or vua_xong.get(ma)
    if not l:
        yield {"n": max(tu, 1), "kieu": "xong", "tin": hoi_thoai.tin_ra(bo_nao, kho.mot(bo_nao, "SELECT * FROM tin WHERE ma=?", ma))[0]}
        return
    i = max(tu, 1) - 1
    while True:
        moi = l.moi
        if l.ma not in dang_chay:
            i = min(i, len(l.su_kien) - 1)
        for sk in l.su_kien[i:]:
            yield sk
            i += 1
            if sk["kieu"] == "xong":
                return
        await moi.wait()


async def dung(ma: str) -> None:
    l = dang_chay.get(ma)
    if l:
        l.viec.cancel()
        await asyncio.wait([l.viec], timeout=10)


async def dung_het(ly_do: str) -> None:
    viec = [l.viec for l in dang_chay.values()]
    for l in list(dang_chay.values()):
        l.ly_do_dung = ("loi", ly_do)
        l.viec.cancel()
    if viec:
        await asyncio.wait(viec, timeout=10)


async def hien_the(l: Luot, nhan: str, cong_cu: str, tham_so: dict, buoc: str | None = None) -> tuple[bool, str]:
    """Hiện thẻ, đợi người bấm tối đa mười phút. Trả về (được làm, lời nói lại cho model)."""
    if l.thu:
        return False, quyen.CHAY_THU
    the = {"ma": kho.ma_moi(), "tin": l.ma, "nhan": nhan, "cong_cu": cong_cu, "tham_so": khoa.che(_cat(tham_so), l.bi_mat), "trang_thai": "cho", "buoc": buoc}
    kho.them(l.bo_nao, "the", **{**the, "tham_so": json.dumps(the["tham_so"], ensure_ascii=False)}, hoi_thoai=l.hoi_thoai, luc=kho.bay_gio())
    doi = _the_cho[the["ma"]] = asyncio.get_running_loop().create_future()
    l.the[the["ma"]] = the
    l.phat("the", the=the)
    try:
        kq = await asyncio.wait_for(doi, dong_co.DOI_NGUOI_BAM)
    except TimeoutError:
        kq = "het_han"
    _dong_the(l, the["ma"], kq)
    if kq != "dong_y" and buoc:
        l.tu_choi.add(buoc)
    return kq == "dong_y", {"dong_y": "", "khong": f"{l.nguoi['ten']} đã bấm Không. Việc này CHƯA làm. Đừng tìm đường khác, nói rõ là chưa làm.",
                            "het_han": "Mười phút không ai bấm. Việc này CHƯA làm. Nói rõ là chưa làm và cần bấm Đồng ý."}[kq]


def _dong_the(l: Luot, ma: str, kq: str) -> None:
    doi = _the_cho.pop(ma, None)
    if not doi:
        return
    if not doi.done():
        doi.set_result(kq)
    the = l.the[ma]
    kho.sua(l.bo_nao, "the", ma, trang_thai=kq)
    l.phat("the", the={**the, "trang_thai": kq})
    nhat_ky.ghi(l.bo_nao, f"Thẻ {kq}", f"{the['nhan']} {json.dumps(the['tham_so'], ensure_ascii=False)}")


def bam(bo_nao: str, nguoi: str, ma: str, dong_y: bool) -> None:
    t = kho.mot(bo_nao, "SELECT t.* FROM the t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.ma=? AND h.nguoi=?", ma, nguoi)
    if not t:
        raise Loi("Không có thẻ này.", ma=404)
    doi = _the_cho.get(ma)
    if not doi or doi.done():
        raise Loi("Thẻ này đã xong hoặc đã hết hạn.", "Nhắn lại để Zero làm lại.", 409)
    doi.set_result("dong_y" if dong_y else "khong")


def don_sau_khi_tat() -> None:
    """Lúc mở lại: lượt dở dang của lần chạy trước thành lỗi có lý do, thẻ cũ hết hạn."""
    for bo_nao in kho.moi_bo_nao():
        kho.ghi(bo_nao, "UPDATE tin SET trang_thai='xong' WHERE trang_thai='dang' AND kiem IS NOT NULL")  # đã trả lời đủ, chỉ đang soát dở
        n = kho.ghi(bo_nao, "UPDATE tin SET trang_thai='loi', loi=? WHERE trang_thai='dang'",
                    "Zero bị tắt lúc đang trả lời câu này. Xem lại các bước đã chạy, rồi gửi lại nếu cần.")
        kho.ghi(bo_nao, "UPDATE the SET trang_thai='het_han' WHERE trang_thai='cho'")
        if n:
            nhat_ky.ghi(bo_nao, "Dọn sau khi tắt", f"{n} lượt dở dang")
    shutil.rmtree(kho.goc / "tam", ignore_errors=True)
