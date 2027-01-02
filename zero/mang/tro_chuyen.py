"""Khung trò chuyện, phần ngoài lõi: ghim, cất, chưa đọc, thùng rác của một cuộc; ghim, cảm xúc, trích dẫn của một tin; nhắn thêm khi Zero đang làm; tua lại thành nhánh mới; gợi ý câu tiếp theo; tên tự đặt."""

import asyncio
import json
import re
from collections.abc import Iterator
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Body, Depends
from fastapi.responses import Response

from .. import dong_co, hoi_thoai, kho, luot, nhat_ky, quyen, sinh_tep
from ..duong import ai, bo, can
from ..loi import Loi
from ..xung_ho import anh
from . import tep

# cuoc: phần của chính cuộc đó. rac_luc: vào thùng rác lúc nào (hoi_thoai.an=1). may: model riêng của cuộc khi chọn bằng lệnh, JSON. gon: bản tóm tắt thay cho mọi tin tới gon_so. mang, mang_thoi: mảng việc của cuộc, và đã thôi mời đưa vào mảng, xem `cuoc_mang.py`.
# ban, ban_cat: các bản của một câu, xem `hoi_thoai.py`.
# cuoc_cua: phần của riêng từng người, vì một cuộc trong dự án có vài người xem. ghim: số lớn đứng trước, 0 là không ghim. doc_so: đã đọc tới tin số mấy.
BANG = [
    """
    CREATE TABLE cuoc(ma TEXT PRIMARY KEY, rac_luc TEXT NOT NULL DEFAULT '', may TEXT NOT NULL DEFAULT '', gon TEXT NOT NULL DEFAULT '', gon_so INTEGER NOT NULL DEFAULT 0, gon_luc TEXT NOT NULL DEFAULT '');
    CREATE TABLE cuoc_cua(cuoc TEXT NOT NULL, nguoi TEXT NOT NULL, ghim INTEGER NOT NULL DEFAULT 0, cat_luc TEXT NOT NULL DEFAULT '', doc_so INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(cuoc, nguoi));
    CREATE TABLE tin_dau(tin TEXT PRIMARY KEY, cam_xuc TEXT NOT NULL DEFAULT '', ghim_luc TEXT NOT NULL DEFAULT '', goi_y TEXT);
    CREATE TABLE tc_dat(nguoi TEXT PRIMARY KEY, goi_y INTEGER NOT NULL DEFAULT 1);
    INSERT INTO cuoc_cua(cuoc, nguoi, doc_so) SELECT ma, nguoi, ifnull((SELECT max(so) FROM tin WHERE hoi_thoai=h.ma), 0) FROM hoi_thoai h;
    INSERT INTO cuoc(ma, rac_luc) SELECT ma, strftime('%Y-%m-%dT%H:%M:%S', 'now', 'localtime') FROM hoi_thoai WHERE an=1;
""",
    """
    CREATE TABLE ban(tin TEXT PRIMARY KEY, nhom TEXT NOT NULL);
    CREATE INDEX ban_theo_nhom ON ban(nhom);
    CREATE TABLE ban_cat(ma TEXT PRIMARY KEY, cuoc TEXT NOT NULL);
    CREATE INDEX ban_cat_theo_cuoc ON ban_cat(cuoc);
""",
    """
    ALTER TABLE cuoc ADD COLUMN mang TEXT NOT NULL DEFAULT '';
    ALTER TABLE cuoc ADD COLUMN mang_thoi INTEGER NOT NULL DEFAULT 0;
""",
]
GIU_RAC = timedelta(days=30)
CAM_XUC = {"thich": "Thích", "dung_y": "Đúng ý", "vui": "Vui", "bat_ngo": "Bất ngờ", "chua_tot": "Chưa tốt", "sai": "Sai"}
MODEL_RE, DAI_TEN = "haiku", 40  # câu đầu ngắn hơn chừng này chữ thì chính nó đã là tên tốt
DAT_TEN = True
router = APIRouter()


# ---------- một cuộc ----------
def dat_cua(bo_nao: str, nguoi: str, cuoc: str, **cot) -> None:
    kho.ghi(
        bo_nao,
        f"INSERT INTO cuoc_cua(cuoc, nguoi, {', '.join(cot)}) VALUES(?, ?{', ?' * len(cot)}) ON CONFLICT(cuoc, nguoi) DO UPDATE SET {', '.join(f'{c}=excluded.{c}' for c in cot)}",
        cuoc,
        nguoi,
        *cot.values(),
    )


def dat_cuoc(bo_nao: str, cuoc: str, **cot) -> None:
    kho.ghi(
        bo_nao,
        f"INSERT INTO cuoc(ma, {', '.join(cot)}) VALUES(?{', ?' * len(cot)}) ON CONFLICT(ma) DO UPDATE SET {', '.join(f'{c}=excluded.{c}' for c in cot)}",
        cuoc,
        *cot.values(),
    )


def doc_toi(bo_nao: str, nguoi: str, cuoc: str, da_doc: bool = True) -> None:
    so = kho.mot(bo_nao, "SELECT ifnull(max(so), 0) so FROM tin WHERE hoi_thoai=?", cuoc)["so"]
    dat_cua(bo_nao, nguoi, cuoc, doc_so=so if da_doc else 0)


@router.patch("/api/cuoc/{ma}")
def _sua(ma: str, than: dict = Body(), n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.lay(b, n["ma"], ma)
    if "ghim" in than:
        dat_cua(
            b,
            n["ma"],
            ma,
            ghim=kho.mot(b, "SELECT ifnull(max(ghim), 0)+1 so FROM cuoc_cua WHERE nguoi=?", n["ma"])["so"] if than["ghim"] else 0,
        )
    if "cat" in than:
        dat_cua(b, n["ma"], ma, cat_luc=kho.bay_gio() if than["cat"] else "", ghim=0)
    if "da_doc" in than:
        doc_toi(b, n["ma"], ma, bool(than["da_doc"]))
    return {}


@router.post("/api/cuoc/xep")
def _xep(cuoc: list[str] = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Thứ tự mới của các cuộc đang ghim, trên xuống."""
    for i, m in enumerate(reversed(cuoc), 1):
        kho.ghi(b, "UPDATE cuoc_cua SET ghim=? WHERE cuoc=? AND nguoi=? AND ghim>0", i, m, n["ma"])
    return {}


@router.get("/api/hoi-thoai/{ma}/xuat")
def _xuat(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    from urllib.parse import quote

    ten, chu = hoi_thoai.xuat(b, n["ma"], ma)
    return Response(
        chu, media_type="text/markdown; charset=utf-8", headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(ten)}"}
    )


# ---------- thùng rác ----------
def xoa_han(bo_nao: str, ma: str) -> None:
    if any(l.hoi_thoai == ma for l in luot.dang_chay.values()):
        raise Loi("Zero còn đang trả lời trong cuộc này.", "Bấm Dừng trước.", 409)
    with hoi_thoai.ghi_lien(bo_nao) as con:
        _xoa(con, *(x["ma"] for x in con.execute("SELECT ma FROM ban_cat WHERE cuoc=?", (ma,)).fetchall()), ma)


def _xoa(con, *cuoc: str) -> None:
    """Các bản đã cất đứng trước cuộc của chúng."""
    tin = "(SELECT ma FROM tin WHERE hoi_thoai=?)"
    for m in cuoc:
        for lenh in (
            f"DELETE FROM tin_dau WHERE tin IN {tin}",
            f"DELETE FROM ban WHERE tin IN {tin}",
            "DELETE FROM viec_dai WHERE hoi_thoai=?",
            "DELETE FROM the WHERE hoi_thoai=?",
            "DELETE FROM bao WHERE hoi_thoai=?",
            "UPDATE viec SET hoi_thoai='' WHERE hoi_thoai=?",
            "DELETE FROM phong_con WHERE con=?",
            "DELETE FROM cuoc WHERE ma=?",
            "DELETE FROM cuoc_cua WHERE cuoc=?",
            "DELETE FROM at_trang WHERE hoi_thoai=?",
            "DELETE FROM tin WHERE hoi_thoai=?",
            "DELETE FROM ban_cat WHERE ma=?",
            "DELETE FROM hoi_thoai WHERE ma=?",
        ):
            con.execute(lenh, (m,))


def noi_lai_ban(bo_nao: str) -> None:
    """Lúc Zero mở. Bản Zero đời trước không biết các bản của một câu: sửa câu, thử lại hay xoá hẳn cuộc bằng nó rồi lên lại thì có bản đã cất mất chỗ nối.
    Bản nào còn bản cùng câu ở một cuộc khác thì về cuộc đó. Câu trả lời thế chỗ mà chưa vào hàng thì vào hàng. Cuộc không còn thì bản của nó cũng bỏ. Còn lại thì thành một cuộc riêng trong Đã cất, không tin nào mất lối tới."""
    with hoi_thoai.ghi_lien(bo_nao) as con:
        for _ in range(100):  # mỗi vòng nối thêm một tầng bản lồng nhau. Có trần, kẻo sổ lạ làm Zero không mở lên được
            if not any([_noi_lai(con, dict(k)) for k in con.execute("SELECT * FROM ban_cat").fetchall()]):
                break


def _noi_lai(con, k: dict) -> bool:
    """Trả về có đổi gì không."""
    if nay := hoi_thoai.dang_xem(con, k["ma"]):
        cha = con.execute(
            "SELECT cuoc FROM ban_cat WHERE ma=?", (nay["hoi_thoai"],)
        ).fetchone()  # nằm giữa một bản cũng đang cất: theo cuộc của bản đó
        return bool(
            con.execute("UPDATE ban_cat SET cuoc=?1 WHERE ma=?2 AND cuoc<>?1", (cha["cuoc"] if cha else nay["hoi_thoai"], k["ma"])).rowcount
        )
    dau = con.execute("SELECT ma, so, vai, tra_loi_cho FROM tin WHERE hoi_thoai=? ORDER BY so LIMIT 1", (k["ma"],)).fetchone()
    if not dau or not con.execute("SELECT 1 FROM hoi_thoai WHERE ma=?", (k["cuoc"],)).fetchone():
        _xoa(con, k["ma"])
        return True
    the_cho = (
        dau["vai"] == "zero"
        and con.execute(
            "SELECT ma FROM tin WHERE hoi_thoai=? AND vai='zero' AND tra_loi_cho=? AND so>? AND ma NOT IN (SELECT tin FROM ban) ORDER BY so LIMIT 1",
            (k["cuoc"], dau["tra_loi_cho"], dau["so"]),
        ).fetchone()
    )
    if the_cho and con.execute("INSERT INTO ban(tin, nhom) SELECT ?, nhom FROM ban WHERE tin=?", (the_cho["ma"], dau["ma"])).rowcount:
        return True
    con.execute("UPDATE hoi_thoai SET loai='', an=0, ten=ten||', bản trước' WHERE ma=?", (k["ma"],))
    con.execute(
        "INSERT OR REPLACE INTO cuoc_cua(cuoc, nguoi, cat_luc, doc_so) SELECT h.ma, h.nguoi, ?, (SELECT max(so) FROM tin WHERE hoi_thoai=h.ma) FROM hoi_thoai h WHERE h.ma=?",
        (kho.bay_gio(), k["ma"]),
    )
    con.execute("DELETE FROM ban_cat WHERE ma=?", (k["ma"],))
    return True


def don_rac() -> None:
    moc = (datetime.now().astimezone() - GIU_RAC).isoformat(timespec="seconds")
    for b in kho.moi_bo_nao():
        for c in kho.doc(b, "SELECT c.ma FROM cuoc c JOIN hoi_thoai h ON h.ma=c.ma WHERE h.an=1 AND c.rac_luc<>'' AND c.rac_luc<?", moc):
            xoa_han(b, c["ma"])


async def chay_nen() -> None:
    while True:
        try:
            await asyncio.to_thread(don_rac)
        except Exception:
            nhat_ky.log.exception("Không dọn được thùng rác trò chuyện")
        await asyncio.sleep(3600)


@router.delete("/api/cuoc/{ma}")
def _xoa_han(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    if not hoi_thoai.cua_minh(b, n["ma"], ma)["an"]:
        raise Loi("Cuộc này chưa ở thùng rác.", ma=409)
    xoa_han(b, ma)
    return {}


# ---------- một tin: ghim, cảm xúc ----------
def _dat_tin(bo_nao: str, tin: str, **cot) -> None:
    ((k, v),) = cot.items()
    kho.ghi(bo_nao, f"INSERT INTO tin_dau(tin, {k}) VALUES(?, ?) ON CONFLICT(tin) DO UPDATE SET {k}=excluded.{k}", tin, v)


@router.post("/api/tin/{ma}/ghim")
def _ghim(ma: str, bat: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    hoi_thoai.lay_tin(b, n["ma"], ma)
    _dat_tin(b, ma, ghim_luc=kho.bay_gio() if bat else "")
    return {}


@router.post("/api/tin/{ma}/cam-xuc")
def _cam_xuc(ma: str, ten: str = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    if hoi_thoai.lay_tin(b, n["ma"], ma)["vai"] != "zero" or ten and ten not in CAM_XUC:
        raise Loi("Không thả được cảm xúc này.")
    _dat_tin(b, ma, cam_xuc=ten)
    return {}


# ---------- nhắn thêm khi Zero đang làm ----------
_cho: dict[str, list[dict]] = {}  # lượt đang chạy → các tin nhắn thêm chưa tới tay nó
_het: set[str] = set()  # lượt đã qua chỗ nhận thêm: tin mới phải xếp hàng


async def nhan_them(bo_nao: str, nguoi: dict, ma_ht: str, chu: str, tep_: list[str], trang: dict | None = None) -> dict:
    """Nối vào câu Zero đang làm. Câu đó vừa xong hay chưa tới lượt thì thành một câu mới như thường."""
    h = hoi_thoai.lay(bo_nao, nguoi["ma"], ma_ht)
    l = next(
        (
            l
            for l in luot.dang_chay.values()
            if l.bo_nao == bo_nao and l.hoi_thoai == ma_ht and l.vao_viec and l.ma not in _het and l.nguoi["ma"] == nguoi["ma"]
        ),
        None,
    )
    if not l or h["loai"] == "team" or not chu.strip() or any(not luot.duong_tep(bo_nao, t).is_file() for t in tep_):
        return await luot.gui(bo_nao, nguoi, ma_ht, chu, tep_, trang=trang)
    trang = dict(trang or {})
    ma = trang.pop("ma_tin", "")
    if da := luot.da_nhan(bo_nao, nguoi, ma):
        return da
    t = hoi_thoai.them_tin(bo_nao, ma_ht, "nguoi", chu, tep_, vet={"noi": l.ma, **({"trang": trang} if trang else {})}, ma=ma)
    _cho.setdefault(l.ma, []).append(t)
    return {"tin_nguoi": hoi_thoai.tin_ra(bo_nao, t)[0]}


@router.post("/api/hoi-thoai/{ma}/noi")
async def _noi(
    ma: str,
    chu: str = can(),
    tep: list[str] = Body([], embed=True),
    trang: dict | None = Body(None, embed=True),
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    return await nhan_them(b, n, ma, chu, tep, trang)


def _chu_noi(bo_nao: str, ds: list[dict]) -> str:
    for t in ds:
        kho.ghi(bo_nao, "UPDATE tin SET vet=json_set(vet, '$.noi_doc', 1) WHERE ma=?", t["ma"])
    return "\n\n".join(_trich(t) + luot.kem_tep(t["chu"], json.loads(t["tep"])) for t in ds)


TRINH_BAY = """\
- Trang vẽ được ba loại khối, viết JSON đúng khuôn, chỉ dùng khi giúp hiểu nhanh hơn chữ. Số lấy từ công cụ, không làm tròn.
  So sánh từ bốn số trở lên, hay số theo thời gian: ```bieu-do rồi {"loai":"cot" hoặc "duong","tieu_de":"","don_vi":"đ","nhan":["T1","T2"],"chuoi":[{"ten":"Quán A","so":[1200000,1500000]}]}, tối đa bốn chuỗi cùng đơn vị. Đã có biểu đồ thì không lặp lại bằng bảng.
  Cần người dùng cho từ ba thông tin trở lên mới làm tiếp được: ```bieu-mau rồi {"tieu_de":"","o":[{"ten":"Ngày khai trương","kieu":"chu|so|ngay|chon|dai|tick","chon":[],"can":true}],"nut":"Gửi"}, viết xong thì dừng đợi. Hỏi một điều thì vẫn `hoi_lai`.
  Trả lời xong mà còn việc rõ ràng nên làm tiếp (soạn thư cho khách vừa nhắc, đặt nhắc hạn vừa thấy, làm bảng từ số vừa tính): cuối câu trả lời thêm ```viec-tiep rồi [{"nhan":"Soạn thư cho chị Hạnh","cau":"Soạn thư trả lời chị Hạnh về giá ghế"}], từ một tới ba nút. `nhan` dưới sáu chữ, bắt đầu bằng động từ. `cau` là lời của người dùng, đủ để làm ngay, không thêm điều họ chưa xác nhận. Việc đã xong hẳn, hay chỉ là câu hỏi đáp ngắn, thì không thêm nút.
  Trang HTML, công cụ nhỏ bấm được: ghi thành tệp .html trọn trong một tệp rồi dẫn liên kết, bấm vào là mở ngay cạnh khung chat.
"""


def nhac_buoc(l) -> str:
    if not (ds := _cho.pop(l.ma, None)):
        return ""
    chu = _chu_noi(l.bo_nao, ds)
    l.hoi = {**l.hoi, "chu": f"{l.hoi['chu']}\n\n[Nhắn thêm giữa chừng] {chu}"}
    return f"{l.nguoi['ten']} vừa nhắn thêm trong lúc bạn đang làm. Đây là lời của chính {l.nguoi['ten']}, tính luôn vào câu đang trả lời; trái lời trước thì theo lời này:\n{chu}"


async def truoc_giao(l) -> None:
    """Lời nhắn tới sau bước cuối cùng thì chưa ai đưa cho model: làm nốt trong cùng phiên rồi mới giao."""
    try:
        while nhac := nhac_buoc(l):
            cu, ke = l.chu, luot.ke_ca_luot(l)  # `nghe_claude` xoá chữ đang có trước khi hỏi
            yc = luot.yeu_cau(
                l,
                nhac + "\n\nLàm theo lời đó rồi viết lại trọn câu trả lời, giữ phần đã đúng, không nhắc tới việc viết lại.",
                kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"],
            )
            yc.ke = lambda ke=ke: ke
            try:
                await luot.nghe_claude(l, yc)
            finally:
                l.chu = l.chu if l.chu.strip() else cu
    finally:
        _het.add(l.ma)


# ---------- đi kèm câu hỏi ----------
def _trich(t: dict) -> str:
    doan = str((json.loads(t["vet"]).get("trang") or {}).get("trich") or "")[:6000]
    return f"[Trích từ cuộc này, câu dưới đang hỏi về đoạn đó:\n{doan}]\n" if doan else ""


def kem_cau(l) -> str:
    ra = ""
    dang = {x.ma for x in luot.dang_chay.values()}
    if lo := [
        t
        for t in kho.doc(
            l.bo_nao,
            "SELECT * FROM tin WHERE hoi_thoai=? AND vai='nguoi' AND vet ->> '$.noi' IS NOT NULL AND vet ->> '$.noi_doc' IS NULL ORDER BY so",
            l.hoi_thoai,
        )
        if json.loads(t["vet"])["noi"] not in dang
    ]:
        ra += f"[{l.nguoi['ten']} đã nhắn thêm lúc câu trước đang chạy mà câu đó dừng trước khi kịp đọc:\n{_chu_noi(l.bo_nao, lo)}]\n"
    truoc = kho.mot(
        l.bo_nao,
        "SELECT d.cam_xuc FROM tin t JOIN tin_dau d ON d.tin=t.ma WHERE t.hoi_thoai=? AND t.vai='zero' AND t.so=(SELECT max(so) FROM tin WHERE hoi_thoai=t.hoi_thoai AND vai='zero' AND so<?)",
        l.hoi_thoai,
        l.hoi["so"],
    )
    if truoc and truoc["cam_xuc"]:
        ra += f'[{l.nguoi["ten"]} đã thả "{CAM_XUC[truoc["cam_xuc"]]}" cho câu trả lời ngay trước.]\n'
    return ra + _lam_o_ban_khac(l) + _trich(l.hoi)


def _lam_o_ban_khac(l) -> str:
    """Lật về bản cũ thì phiên của bản đó không biết các bản kia đã sửa tệp, đã gửi gì. Không kể ra là Zero chối việc chính mình làm."""
    da = []
    for k in kho.doc(
        l.bo_nao,
        "SELECT min(t.so) so, t.hoi_thoai FROM ban_cat k JOIN tin t ON t.hoi_thoai=k.ma WHERE k.cuoc=? GROUP BY k.ma ORDER BY so",
        l.hoi_thoai,
    ):
        for v in (x for nhom in _da_lam(l.bo_nao, k) for x in nhom):
            da += [v] if v not in da else []
    if not da:
        return ""
    return (
        f"[Cuộc này có bản khác mà {l.nguoi['ten']} đang không xem. Ở bản đó chính bạn đã làm thật các việc sau, kết quả vẫn còn: {'; '.join(da[-12:])}. "
        "Hỏi tới thì nói là em làm ở một bản khác của cuộc này, đừng nói không phải mình làm. Không ai hỏi thì đừng nhắc.]\n"
    )


# ---------- tua lại từ một câu ----------
def _lam_tu(bo_nao: str, tin: dict) -> Iterator[tuple[list[dict], list[dict]]]:
    """(các bước đã chạy hay có thể đã chạy, các tệp đã đổi) của từng câu trả lời từ tin này trở đi. Thẻ chưa được bấm Đồng ý thì việc của nó chắc chắn chưa chạy."""
    for t in kho.doc(
        bo_nao, "SELECT ma, vet, cac_buoc FROM tin WHERE hoi_thoai=? AND vai='zero' AND so>=? ORDER BY so", tin["hoi_thoai"], tin["so"]
    ):
        chua = {c["buoc"] for c in kho.doc(bo_nao, "SELECT buoc FROM the WHERE tin=? AND trang_thai<>'dong_y'", t["ma"])}
        yield (
            [b for b in json.loads(t["cac_buoc"]) if b["trang_thai"] != "tu_choi" and b["ma"] not in chua],
            json.loads(t["vet"]).get("mang", {}).get("tep", []),
        )


def _tep_sau(bo_nao: str, tin: dict) -> dict[str, dict]:
    """Tệp Zero đã sửa hay xoá từ tin này trở đi, mỗi tệp kèm bản trước lần đổi đầu tiên."""
    ra: dict[str, dict] = {}
    for x in [x for _, tep_ in _lam_tu(bo_nao, tin) for x in tep_]:
        if not x.get("moi"):  # tệp mới tinh thì không có bản trước để trả về
            ra.setdefault(x["duong"], x)
    return ra


CO_THE = " (có thể đã chạy)"
XEM_LAI = f'\nViệc ghi "{CO_THE.strip(" ()")}" thì xem nó đã có kết quả chưa rồi mới tính, không xem được thì hỏi, đừng làm lại ngay.'


def _da_lam(bo_nao: str, tin: dict) -> tuple[list[str], list[str]]:
    """Việc có hậu quả từ tin này trở đi, bằng lời người đọc được: (đổi tệp, việc khác). Bước báo lỗi hay bị dừng ngang thì không ai chắc nó chưa chạy, như thư đã đi mà lời đáp chưa về."""
    doi_tep, khac = {}, {}
    for buoc, tep_ in _lam_tu(bo_nao, tin):
        for b in buoc:
            if quyen.co_hau_qua(bo_nao, b):
                (doi_tep if b["ten"] in sinh_tep.GHI else khac)[b["nhan"] + ("" if b["trang_thai"] == "xong" else CO_THE)] = 1
        for x in tep_:  # tệp đổi bằng lệnh máy không có bước ghi riêng
            ten = x["duong"].rsplit("/", 1)[-1]
            if not any(ten in n for n in doi_tep):
                doi_tep[f"{'Xoá' if x.get('rac') else 'Ghi'} {ten}"] = 1
    return list(doi_tep), list(khac)


@router.get("/api/tin/{ma}/tua-lai")
def _xem_tua(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Sau câu này Zero đã đổi tệp nào, đã làm việc gì khác, để trang hỏi trước khi sửa câu."""
    t = _cau_hoi(b, n["ma"], ma)
    return {"tep": list(_tep_sau(b, t)), "da_lam": _da_lam(b, t)[1]}


def _cau_hoi(bo_nao: str, nguoi: str, ma: str) -> dict:
    t = hoi_thoai.lay_tin(bo_nao, nguoi, ma)
    if t["vai"] != "nguoi" or hoi_thoai.lay(bo_nao, nguoi, t["hoi_thoai"])["loai"] == "team":
        raise Loi(f"Chỉ sửa và hỏi lại được một câu của {anh(nguoi)} trong cuộc riêng.")
    return t


@router.post("/api/tin/{ma}/tua-lai")
def tua_lai(ma: str, tra_tep: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    """Cuộc mới có mọi tin trước câu này; cuộc cũ còn nguyên. `tra_tep`: tệp Zero đã sửa từ câu này trở đi về lại bản trước đó."""
    t = _cau_hoi(b, n["ma"], ma)
    h = hoi_thoai.lay(b, n["ma"], t["hoi_thoai"])
    moi = hoi_thoai.tao(b, n["ma"], ten=f"Nhánh: {(h['ten'] or hoi_thoai.TEN_TRONG).removeprefix('Nhánh: ')}")
    doi, g = {}, kho.mot(b, "SELECT gon, gon_so, gon_luc, may, mang FROM cuoc WHERE ma=?", h["ma"])
    with kho.mo(b) as con:
        for x in con.execute(
            "SELECT * FROM tin WHERE hoi_thoai=? AND so<? AND trang_thai<>'dang' ORDER BY so", (h["ma"], t["so"])
        ).fetchall():
            x = dict(x)
            doi[x["ma"]] = kho.ma_moi()
            x |= {"ma": doi[x["ma"]], "hoi_thoai": moi, "tra_loi_cho": doi.get(x["tra_loi_cho"]), "lan": None}
            so_cu = x.pop("so")
            so = con.execute(f"INSERT INTO tin({','.join(x)}) VALUES({','.join('?' * len(x))})", tuple(x.values())).lastrowid
            if g and g["gon"] and so_cu == g["gon_so"]:
                g["moi"] = so
        con.execute("INSERT INTO phong_con(con, phong) SELECT ?, phong FROM phong_con WHERE con=?", (moi, h["ma"]))
    if g:
        dat_cuoc(
            b, moi, may=g["may"], mang=g["mang"], **({"gon": g["gon"], "gon_so": g["moi"], "gon_luc": g["gon_luc"]} if "moi" in g else {})
        )
    doc_toi(b, n["ma"], moi)
    tra, hong = _tra_tep(b, t) if tra_tep else ([], [])
    return {"ma": moi, "chu": t["chu"], "tep": json.loads(t["tep"]), "da_tra": tra, "khong_tra": hong}


def _tra_tep(bo_nao: str, tin: dict) -> tuple[list[str], list[str]]:
    """Đưa các tệp Zero đã đổi từ câu này về bản trước đó. (đã về, không về được)"""
    tra, hong = [], []
    for duong, x in _tep_sau(bo_nao, tin).items():
        try:
            tep._ve_ban(bo_nao, x["ban"]) if x.get("ban") else tep.lay_lai(bo_nao, x["rac"])
            tra.append(duong)
        except (Loi, OSError):
            hong.append(duong)
    return tra, hong


@router.post("/api/tin/{ma}/hoi-lai")
async def hoi_lai(
    ma: str,
    chu: str = can(),
    tra_tep: bool = can(),
    ma_tin: Annotated[str, Body(embed=True)] = "",
    n: dict = Depends(ai),
    b: str = Depends(bo),
):
    """Sửa một câu ngay tại chỗ: câu mới là một bản nữa của câu đó, bản cũ kèm mọi tin sau nó vẫn lật lại xem được. `ma_tin`: mã trang đặt sẵn cho câu mới, xem `luot.da_nhan`."""
    if da := luot.da_nhan(b, n, ma_tin):
        return da
    hoi_thoai.dua_len(b, ma)
    t = _cau_hoi(b, n["ma"], ma)
    h = hoi_thoai.cua_minh(b, n["ma"], t["hoi_thoai"])
    if not chu.strip():
        raise Loi("Chưa có chữ nào để gửi.")
    if t["lan"]:
        raise Loi("Câu này do việc theo lịch gửi.", "Muốn đổi thì sửa việc đó ở trang Việc.", 409)
    for x in kho.doc(b, "SELECT ma FROM tin WHERE hoi_thoai=? AND trang_thai='dang'", h["ma"]):
        await luot.dung(x["ma"])
    khac = _da_lam(b, t)[1]
    with kho.mo(b) as con:
        hoi_thoai.phai_ranh(con, h["ma"])  # câu đang chạy mãi chưa dừng: nói ngay, trước khi động tới tệp nào
    tra, hong = await asyncio.to_thread(_tra_tep, b, t) if tra_tep else ([], [])
    nhac = (
        f"[{n['ten']} vừa sửa lại câu đã hỏi, dưới đây là câu mới. Ở bản trước của câu này các việc sau đã làm và vẫn còn nguyên:\n{chr(10).join('- ' + x for x in khac)}\nChỉ làm lại việc nào khi câu mới cần nó khác đi.{XEM_LAI}]\n"
        if khac
        else ""
    )
    return {
        **await luot.gui(
            b,
            n,
            h["ma"],
            chu,
            json.loads(t["tep"]),
            trang={**(json.loads(t["vet"]).get("trang") or {}), "ma_tin": ma_tin},
            thay=t,
            nhac=nhac,
        ),
        "da_tra": tra,
        "khong_tra": hong,
    }


# ---------- trả lời lại, lật giữa các bản ----------
def _cau_tra_loi(bo_nao: str, nguoi: str, ma: str) -> dict:
    t = hoi_thoai.lay_tin(bo_nao, nguoi, ma)
    if t["vai"] != "zero" or hoi_thoai.cua_minh(bo_nao, nguoi, hoi_thoai.cuoc_cua(bo_nao, t["hoi_thoai"]))["loai"] == "team":
        raise Loi("Chỉ trả lời lại được một câu của Zero trong cuộc riêng.")
    if t["lan"] or "the" in json.loads(t["vet"]):
        raise Loi("Câu này làm tiếp một việc đã giao nên không trả lời lại được.", "Cần gì thêm thì nhắn Zero một câu mới.", 409)
    return t


@router.get("/api/tin/{ma}/tra-loi-lai")
def _xem_lai(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Lần trước đã làm gì thật, hay có thể đã làm, để trang hỏi trước khi làm lại. Trống hết thì trả lời lại luôn."""
    t = _cau_tra_loi(b, n["ma"], ma)
    return {"tep": list(_tep_sau(b, t)), "da_lam": [x for ds in _da_lam(b, t) for x in ds]}


@router.post("/api/tin/{ma}/tra-loi-lai")
async def tra_loi_lai(
    ma: str, tra_tep: bool = can(), ma_tin: Annotated[str, Body(embed=True)] = "", n: dict = Depends(ai), b: str = Depends(bo)
):
    """Hỏi lại đúng câu đó, không sửa chữ. Câu trả lời cũ thành bản trước. `ma_tin`: mã trang đặt sẵn cho câu trả lời mới, xem `luot.da_nhan`."""
    if da := luot.da_nhan(b, n, ma_tin):
        return da
    hoi_thoai.dua_len(b, ma)
    t = _cau_tra_loi(b, n["ma"], ma)
    if any(l.hoi_thoai == t["hoi_thoai"] for l in luot.dang_chay.values()):
        raise Loi("Zero còn đang trả lời trong cuộc này.", "Đợi xong hoặc bấm Dừng, rồi bấm lại.", 409)
    doi_tep, khac = _da_lam(b, t)
    tra, hong = await asyncio.to_thread(_tra_tep, b, t) if tra_tep else ([], [])
    con = khac if tra_tep else [*doi_tep, *khac]
    nhac = (
        "["
        + n["ten"]
        + " bấm Trả lời lại để có một câu trả lời khác cho câu dưới đây."
        + (
            f" Lần trước đã làm các việc sau và chúng vẫn còn nguyên, nên không làm lại việc nào, cần thì dùng luôn kết quả:\n{chr(10).join('- ' + x for x in con)}{XEM_LAI if any(x.endswith(CO_THE) for x in con) else ''}\n"
            if con
            else ""
        )
        + (f" Các tệp đã được trả về bản trước lần đó: {', '.join(tra)}." if tra else "")
        + "]\n"
        if con or tra
        else ""
    )
    return {**await luot.tra_loi_lai(b, n, t, nhac, ma_tin), "da_tra": tra, "khong_tra": hong}


@router.post("/api/tin/{ma}/xem-ban")
def _xem_ban(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Lật cuộc về bản có tin này. Câu nhắn sau đó nối vào bản này."""
    hoi_thoai.lay_tin(b, n["ma"], ma)
    hoi_thoai.dua_len(b, ma)
    return {}


# ---------- gợi ý câu tiếp theo, tên tự đặt ----------
KHUON_GOI_Y = {
    "type": "object",
    "required": ["cau"],
    "properties": {"cau": {"type": "string", "description": "Câu nhắn tiếp, tối đa 15 từ. Trống khi không có gì đáng nói tiếp."}},
}
LOI_GOI_Y = (
    'Đoán câu mà người dùng nhiều khả năng sẽ nhắn tiếp cho trợ lý, sau câu trả lời vừa rồi. Viết như chính người dùng gõ, gọn, giữ cách họ xưng hô trong câu vừa nhắn; họ không gọi trợ lý là gì thì bỏ trống chủ ngữ, đừng thêm "bạn". Một việc cụ thể làm được ngay, bám vào điều vừa nói. '
    'Đừng viết lời trợ lý nói với họ: không mời, không hỏi ngược họ, không "đi anh", "nhé anh". Trợ lý vừa hỏi họ một câu thì viết câu họ đáp, hay để trống nếu chỉ họ mới biết. Tiếng Việt, "tệp" chứ không "file". '
    "Không cảm ơn, không hỏi lại điều đã trả lời, không bịa tên hay số chưa có. Câu chuyện đã trọn vẹn thì để trống."
)
KHUON_TEN = {"type": "object", "required": ["ten"], "properties": {"ten": {"type": "string", "description": "Ba tới bảy từ."}}}
LOI_TEN = "Đặt tên ngắn cho cuộc trò chuyện để sau này nhìn là nhận ra: nói đúng việc, giữ tên riêng, chỉ viết hoa chữ cái đầu tiên và tên riêng, tiếng Việt có dấu, không dấu chấm, không ngoặc kép."


def _dat(bo_nao: str, nguoi: str) -> bool:
    h = kho.mot(bo_nao, "SELECT goi_y FROM tc_dat WHERE nguoi=?", nguoi)
    return bool(h["goi_y"]) if h else True


@router.get("/api/tro-chuyen/dat")
def _xem_dat(n: dict = Depends(ai), b: str = Depends(bo)):
    return {"goi_y": _dat(b, n["ma"])}


@router.patch("/api/tro-chuyen/dat")
def _sua_dat(goi_y: bool = can(), n: dict = Depends(ai), b: str = Depends(bo)):
    kho.ghi(b, "INSERT OR REPLACE INTO tc_dat(nguoi, goi_y) VALUES(?, ?)", n["ma"], int(goi_y))
    return {}


@router.post("/api/tin/{ma}/goi-y")
async def goi_y(ma: str, n: dict = Depends(ai), b: str = Depends(bo)):
    """Trang gọi sau khi câu trả lời đã giao, lúc ô soạn còn trống. Mỗi câu trả lời chỉ hỏi model một lần."""
    t = hoi_thoai.lay_tin(b, n["ma"], ma)
    if t["vai"] != "zero" or t["trang_thai"] != "xong" or not _dat(b, n["ma"]):
        return {"cau": ""}
    co = kho.mot(b, "SELECT goi_y FROM tin_dau WHERE tin=?", ma)
    if co and co["goi_y"] is not None:
        return {"cau": co["goi_y"]}
    hoi = kho.mot(b, "SELECT chu FROM tin WHERE ma=?", t["tra_loi_cho"]) or {"chu": ""}
    try:
        cau = (
            await dong_co.hoi_json(
                f"# Người dùng vừa nhắn\n{hoi['chu'][:2000]}\n\n# Trợ lý vừa trả lời\n{t['chu'][-4000:]}\n\n# Đoán câu nhắn tiếp",
                LOI_GOI_Y,
                KHUON_GOI_Y,
                kho.goc,
                MODEL_RE,
                bo_nao=b,
            )
        )["cau"]
    except Loi as e:
        nhat_ky.ghi(b, "Không gợi ý được câu tiếp theo", e.loi)
        return {"cau": ""}
    cau = re.sub(r"\b([Ff])iles?\b", lambda m: "Tệp" if m[1] == "F" else "tệp", " ".join(cau.split()).strip('"“”'))
    if len(cau) > 140 or _giong_zero(cau, n.get("goi") or ""):
        cau = ""
    _dat_tin(b, ma, goi_y=cau)
    return {"cau": cau}


def _giong_zero(cau: str, goi: str) -> bool:
    """Câu gợi ý lỡ viết bằng giọng Zero nói với người dùng ("Anh tả tiếp đi anh"): bấm Tab là gửi một câu họ không bao giờ nói."""
    g = re.escape(goi or "bạn")
    return bool(
        re.search(
            rf"\b(?:đi|nhé|nha|nhỉ|ạ|à|không|chưa|gì|nào) {g}\b\W*$|\b{g} (?:nhé|nha|nhỉ|ạ|à|ơi)\b|^{g} (?:có )?(?:thử|tả|kể|cho (?:em|mình|tôi)|gửi|đưa|xem|nói|chọn|bấm)\b|\bcho em (?:biết|xin)\b",
            cau,
            re.I,
        )
    )


async def _dat_ten(l, ten_cu: str) -> None:
    try:
        ten = (
            await dong_co.hoi_json(
                f"# Câu đầu của người dùng\n{l.hoi['chu'][:3000]}\n\n# Trợ lý trả lời\n{l.chu[:1500]}\n\n# Đặt tên cuộc trò chuyện",
                LOI_TEN,
                KHUON_TEN,
                kho.goc,
                MODEL_RE,
                bo_nao=l.bo_nao,
            )
        )["ten"]
    except Loi as e:
        return nhat_ky.ghi(l.bo_nao, "Không đặt được tên cuộc", e.loi)
    if ten := " ".join(ten.split()).strip(' ."“”')[:80]:
        kho.ghi(l.bo_nao, "UPDATE hoi_thoai SET ten=? WHERE ma=? AND ten=?", ten, l.hoi_thoai, ten_cu)  # người đã tự đổi tên thì thôi


_nen: set = set()


def sau_luot(l, trang_thai: str) -> None:
    _cho.pop(l.ma, None)
    _het.discard(l.ma)
    if l.tg:  # đã đọc ở Telegram
        doc_toi(l.bo_nao, l.nguoi["ma"], l.hoi_thoai)
    if (
        DAT_TEN
        and trang_thai == "xong"
        and not l.nen
        and l.hoi
        and len(cu := hoi_thoai.ten_tu_cau(l.hoi["chu"])) > DAI_TEN
        and kho.mot(l.bo_nao, "SELECT 1 FROM hoi_thoai WHERE ma=? AND ten=?", l.hoi_thoai, cu)
    ):
        viec = asyncio.get_running_loop().create_task(_dat_ten(l, cu))
        _nen.add(viec)
        viec.add_done_callback(_nen.discard)
