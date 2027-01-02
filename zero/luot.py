"""Lượt đang chạy: chạy nền, gom sự kiện để phát lại, thẻ chờ người bấm, dừng, chốt kết quả."""

import asyncio
import json
import re
import secrets
import shutil
import sqlite3
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timedelta
from typing import NamedTuple

from . import (
    bao,
    cong_ung_dung,
    dich_nghi,
    dong_co,
    gan_harness,
    hoi_thoai,
    ket_noi,
    kho,
    khoa,
    kiem,
    kiem_khach,
    loi_dan,
    mang,
    may,
    nhat_ky,
    quyen,
    sinh_tep,
    telegram,
    theo_lich,
    vet,
    vong,
    xin_trang,
)
from .loi import Loi
from .nguoi import la_quan_ly
from .mang import the_gui, thu_muc
from .xung_ho import anh

cong = may.cong()
dang_chay: dict[str, "Luot"] = {}
vua_xong: OrderedDict[str, "Luot"] = OrderedDict()
_the_cho: dict[str, asyncio.Future] = {}
_cho_con = asyncio.Semaphore(3)  # mỗi phiên là một chương trình thật trên máy, mở nhiều hơn thì cái nào cũng chậm
_khoa_hoi_thoai: dict[str, asyncio.Lock] = {}
_dang_khep: dict[str, asyncio.Task] = {}  # hội thoại: đang báo lớp canh là câu trước đã xong
CAT_CHU = 6000
DOI_NEN = 3  # giây việc nền đợi ở một thẻ gửi rồi làm tiếp, thẻ vẫn bấm được trong 24 giờ
HET_CAU = re.compile(r"(?<=[.!?])\s+|\n+")
TRAN_Y = 120
CAU_DAI = 9  # câu hỏi từ chừng này chữ thì mở phiên viết dòng nghĩ ngay lúc câu tới, không đợi model phát ý đầu. Câu ngắn thường có chữ trả lời trước cả dòng đó
THE_DOI_GOC = "mcp__zero__change_originals"
HAN_THE = timedelta(hours=24)
GHI_LAI = 30  # giây giữa hai lần ghi lại lúc ổ đầy
BI_TAT = "Zero bị tắt lúc đang trả lời câu này. Xem lại các bước đã chạy, rồi gửi lại nếu cần."


class Hien(NamedTuple):
    """Thứ đang hiện trên màn tới sự kiện số `den`, đủ để mở lại giữa chừng mà không kể lại từ đầu. Bước, ý nghĩ, tiến độ nằm sẵn trong lượt nên không chép ở đây."""

    den: int = 0
    chu: str = ""
    gom: bool = False  # đang viết câu trả lời: phần nghĩ và các bước đã gập lại
    y: str = ""  # ý nghĩ đang hiện

    def sau(self, sk: dict) -> "Hien":
        moi = self._replace(den=sk["n"])
        match sk["kieu"]:
            case "chu":
                return moi._replace(chu=self.chu + sk["them"], gom=True, y="")
            case "chu_moi":
                return moi._replace(chu="", y="")
            case "chu_sua":
                return moi._replace(chu=sk["chu"])
            case "nghi":
                return moi._replace(y=sk["chu"])
            case "buoc" if sk["buoc"]["trang_thai"] == "dang":
                return moi._replace(gom=False, y="" if sk["buoc"].get("tep") else self.y)
        return moi


class Luot:
    def __init__(
        self,
        bo_nao: str,
        nguoi: dict,
        hoi_thoai: str,
        ma: str,
        hoi: dict,
        lan: str | None = None,
        tg: dict | None = None,
        thoai: bool = False,
        cha: "Luot | None" = None,
    ):
        self.bo_nao, self.nguoi, self.hoi_thoai, self.ma = bo_nao, nguoi, hoi_thoai, ma
        self.nha = cha.nha if cha else thu_muc.nha(bo_nao)  # thư mục trợ lý mà lượt này chạy trong đó
        self.hoi = hoi  # tin của người mà lượt này trả lời
        self.lan = lan  # lần chạy của việc theo lịch, trống là người đang nói chuyện
        self.tg = tg  # {chat} khi câu này nhắn từ Telegram, câu trả lời gửi về đó
        self.thoai, self.chuyen = (
            thoai,
            "",
        )  # đang gọi thoại: model nhanh đáp trước. chuyen: "xin" khi nó giao lại câu này cho model chính, "roi" khi model chính đã nhận
        self.cha, self.goc = cha, cha.goc if cha else self  # lượt đã giao việc này, và lượt đứng đầu: thẻ hiện ở đó, quyền theo đó
        self.nen = bool(lan or cha)  # không ai ngồi đợi để hỏi lại
        self.quyen = "toan_quyen"  # doc | de_xuat | toan_quyen, xem quyen.py
        self.con: dict[str, dict] = {}  # bước đã được bấm Đồng ý ở các lượt con
        self.nguoi_bam: set[str] = set()  # mã trong sổ harness của các việc vừa được người bấm Đồng ý
        self.da_cho: list[
            tuple[str, str, str]
        ] = []  # việc của ứng dụng đã qua `quyen.xin_cua` mà cổng chưa chạy, kèm mã của nó trong sổ harness (trống là việc chỉ đọc) và dấu của tham số
        self.vua_mo_phien = False  # lời đang gửi cho model đã có phần đầu phiên của lớp canh
        self.da_khep, self.the_canh = False, {}  # đã báo lớp canh là viết xong; mã trong sổ của lớp canh, theo mã thẻ
        self.phien_moi = False
        self.vao_viec = False  # còn xếp hàng sau câu trước
        self.the_duyet: dict | None = None  # thẻ bấm muộn mà lượt này chạy tiếp
        self.da_duyet: set[str] = set()  # bước gửi đi trong việc theo lịch mà người đã bấm Đồng ý
        self.chia = secrets.token_urlsafe(24)
        self.tam = kho.goc / "tam" / self.ma
        self.cwd = kho.viec(self.nha)
        self.vao, self.soat_lai = "", False  # lời đã đưa cho model ở câu này; đang viết lại vì máy đối chiếu thấy chỗ sai
        self.ma_nguon: dict | None = None  # phiên ở trang Code: làm trong kho mã, không phải trong thư mục trợ lý. Mảng ma_nguon đặt
        self.su_kien: list[dict] = []
        self.hien, self.khoa_phat, self.vong, self.luc_phat = Hien(), threading.Lock(), asyncio.get_running_loop(), time.monotonic()
        self.moi = asyncio.Event()
        self.goc_moi: dict[
            str, str
        ] = {}  # tệp trong `_du-lieu/` do chính lượt này làm ra, kèm dấu: sửa tiếp thì không phải sửa tài liệu của người dùng. Xem ban_goc.py
        self.da_doc: list[str] = []  # chữ mà các công cụ tệp vừa trả về, có ngay lúc trả: địa chỉ web mang theo chữ này thì phải hỏi
        self.xin_trang: list[tuple] = []  # các địa chỉ web đang đợi hỏi chung một thẻ, xem xin_trang.py
        self.kin: dict[str, object] = {}  # kết quả các bước đang giữ lại vì có chuyện riêng, xem `_che_kin`
        self.khoa_luu, self.lan_luu, self.buoc_viet = threading.Lock(), 0, {}  # xem `luu`
        self.chu, self.buoc, self.the, self.vet, self.bi_mat = "", {}, {}, {}, []
        self.du: dict[str, str] = {}  # kết quả đủ chữ của từng bước, để kiểm; sổ chỉ giữ bản cắt
        self.tu_choi: set[str] = set()  # bước mà người không bấm Đồng ý
        self.y_nghi, self.nghi_xong = [], 0.0  # các ý Zero đã nghĩ, để xem lại; giây thứ mấy thì thôi nghĩ mà viết
        self.nhip = dich_nghi.Nhip(self._phat_y)
        self.app: dict[str, "cong_ung_dung.UngDung"] = {}  # ứng dụng đã mở trong lượt này
        self.lap, self.lap_ma = {}, {}  # đếm bước lặp lại, xem vong.py
        self.doan_moi = False
        self.bao_truoc = (
            False  # chữ đang có chỉ là câu báo trước một bước: có câu trả lời thật thì bỏ khỏi màn, `_xep_loi_do` quyết lại lúc viết xong
        )
        self.cac_doan, self.tu_doan = (
            [],
            0,
        )  # [đoạn chữ viết trước một bước, bước đó có phải để làm việc không]; đoạn đang viết bắt đầu từ chữ thứ mấy của `chu`
        self.bat_dau = self.luu_luc = time.monotonic()
        self.ly_do_dung = ("dung", None)
        self.treo = False  # việc nền im quá lâu nên bị dừng: hỏng thật, không phải máy đang tắt
        self.viec: asyncio.Task | None = None
        self.bien: dict[str, str] = {}  # biến môi trường thêm cho Claude Code
        mang.dung_luot(self)

    def phat(self, kieu: str, **kem) -> None:
        """Gọi được từ luồng khác: công cụ của các mảng chạy ngoài vòng sự kiện."""
        with self.khoa_phat:
            sk = {"n": len(self.su_kien) + 1, "kieu": kieu, **kem}
            self.su_kien.append(sk)
            self.hien, self.luc_phat = self.hien.sau(sk), time.monotonic()
            cu, self.moi = self.moi, asyncio.Event()
        self.vong.call_soon_threadsafe(cu.set)

    def nghi_ra(self, cau: str) -> None:
        """Một ý Zero vừa nghĩ: đáng kể thì trang thấy khi tới lượt nó (sự kiện `nghi`), xong lượt thì nằm ở `tin.nghi`."""
        y = khoa.che(self._don(cau), self.bi_mat)
        if not self.nghi_xong and dich_nghi.sach(y) and y not in self.y_nghi:
            self.nhip.them(y)

    def _don(self, cau: str) -> str:
        goi = self.nguoi.get("goi") or ""
        return dich_nghi.don(cau, loi_dan.tu_xung(goi), self.nguoi["ten"], goi)

    def _phat_y(self, y: str) -> bool:
        if self.nghi_xong or y in self.y_nghi or len(self.y_nghi) >= TRAN_Y:
            return False
        self.y_nghi.append(y)
        self.phat("nghi", chu=y)
        return True

    def ke(self, ten: str, du) -> None:
        """Điều một mảng kèm vào câu trả lời này: trang thấy ngay (sự kiện `mang`), xong lượt thì nằm ở `tin.mang`."""
        self.vet["mang"] = {**self.vet.get("mang", {}), ten: khoa.che(du, self.bi_mat)}
        self.phat("mang", ten=ten, du=self.vet["mang"][ten])

    def dang_cho(self, vi: str, **kem) -> None:
        """Lúc chưa có chữ nào thì đang đợi gì: `hang` xếp hàng sau câu trước, `goi` đã hỏi mà model chưa đáp gì, `nghi` model đang nghĩ, `thu_lai` máy chủ của hãng bận nên đang gọi lại."""
        moi = {"vi": vi, **({"chu": "Đang đối chiếu lại với nguồn"} if self.soat_lai else {}), **kem}
        if self.vet.get("mang", {}).get("cho") != moi:
            self.ke("cho", moi)


def theo_chia(chia: str) -> Luot | None:
    return next((l for l in dang_chay.values() if secrets.compare_digest(l.chia, chia)), None)


def da_nhan(bo_nao: str, nguoi: dict, ma: str) -> dict | None:
    """Trang không nghe được lời đáp nên gửi lại: tin mang đúng mã đó đã vào sổ thì trả về chính nó và câu trả lời của nó, không làm lần thứ hai. Trống là chưa nhận."""
    if not ma:
        return None
    if not re.fullmatch(r"[0-9a-f]{12}", ma):
        raise Loi("Mã của câu gửi không đúng khuôn.")
    if not kho.mot(bo_nao, "SELECT 1 FROM tin WHERE ma=?", ma):
        return None
    t = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], ma)
    dap = t if t["vai"] == "zero" else kho.mot(bo_nao, "SELECT * FROM tin WHERE tra_loi_cho=? AND vai='zero' ORDER BY so DESC LIMIT 1", ma)
    return {
        "da_nhan": True,
        **({"tin_nguoi": hoi_thoai.tin_ra(bo_nao, t)[0]} if t is not dap else {}),
        **({"tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0]} if dap else {}),
    }


async def gui(
    bo_nao: str,
    nguoi: dict,
    ma_ht: str,
    chu: str,
    tep: list[str],
    tg: dict | None = None,
    trang: dict | None = None,
    thoai: bool = False,
    thay: dict | None = None,
    theo: str = "",
    nhac: str = "",
) -> dict:
    """`trang`: điều các mảng phía trang gửi kèm câu (xem `kemGui` ở mang.js), nằm lại trong vết của tin người để lúc thử lại vẫn còn; riêng `trang.ma_tin` là mã trang đặt sẵn cho tin này, xem `da_nhan`.
    `thay`: câu cũ mà câu này là bản đã sửa. `theo`: câu này nói tiếp bản có tin đó. `nhac`: điều Zero cần biết trước khi đọc câu, không hiện trên trang."""
    trang = dict(trang or {})
    ma = trang.pop("ma_tin", "")
    if da := da_nhan(bo_nao, nguoi, ma):
        return da
    h = hoi_thoai.lay(bo_nao, nguoi["ma"], ma_ht)
    if h["loai"] == "ban":
        raise Loi(*hoi_thoai.LA_BAN_CAT)
    if not chu.strip() and not tep:
        raise Loi("Chưa có chữ nào để gửi.")
    tep = [ten_nay(bo_nao, t) for t in tep]
    for t in tep:
        if not duong_tep(bo_nao, t).is_file():
            raise Loi(f"Không thấy tệp {t}.", "Gửi lại tệp rồi thử lại.", 404)
    if h["loai"] == "team":
        raise Loi("Phòng này thuộc cách làm việc cũ nên chỉ còn xem lại được.", "Mở cuộc mới rồi hỏi tiếp ở đó.", 409)
    with hoi_thoai.ghi_lien(
        bo_nao, tra_loi=True
    ) as con:  # câu hỏi và câu trả lời vào sổ cùng một lúc: lật bản chen vào giữa thì mỗi tin nằm một bản
        if theo:
            hoi_thoai.dua_len(bo_nao, theo, con)
        hoi = hoi_thoai.them_tin(
            bo_nao,
            ma_ht,
            "nguoi",
            chu,
            tep,
            vet={**({"trang": trang} if trang else {}), **({"nguoi": nguoi["ma"]} if h["nguoi"] != nguoi["ma"] else {})},
            thay=thay,
            ma=ma,
            con=con,
        )  # nguoi: người khác nhắn trong cuộc của dự án
        dap = hoi_thoai.them_tin(bo_nao, ma_ht, "zero", tra_loi_cho=hoi["ma"], tg=tg, con=con)
    l = Luot(bo_nao, nguoi, ma_ht, dap["ma"], hoi=hoi, tg=tg, thoai=thoai)
    if not h["ten"]:
        ten = hoi_thoai.ten_tu_cau(chu) or f"Tệp {tep[0].rsplit('/', 1)[-1]}"
        kho.sua(bo_nao, "hoi_thoai", ma_ht, ten=ten)
        l.phat("ten", ten=ten)
    await _bat_dau(l, mang.kem_cau(l) + _the_vua_tu_choi(bo_nao, nguoi, ma_ht, hoi["ma"]) + nhac + kem_tep(chu, tep))
    return dict(zip(("tin_nguoi", "tin_zero"), hoi_thoai.tin_ra(bo_nao, hoi, dap)))


async def sua_va_tra_loi_lai(bo_nao: str, nguoi: dict, ma_tin: str, dung_la: str, tg: dict | None = None) -> dict:
    """Người bấm Chưa đúng: quy định thuộc mảng việc nào là do harness xếp, nên chính lượt trả lời lại ghi nó vào tệp."""
    hoi_thoai.dua_len(bo_nao, ma_tin)
    tin = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], ma_tin)
    if tin["vai"] != "zero" or tin["trang_thai"] == "dang":
        raise Loi("Chỉ sửa được câu trả lời đã xong của Zero.", ma=409)
    hoi = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], tin["tra_loi_cho"])
    if not dung_la.strip():
        raise Loi("Chưa viết thế nào mới đúng.")
    kho.sua(bo_nao, "tin", ma_tin, bi_sua=1)
    dap = _noi_tiep(bo_nao, tin, hoi, tg)
    l = Luot(bo_nao, nguoi, tin["hoi_thoai"], dap["ma"], hoi=hoi, lan=tin["lan"], tg=tg)
    await _bat_dau(
        l,
        mang.kem_cau(l)
        + (
            f"Câu trả lời vừa rồi chưa đúng. Đúng phải là: {dung_la}\nTừ nay cũng vậy: ghi điều này vào QUY-DINH.md của đúng mảng việc trước, quy định cũ nói ngược lại thì sửa dòng đó.\n\n"
            f"Rồi trả lời lại từ đầu cho câu này, viết trọn câu trả lời mới, cuối câu nói đã ghi quy định gì:\n{kem_tep(hoi['chu'], json.loads(hoi['tep']))}"
        ),
    )
    return {"tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0]}


async def thu_lai(bo_nao: str, nguoi: dict, ma_tin: str, tg: dict | None = None, doi_model: dict | None = None) -> dict:
    """Trả lời lại câu bị lỗi hay bị dừng. Không ghi thêm tin của người. Lượt hỏng mà chưa làm gì thì bỏ hẳn, câu mới đứng vào đúng chỗ của nó; đã làm gì thì giữ lại làm vết.
    `doi_model`: {may, model} người vừa bấm chọn cho riêng câu này."""
    hoi_thoai.dua_len(bo_nao, ma_tin)
    tin = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], ma_tin)
    if tin["trang_thai"] not in ("loi", "dung") or kho.mot(
        bo_nao,
        "SELECT 1 FROM tin WHERE tra_loi_cho=?1 AND (trang_thai='dang' OR hoi_thoai=?2 AND so>?3)",
        tin["tra_loi_cho"],
        tin["hoi_thoai"],
        tin["so"],
    ):
        raise Loi("Câu này không có gì để thử lại, hoặc đã được trả lời lại rồi.", ma=409)
    hoi, buoc = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], tin["tra_loi_cho"]), json.loads(tin["cac_buoc"])
    bo = "" if buoc or tin["chu"].strip() else ma_tin
    the = kho.mot(bo_nao, "SELECT * FROM the WHERE ma=? AND da_chay=0", json.loads(tin["vet"]).get("the"))
    if the:  # thẻ đã đồng ý mà chưa dùng tới: vẫn còn hiệu lực
        return {"tin_zero": await _chay_the(bo_nao, nguoi, the, tg, theo=ma_tin, bo=bo)}
    doi = {"doi_model": doi_model} if doi_model else {}
    dap = _noi_tiep(bo_nao, tin, hoi, tg, bo, **doi)
    da = "\n".join(
        f"- {b['nhan']}: {'ĐÃ XONG' if b['trang_thai'] == 'xong' else 'có thể đã chạy' if b['trang_thai'] != 'tu_choi' and quyen.co_hau_qua(bo_nao, b) else 'chưa xong'}"
        for b in buoc
    )
    nhac = (
        f'[Lần trả lời trước cho câu này bị đứt giữa chừng. Các bước đã chạy:\n{da}\nViệc đã xong thì không làm lại, chỉ làm tiếp phần còn thiếu. Việc ghi "có thể đã chạy" thì xem nó đã có kết quả chưa rồi mới tính, không làm lại ngay.]\n'
        if buoc
        else ""
    )
    l = Luot(bo_nao, nguoi, tin["hoi_thoai"], dap["ma"], hoi=hoi, lan=tin["lan"], tg=tg)
    l.vet |= doi
    await _bat_dau(l, mang.kem_cau(l) + nhac + kem_tep(hoi["chu"], json.loads(hoi["tep"])))
    return {"tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0]}


def _noi_tiep(bo_nao: str, tin: dict, hoi: dict, tg: dict | None, bo: str = "", **vet) -> dict:
    """Thêm một câu trả lời nữa cho câu `hoi`, trong đúng bản có câu trả lời `tin`."""
    with hoi_thoai.ghi_lien(bo_nao, tra_loi=True) as con:
        hoi_thoai.dua_len(bo_nao, tin["ma"], con)
        return hoi_thoai.them_tin(bo_nao, tin["hoi_thoai"], "zero", tra_loi_cho=hoi["ma"], lan=tin["lan"], tg=tg, vet=vet, bo=bo, con=con)


async def tra_loi_lai(bo_nao: str, nguoi: dict, tin: dict, da_lam: str = "", ma: str = "") -> dict:
    """Một câu trả lời khác cho đúng câu đã hỏi, câu trả lời cũ thành bản trước. Lời nhắn thêm lúc nó đang làm thì đi theo sang bản mới. `da_lam`: điều cần biết về việc lần trước đã làm thật. `ma`: mã trang đặt sẵn, xem `da_nhan`."""
    hoi = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], tin["tra_loi_cho"])
    them = kho.doc(bo_nao, "SELECT * FROM tin WHERE hoi_thoai=? AND vet ->> '$.noi'=? ORDER BY so", tin["hoi_thoai"], tin["ma"])
    with hoi_thoai.ghi_lien(bo_nao, tra_loi=True) as con:
        dap = hoi_thoai.them_tin(bo_nao, tin["hoi_thoai"], "zero", tra_loi_cho=hoi["ma"], thay=tin, ma=ma, con=con)
        them = [
            hoi_thoai.them_tin(
                bo_nao,
                tin["hoi_thoai"],
                "nguoi",
                t["chu"],
                json.loads(t["tep"]),
                vet={**json.loads(t["vet"]), "noi": dap["ma"], "noi_doc": 1},
                con=con,
            )
            for t in them
        ]
    chu = "\n\n[Nhắn thêm giữa chừng] ".join([hoi["chu"], *(kem_tep(t["chu"], json.loads(t["tep"])) for t in them)])
    l = Luot(bo_nao, nguoi, tin["hoi_thoai"], dap["ma"], hoi={**hoi, "chu": chu})
    await _bat_dau(l, mang.kem_cau(l) + da_lam + kem_tep(chu, json.loads(hoi["tep"])))
    return {"tin_zero": hoi_thoai.tin_ra(bo_nao, dap)[0], "tin_them": hoi_thoai.tin_ra(bo_nao, *them)}


async def chay_viec(bo_nao: str, nguoi: dict, ma_ht: str, loi_giao: str, vao: str, lan: str, vet: dict) -> None:
    """Một lần chạy của việc theo lịch: phiên Claude mới, trong hội thoại riêng của việc đó."""
    with hoi_thoai.ghi_lien(bo_nao, tra_loi=True) as con:
        hoi = hoi_thoai.them_tin(bo_nao, ma_ht, "nguoi", loi_giao, lan=lan, vet=vet, con=con)
        dap = hoi_thoai.them_tin(bo_nao, ma_ht, "zero", tra_loi_cho=hoi["ma"], lan=lan, con=con)
    l = Luot(bo_nao, nguoi, ma_ht, dap["ma"], hoi=hoi, lan=lan)
    l.phien_moi = True
    await _bat_dau(l, mang.kem_cau(l) + vao)


async def giao(cha: Luot, viec: str) -> dict:
    """Giao trọn một phần việc cho một agent phụ ở phiên sạch, đợi xong rồi trả về tin trả lời (khuôn của `hoi_thoai.tin_ra`). `viec` phải đủ để người chưa đọc gì cũng làm được. Thẻ cần bấm hiện ở câu trả lời của `cha`.
    Hỏng hay bị dừng thì vẫn trả về tin, xem `trang_thai`, `loi`."""
    async with _cho_con:
        ht = hoi_thoai.tao(cha.bo_nao, cha.nguoi["ma"], loai="nen", ten=hoi_thoai.ten_tu_cau(viec))
        hoi = hoi_thoai.them_tin(cha.bo_nao, ht, "nguoi", viec)
        l = Luot(cha.bo_nao, cha.nguoi, ht, hoi_thoai.them_tin(cha.bo_nao, ht, "zero", tra_loi_cho=hoi["ma"])["ma"], hoi, cha=cha)
        l.phien_moi, l.quyen = True, cha.goc.quyen
        await _bat_dau(l, mang.kem_cau(l) + loi_dan.PHAN_GIAO + viec)
        try:
            await asyncio.wait([l.viec])
        finally:
            if l.ma in dang_chay:
                l.ly_do_dung = cha.ly_do_dung
                l.viec.cancel()
    return l.su_kien[-1]["tin"]


def duong_tep(bo_nao: str, duong: str):
    goc = kho.thu_muc_tep(bo_nao).resolve()
    tep = kho.that(goc / duong)
    if not tep.is_relative_to(goc):
        raise Loi("Tệp này nằm ngoài trợ lý đang mở.", ma=403)
    if kho.cua_nha(tep) == "khoa":
        raise Loi("Đây là phần Zero tự giữ nên không mở hay đổi ở đây được.", "Quy định thì xem và sửa ở trang Quy định.", 403)
    return tep


def ten_nay(bo_nao: str, duong: str) -> str:
    """Đường dẫn hôm nay của một tệp mà câu cũ, thẻ cũ nhắc tới: Zero đã dời đi đâu thì theo tới đó."""
    goc, ten, da_qua = kho.thu_muc_tep(bo_nao), duong, set()
    while ten not in da_qua and not (goc / ten).exists():
        da_qua.add(ten)
        if not (
            da := kho.mot(
                bo_nao,
                "SELECT moi || substr(?1, length(cu) + 1) d FROM tep_cho WHERE cu=?1 OR substr(?1, 1, length(cu) + 1)=cu || '/' ORDER BY length(cu) DESC LIMIT 1",
                ten,
            )
        ):
            break
        ten = da["d"]
    return ten if (goc / ten).exists() else duong


def cho_trong(bo_nao: str, dich: kho.Path) -> kho.Path:
    """Tên chưa ai dùng, và chưa từng là của tệp nào đã dời đi: câu cũ còn tìm tệp đó theo tên này."""
    goc, dau, so = kho.thu_muc_tep(bo_nao), dich, 2
    while dich.exists() or kho.mot(bo_nao, "SELECT 1 FROM tep_cho WHERE cu=?", dich.relative_to(goc).as_posix()):
        dich, so = dau.with_name(f"{dau.stem}-{so}{dau.suffix}"), so + 1
    return dich


def cho_tep(bo_nao: str, ten: str) -> kho.Path:
    """Chỗ cất một tệp người dùng gửi lên, không đè tệp trùng tên."""
    ten = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", kho.Path(ten).name).strip(". ") or "tep"
    dich = cho_trong(bo_nao, kho.thu_muc_tep(bo_nao) / kho.TRONG_CHAT / datetime.now().strftime("%Y-%m-%d") / ten)
    dich.parent.mkdir(parents=True, exist_ok=True)
    return dich


def kem_tep(chu: str, tep: list[str]) -> str:
    return chu if not tep else f"{chu}\n\n[Tệp gửi kèm, nằm trong thư mục làm việc: {', '.join(tep)}]"


async def _bat_dau(l: Luot, vao: str) -> None:
    dang_chay[l.ma] = l
    if l.lan:
        theo_lich.vao_luot(l)
    l.viec = asyncio.create_task(_chay(l, vao))
    await asyncio.sleep(0)  # vào tới khối try rồi mới trả về, để Dừng sớm mấy cũng có chỗ chốt


async def _viet_lai(l: Luot, ly: str) -> None:
    await _hoi_claude(
        l,
        f"[Câu đang trả lời]\n{l.hoi['chu']}\n\n[Bạn vừa viết, người dùng không thấy bản này nữa]\n{l.chu}\n\n[Lớp canh của Zero, không phải lời người dùng] {ly}",
    )


CHUA_KIEM = {"loai": "chua_kiem", "chi_tiet": "", "noi": "Zero chưa kiểm được câu này, phần kiểm đang trục trặc."}


async def _soat(l: Luot) -> list[dict]:
    try:
        return await asyncio.to_thread(kiem.cua_luot, l)
    except Exception:  # câu trả lời vẫn phải tới tay người dùng, kèm lời nói thật: chưa kiểm được không phải là đạt
        nhat_ky.log.exception("Không đối chiếu được lượt %s", l.ma)
        return [CHUA_KIEM]


async def _kiem_truoc_giao(l: Luot) -> None:
    """Mọi câu trả lời đi hết chuỗi này, đúng thứ tự: đối chiếu với nguồn, lớp canh khép lượt, rồi đối chiếu lại nếu có viết lại. Mỗi bên bắt viết lại nhiều nhất một lần.
    Cuối chuỗi vẫn còn điều nghi thì nói thật ngay dưới câu (`mang.kiem`)."""
    can = not (l.thoai or l.ma_nguon)  # đang gọi thoại thì lời đã đọc ra rồi
    con = nghi = await _soat(l) if can else []
    if (
        not nghi or nghi == [CHUA_KIEM] or await _viet_theo_nguon(l, nghi)
    ):  # hết lượt, mất mạng thì thôi bắt viết, giữ câu cũ kèm điều đang nghi
        if ly := await asyncio.to_thread(gan_harness.khep, l, khoa.che(l.chu, l.bi_mat), False):
            await _viet_lai(l, ly)
        if can and (nghi or ly):
            con = await _soat(l)
    if nghi or con:
        nhat_ky.ghi(
            l.bo_nao,
            "Đối chiếu câu trả lời",
            f"{l.ma}: {', '.join(n['loai'] for n in nghi or con)}. {'Còn: ' + ', '.join(n['loai'] for n in con) if con else 'Đã sửa'}",
        )
    if con:
        l.ke("kiem", {"dieu": [n["noi"] for n in con]})
        if l.tg:  # Telegram chỉ nhận được chữ
            l.chu += "\n\n*Nên xem lại trước khi dùng: " + " ".join(n["noi"] for n in con) + "*"
    elif can and (da := await asyncio.to_thread(_da_kiem, l)):
        l.ke("da_kiem", da)


def _da_kiem(l: Luot) -> dict | None:
    try:
        return kiem.cua_luot_da_kiem(l)
    except Exception:
        nhat_ky.log.exception("Không kể được đã đối chiếu gì ở lượt %s", l.ma)
        return None


async def _viet_theo_nguon(l: Luot, nghi: list[dict]) -> bool:
    """Viết lại một lần cho khớp điều đã làm, đã đọc. Không viết được thì trả câu cũ về, và báo là chưa."""
    cu, l.soat_lai = l.chu, True
    try:
        await _viet_lai(l, kiem.NHAC.format(dieu="\n".join("- " + n["chi_tiet"] for n in nghi)))
        return True
    except Loi as e:
        nhat_ky.ghi(l.bo_nao, "Chưa viết lại được câu bị nghi", f"{l.ma}: {e.loi}", loi=True)
        l.chu = cu
        l.phat("chu_sua", chu=khoa.che(cu, l.bi_mat), sua=None)
        return False
    finally:
        l.soat_lai = False


async def _chay(l: Luot, vao: str) -> None:
    trang_thai, loi = "loi", None
    try:
        khoa_ht = _khoa_hoi_thoai.setdefault(l.hoi_thoai, asyncio.Lock())
        if khoa_ht.locked():
            l.dang_cho("hang")
        async with khoa_ht:
            l.vao_viec = True
            vao = await mang.cho_san(l) + vao
            l.bat_dau = time.monotonic()
            if l.goc is l:
                if khep := _dang_khep.pop(l.hoi_thoai, None):
                    await khep  # sổ phải ghi câu trước xong rồi mới tới câu này
                vao = await asyncio.to_thread(gan_harness.mo_luot, l, khoa.che(l.hoi["chu"], l.bi_mat)) + vao
            l.vao = vao
            await _hoi_claude(l, vao)
            if l.goc is l:
                await _kiem_truoc_giao(l)
            if l.the_duyet and not l.the_duyet["da_chay"]:
                raise Loi(f"Zero chưa chạy được việc {anh(l.nguoi)} vừa đồng ý.", "Bấm Thử lại, không cần bấm Đồng ý lần nữa.", loai="zero")
            trang_thai = "xong"
            await mang.truoc_giao(l)
    except asyncio.CancelledError:
        trang_thai, loi = l.ly_do_dung
        if trang_thai == "loi":
            l.vet["loai_loi"] = "zero"
    except Loi as e:
        if isinstance(e, dong_co.TamNghi):
            l.ke("nghi_may", dong_co.phieu_nghi(l, e))
        loi, l.vet["loai_loi"], l.vet["nguon_loi"] = f"{e.loi.rstrip(' .')}. {e.cach_sua or ''}".strip(), e.loai, vet.nguon(e, l.vet)
    except Exception as e:
        nhat_ky.log.exception("Lượt %s hỏng", l.ma)
        l.vet["loai_loi"] = "zero"
        loi = f"Zero gặp lỗi lúc trả lời ({type(e).__name__}: {e}). Gửi lại câu này, nếu vẫn lỗi thì xem zero.log trong thư mục dữ liệu."
    theo_lich.doc_cham(l)
    if trang_thai == "xong" and (thay := l.vet.get("thay")) and l.chu.strip():
        l.chu = f"{l.chu.rstrip()}\n\n*{thay}*" if l.lan else f"*{thay}*\n\n{l.chu}"
    _chot(l, trang_thai, loi)
    if l.app:
        await cong_ung_dung.dong_het(l)


def yeu_cau(l: Luot, vao: str, phien: str | None) -> dong_co.YeuCau:
    may_chu, l.bi_mat = ket_noi.cau_hinh(l.bo_nao, f"http://127.0.0.1:{cong}/mcp-ung-dung/{l.chia}", lambda h: ket_noi.luot_dung_duoc(l, h))
    may_chu["zero"] = {"type": "http", "url": f"http://127.0.0.1:{cong}/mcp/{l.chia}", "alwaysLoad": True}
    dan = loi_dan.cua(l)
    l.vet["dan"] = vet.dau(dan)
    return dong_co.YeuCau(vao, l.cwd, dan, l.tam, may_chu, l.bien, phien, l=l)


async def _hoi_claude(l: Luot, vao: str) -> None:
    phien = None if l.phien_moi else kho.mot(l.bo_nao, "SELECT phien FROM hoi_thoai WHERE ma=?", l.hoi_thoai)["phien"]
    if phien and (do := hoi_thoai.phan_do(l.bo_nao, l.hoi_thoai, l.ma, l.hoi["ma"])):
        vao = loi_dan.PHAN_DO.format(ten=l.nguoi["ten"], do=do) + vao
    yc = yeu_cau(l, loi_dan.kem_gio((loi_dan.TU_TELEGRAM + l.tg.get("kem", "") if l.tg else "") + vao), phien)
    if not l.phien_moi:
        da = (
            f"\n\n[Các bước đã chạy cho câu này, dùng luôn kết quả]\n{ke_buoc(l)}" if l.buoc else ""
        )  # lớp canh bắt viết tiếp: máy không giữ phiên thì chưa biết mình vừa tra được gì
        yc.ke = lambda: hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.ma, bo="" if l.the_duyet else l.hoi["ma"]) + da
    await nghe_claude(l, yc)
    l.vua_mo_phien = False
    _xep_loi_do(l)
    if not l.chu.strip():
        raise Loi("Model chạy xong nhưng không viết câu trả lời nào.", "Gửi lại câu này.", loai="model")


async def nghe_claude(l: Luot, yc: dong_co.YeuCau) -> str:
    """Hỏi máy chính của trợ lý, nó nghỉ hay chưa dùng được thì sang máy dự phòng. Trả về đoạn chữ cuối."""
    loi = None
    async for chon in dong_co.lan_luot(l):
        if l.chu or l.chuyen:  # máy trước đứt giữa câu hay vừa giao lại: bỏ phần dở
            l.chu, l.cac_doan, l.tu_doan = "", [], 0
            l.phat("chu_moi")
        if chon.thay:
            l.phat("chu", them=f"*{chon.thay}*\n\n")
        l.vet.pop("ban_claude", None)  # của máy trước, nếu nó vừa đứt
        l.vet |= {"dong_co": chon.may, "muc": chon.muc}
        if chon.thay:
            l.vet["thay"] = chon.thay
        try:
            try:
                ra = await _nghe(l, await _cho_may(l, yc, chon, bool(loi)))
            except dong_co.MatPhien:
                if l.chu:  # phiên đầy khi đã viết dở
                    l.chu, l.cac_doan, l.tu_doan = "", [], 0
                    l.phat("chu_moi")
                try:
                    ra = await _nghe(l, await _cho_may(l, replace(yc, phien=None), chon, bool(loi or l.buoc)))
                except dong_co.MatPhien:
                    raise Loi("Cuộc này đã dài quá.", "Bấm Cuộc mới rồi hỏi tiếp.", 503, "model") from None
            if l.chuyen != "xin":
                return ra
            l.chuyen, yc = "roi", replace(yc, chu=loi_dan.VUA_CHUYEN + yc.chu)
        except (dong_co.TamNghi, dong_co.ChuaDung) as e:
            e.chon, loi = chon, loi or e
            await quyen.bo_viec_chua_chay(l)
            dong_co.bao_nghi(l.bo_nao, chon, e)
    raise loi


async def _cho_may(l: Luot, yc: dong_co.YeuCau, chon: dong_co.Chon, lam_do: bool) -> dong_co.YeuCau:
    """Máy không giữ phiên của hội thoại này thì nghe kể lại. `lam_do`: máy trước đứt giữa lượt, kể cả bước đã chạy để không làm lần nữa."""
    if chon.may == "claude" and yc.phien:
        return replace(yc, chon=chon)
    chu, cu = yc.chu, yc.ke() if yc.ke else ""
    if lam_do and (da := ke_buoc(l)):
        chu = f"[Lượt này đã chạy các bước sau rồi đứt giữa chừng. Bước đã xong thì không làm lại, dùng luôn kết quả.]\n{da}\n\n{chu}"
    if cu:
        chu = f"[Hội thoại trước đó, chép lại]\n{cu}\n\n[Câu cần trả lời bây giờ]\n{chu}"
    chu = await asyncio.to_thread(gan_harness.dau_phien, l) + chu
    return replace(yc, chon=chon, phien=None, chu=chu)


def ke_buoc(l: Luot, tran: int = 40_000) -> str:
    """Các bước đã chạy trong lượt này kèm kết quả, bước nào cũng có mặt, kết quả dài thì cắt."""
    moi = tran // max(len(l.buoc), 1)
    return "\n".join(
        f"- {b['nhan']} [{'xong' if b['trang_thai'] == 'xong' else 'CHƯA xong'}] {json.dumps(b['tham_so'], ensure_ascii=False)[:600]}\n  kết quả: "
        f"{khoa.che(l.du.get(b['ma'], str(b['ket_qua'])), l.bi_mat)[:moi]}"
        for b in l.buoc.values()
    )


def ke_ca_luot(l: Luot) -> str:
    """Hội thoại kể cả câu vừa trả lời và các bước của nó, để viết lại câu đó mà không cần phiên cũ."""
    return "\n\n".join(
        p
        for p in (
            hoi_thoai.ke_lai(l.bo_nao, l.hoi_thoai, l.ma),
            f"[Các bước Zero đã chạy cho câu này]\n{ke_buoc(l)}" if l.buoc else "",
            f"Zero: {l.chu}",
        )
        if p
    )


async def _nghe(l: Luot, yc: dong_co.YeuCau) -> str:
    """Đưa từng sự kiện của một máy vào lượt, trả về đoạn chữ cuối."""
    dich = (
        None if l.goc.nen or l.tg else dich_nghi.NguoiDich(l.bo_nao, lambda chu: l.nghi_ra(dich_nghi.ngan(chu)), l.nhip.con, l.hoi["chu"])
    )  # không ai ngồi xem thì khỏi dịch
    try:
        return await _nghe_tiep(l, yc, dich)
    finally:
        l.nhip.bo_cho()
        if dich:
            dich.dong()


async def _nghe_tiep(l: Luot, yc: dong_co.YeuCau, dich: "dich_nghi.NguoiDich | None") -> str:
    cuoi = nghi = ""
    ghi: dict[str, sinh_tep.DangGhi] = {}
    if dich and len(l.hoi["chu"].split()) >= CAU_DAI:
        dich.bat_dau(l.hoi["chu"])
    ten_may = dong_co.ten_may(yc.chon)
    l.dang_cho("goi", ten=ten_may)
    dang, soan, soan_luc = "", "", 0.0  # bước mà tham số đang được viết ra, tham số đó tới lúc này, và lần cuối báo đã viết tới đâu
    async for kieu, *d in vong.canh(l, dong_co.chay(yc)):
        if kieu == "xong":
            cuoi = d[0]
        if kieu == "vet" and "token_ra" in d[0]:
            vet.cong(l.vet, d[0], l.bo_nao, l.hoi_thoai, yc.phien)
            continue
        if kieu == "thu_lai":
            l.dang_cho("thu_lai", ten=ten_may, lan=d[0], toi_da=d[1])
        elif kieu == "nghi" or kieu in ("chu", "goi") and l.vet["mang"]["cho"]["vi"] == "thu_lai":
            l.dang_cho("nghi", ten=ten_may)
        if kieu == "chu":
            if l.bao_truoc:
                l.bao_truoc, l.chu, l.tu_doan = False, "", 0
                l.phat("chu_moi")
            them = ("\n\n" if l.doan_moi and l.chu else "") + d[0]
            l.doan_moi = False
            if not l.nghi_xong:
                l.nhip.bo_cho()
                if dich:
                    dich.bo_cho()
                    await asyncio.sleep(l.nhip.non())  # dòng cuối vừa hiện mà mất ngay thì chỉ là một cái nháy
                l.nghi_xong = time.monotonic() - l.bat_dau
            l.chu += them
            l.phat("chu", them=khoa.che(them, l.bi_mat))
        elif kieu == "doan":
            l.doan_moi = True
        elif kieu == "nghi":  # phát từng câu đã trọn
            *cau, nghi = HET_CAU.split(nghi + d[0])
            l.nghi_xong = 0.0
            if dich and not dich.viec:
                dich.bat_dau(l.hoi["chu"])
            for c in cau:
                if not (dich and (l.y_nghi or l.nhip.cho)) and dich_nghi.nen_dua_thang(l._don(c)):
                    l.nghi_ra(c)
                elif dich and len(c) > 12:
                    dich.them(c)
        elif kieu == "dan" and dang in ghi:
            if moi := ghi[dang].them(d[0]):
                l.phat("ghi", **khoa.che({"buoc": dang, **moi}, l.bi_mat))
        elif kieu == "dan" and dang:
            soan += d[0]
            if time.monotonic() - soan_luc > sinh_tep.NHIP_SOAN and (
                nhan := quyen.nhan_soan(l.buoc[dang]["ten"], soan)
            ):  # tham số dài còn đang viết: nói đã tới đâu, kẻo màn đứng im cả chục giây
                soan_luc = time.monotonic()
                _doi_buoc(l, dang, nhan=nhan)
        elif kieu == "goi" and d[1] in quyen.BUOC_AN:
            dang = ""
        elif kieu == "goi":
            ten, ts = ket_noi.mo_goi(d[1], d[2])
            if dang != d[0]:
                soan, soan_luc = "", time.monotonic()
            dang = d[0]
            _khep_doan(l, ten)
            l.bao_truoc = l.bao_truoc or l.cac_doan != [] and l.cac_doan[-1][1] and _la_bao_truoc(l.chu)
            l.nhip.bo_cho()  # ý đang đợi nói về lúc trước bước này
            if ten in sinh_tep.GHI and dang not in ghi:
                ghi[dang] = sinh_tep.DangGhi(l.cwd, ten)
                if dich:
                    dich.bo_cho()  # ý nghĩ trước lúc ghi tệp mà tới sau thẻ tệp thì trông như làm rồi mới tính
            tep = ten in sinh_tep.GHI and ts and (ghi[dang].tep or sinh_tep.tep_cua(l.cwd, str(ts.get(sinh_tep.GHI[ten][0]) or "")))
            _doi_buoc(
                l,
                dang,
                ten=ten,
                nhan=quyen.nhan_buoc(l.bo_nao, ten, ts),
                tham_so=_cat(ts),
                ket_qua="",
                trang_thai="dang",
                **({"tep": tep} if tep else {}),
            )
        elif kieu == "kq" and d[0] in l.buoc:
            l.du[d[0]], b = khoa.che(d[1], l.bi_mat), l.buoc[d[0]]
            if "tep" in b:  # tệp đã ghi xong: ý nào còn đang viết về nó là chuyện cũ
                l.nhip.bo_cho()
                if dich:
                    dich.bo_cho()
            _doi_buoc(
                l,
                d[0],
                **({"tep": {**b["tep"], "so": sinh_tep.so_dong(b["ten"], b["tham_so"], d[1])}} if "tep" in b else {}),
                ket_qua=_che_kin(l, d[0], _cat(d[1])),
                trang_thai="tu_choi" if d[0] in l.tu_choi else "loi" if d[2] else "xong",
            )
        elif kieu == "vet":
            l.vet |= d[0]
        elif kieu == "phien":
            kho.sua(l.bo_nao, "hoi_thoai", l.hoi_thoai, phien=d[0])
        elif kieu == "may_chu":
            for s in d[0]:
                if s.get("status") not in ("connected", "pending") and s["name"] != "zero":
                    ten = ket_noi.hong_luc_chay(l.bo_nao, s["name"])
                    _doi_buoc(
                        l,
                        "noi-" + s["name"],
                        ten="ket_noi",
                        nhan=f"Không nối được ứng dụng {ten}",
                        tham_so={},
                        ket_qua="Mở trang Ứng dụng để xem lý do.",
                        trang_thai="loi",
                    )
        elif kieu == "xong" and not l.chu.strip():
            l.chu = d[0]
            l.phat("chu", them=khoa.che(d[0], l.bi_mat))
        if kieu in ("goi", "kq") or time.monotonic() - l.luu_luc > 2:
            l.luu_luc = time.monotonic()
            await asyncio.to_thread(luu(l, chay=False))
    if yc.chon.may != "claude":
        kho.sua(l.bo_nao, "hoi_thoai", l.hoi_thoai, phien=None)  # phiên Claude cũ không có câu này: lần sau kể lại từ đầu
    return cuoi


_BAO_TRUOC = re.compile(
    r"(?:(?:dạ|vâng|được|rồi|giờ|bây giờ|trước hết|tiếp theo)[, ]+)*(?:(?:để )?(?:em|mình|tôi|cháu|zero) (?:(?:cũng|vẫn|đang|sẽ|cần|thử|xin|đi)\s+)*(?:xem|kiểm|tra|đọc|tìm|mở|tính|thử|đối chiếu|soát|lấy|gọi|chạy|làm|ghi|tạo|lập|dựng)|đang )",
    re.I,
)


_DANG_DO = re.compile(
    r"(?:em|mình|tôi|cháu|zero) (?:đã|vừa) [^.!?]*(?:,|\brồi\b|\bvà\b) *(?:giờ|bây giờ|đang|còn|để) (?:(?:em|mình|tôi|cháu|zero) )?(?:đang |sẽ )?(?:nhìn|xem|kiểm|soát|đọc|đối chiếu|mở|làm)[^.!?]*[.!?:]?$",
    re.I,
)  # "Em đã tạo xong tệp, giờ đang nhìn lại biểu đồ"


def _la_bao_truoc(chu: str) -> bool:
    """Chữ viết ra trước một bước mà chỉ báo là sắp làm bước đó, như "Em đang kiểm lại giá vốn rồi tính lãi". Bước đã hiện ở dòng riêng của nó."""
    chu = chu.strip()
    return bool(chu) and len(chu) <= 240 and "\n" not in chu and bool(_BAO_TRUOC.match(chu) or _DANG_DO.match(chu))


_GHI_NHO = re.compile(r"mcp__zero__(?:viec_cua_toi|muc_gui)")  # làm sau khi đã trả lời, nên chữ đứng trước nó thường là chính câu trả lời
_HET_CAU_VAN = re.compile(r"(?<=[.!?:…])\s+")
_SAP_LAM = re.compile(
    r"(?:^|[,;:]\s*|\s(?=(?:nên|rồi|giờ|để|nhưng|còn)\s+(?:em|mình|tôi|cháu|con|zero)\s))(?:(?:nhưng|dạ|vâng|được|rồi|giờ|bây giờ|trước hết|tiếp theo|để|nên|thì|còn|xong)[, ]+)*(?:(?:em|mình|tôi|cháu|con|zero)\s+(?!(?:đã|vừa|thấy|nghĩ|khuyên|đề xuất|đề nghị|gợi ý|chưa|không|hiểu|xin lỗi|nghiêng|chọn|giữ|ước|đoán|cho rằng|tin|nhớ|biết|có|là|hỏi|gửi|mời)\b)\w|đang )|"
    r"^(?:dùng|chụp|kiểm|xem|đọc|mở|sửa|chỉnh|ghi|tính|tìm|thử|chạy|lấy|xuất|vẽ|dựng|đối chiếu|so)\s.*\b(?:để|rồi|lại|trước|đã|thử)\b",
    re.I,
)  # "Dùng trình duyệt có sẵn để chụp": lời kể bỏ trống chữ em


def _khep_doan(l: Luot, buoc: str) -> None:
    """Một bước vừa bắt đầu: chữ viết từ bước trước tới đây là một đoạn."""
    if chu := l.chu[l.tu_doan :].strip():
        l.cac_doan.append([chu, False])
        l.tu_doan = len(l.chu)
    if l.cac_doan:
        l.cac_doan[-1][1] |= not _GHI_NHO.fullmatch(buoc)


def _la_loi_do(doan: str, sau: str) -> bool:
    """Đoạn này chỉ kể việc đang làm dở: một đoạn ngắn, câu cuối báo bước kế, và bỏ nó đi thì phần viết sau không thiếu gì. Không chắc thì giữ, vì câu trả lời thật cũng có khi viết trước bước cuối."""
    cuoi = _HET_CAU_VAN.split(doan)[-1]
    if len(doan) > 400 or re.search(r"\n|\*\*|\]\(|^[-|#>]", doan) or cuoi.endswith("?") or not (m := _SAP_LAM.search(cuoi)):
        return False
    tin, bao = doan[: len(doan) - len(cuoi) + m.start()], cuoi[m.start() :]  # điều vừa thấy, và lời báo bước kế
    so = re.findall(r"\d[\d.,]*", tin) + re.findall(r"\d+[.,]\d[\d.,]*|\d{3,}|\d+(?=\s*%)", bao)
    return all(s.rstrip(".,") in sau for s in so) and (len(sau) >= len(doan) or not tin and not re.search(r"\bnên\b|\brồi\s*[,.:]", bao))


def _xep_loi_do(l: Luot) -> None:
    """Viết xong rồi mới biết đoạn nào là lời làm dở: các đoạn đó về khung các bước, đọc lại vẫn thấy. Người quay lại sau khi bỏ đi thì câu đầu là kết quả."""
    cuoi = l.chu[l.tu_doan :].strip()
    if not cuoi:
        return
    giu, do = [cuoi], []
    for chu, lam in reversed(l.cac_doan):
        (do if lam and _la_loi_do(chu, "\n\n".join(giu)) else giu).insert(0, chu)
    l.y_nghi += [y for d in do if (y := khoa.che(d, l.bi_mat)) not in l.y_nghi]
    if (moi := "\n\n".join(giu)).split() != l.chu.split():
        l.chu = moi
        l.phat("chu_sua", chu=khoa.che(moi, l.bi_mat), sua=None)


CHE_KIN = "Zero đọc nhưng không hiện ở đây vì có chuyện riêng của tiệm."


def _che_kin(l: Luot, ma: str, ket) -> object:
    """Người hỏi không quản trợ lý này mà bước vừa đọc ra chuyện riêng: giữ lại, đợi xem câu trả lời có kể chuyện đó không (`_mo_kin`). Trước đây câu trả lời từ chối khéo mà bấm vào bước là đọc được hết."""
    chu = ket if isinstance(ket, str) else json.dumps(ket, ensure_ascii=False)
    if la_quan_ly(l.bo_nao, l.nguoi) or not (kiem_khach.chuyen_kin(chu) or kiem_khach.chuyen_trong_nha(chu)):
        return ket
    l.kin[ma] = ket
    return CHE_KIN


def _mo_kin(l: Luot) -> None:
    """Câu trả lời đã xong mà không từ chối điều gì thì các bước hiện lại như thường."""
    if l.kin and l.chu.strip() and not kiem_khach.tu_choi_ke(l.chu):
        for ma, ket in l.kin.items():
            _doi_buoc(l, ma, ket_qua=ket)
    l.kin.clear()


def _doi_buoc(l: Luot, ma: str, **doi) -> None:
    l.buoc[ma] = khoa.che({**l.buoc.get(ma, {"ma": ma}), **doi}, l.bi_mat)
    l.phat("buoc", buoc=dict(l.buoc[ma]))


def _cat(vat, tran: int = CAT_CHU):
    if isinstance(vat, str):
        return vat if len(vat) <= tran else vat[:tran] + f"\n… (còn {len(vat) - tran} chữ)"
    if isinstance(vat, dict):
        return {k: _cat(v, tran) for k, v in vat.items()}
    return [_cat(v, tran) for v in vat] if isinstance(vat, list) else vat


def luu(l: Luot, chay: bool = True, **cot):
    """Ghi câu trả lời đang có vào sổ. `chay=False`: chưa ghi, trả về việc ghi để làm ở luồng khác, vì sổ có khi đang bận nơi khác ghi mà vòng sự kiện thì không được đợi. Bản cũ tới sau bản mới thì bỏ."""
    for ma, b in l.buoc.items():  # bước nào vừa đổi mới viết lại: việc dài có cả nghìn bước mà ghi sổ ở mỗi bước
        if (cu := l.buoc_viet.get(ma)) is None or cu[0] is not b:
            l.buoc_viet[ma] = b, json.dumps(b, ensure_ascii=False)
    l.lan_luu = lan = l.lan_luu + 1
    cot = {"chu": khoa.che(l.chu, l.bi_mat), "cac_buoc": f"[{', '.join(l.buoc_viet[ma][1] for ma in l.buoc)}]", **cot}

    def ghi() -> None:
        with l.khoa_luu:
            if lan == l.lan_luu:
                kho.sua(l.bo_nao, "tin", l.ma, **cot)

    return ghi() if chay else ghi


def _chot(l: Luot, trang_thai: str, loi: str | None) -> None:
    tat_may = l.ly_do_dung[0] == "loi" and not l.treo
    for ma in l.the:
        _dong_the(l, ma, "cho_muon" if tat_may else "het_han")
    for b in list(l.buoc.values()):
        if b["trang_thai"] == "dang":
            _doi_buoc(l, b["ma"], trang_thai="loi", ket_qua=b["ket_qua"] or "Chưa xong thì lượt dừng.")
    if trang_thai == "xong":
        _mo_kin(l)
    ms = int((time.monotonic() - l.bat_dau) * 1000)
    if trang_thai == "dung":
        l.chu = re.sub(
            r"(?<=\s)\w+$", "", l.chu
        )  # chữ cuối có khi mới ra một nửa: bỏ luôn lúc dừng, dấu cách còn lại nói cho phần viết tiếp biết chữ trước nó đã trọn
    if l.y_nghi:
        l.vet["nghi"] = {"y": l.y_nghi, "ms": int(l.nghi_xong * 1000) or ms}
    if mang_ := {k: v for k, v in l.vet.pop("mang", {}).items() if k != "cho"}:
        l.vet["mang"] = mang_
    vet.chot(l, trang_thai, tat_may)
    try:
        luu(l, trang_thai=trang_thai, loi=khoa.che(loi, l.bi_mat), ms=ms, vet=json.dumps(l.vet))
        kho.sua(l.bo_nao, "hoi_thoai", l.hoi_thoai, luc=kho.bay_gio())
        tin = hoi_thoai.tin_ra(l.bo_nao, kho.mot(l.bo_nao, "SELECT * FROM tin WHERE ma=?", l.ma))[0]
    except (OSError, sqlite3.Error) as e:  # ổ đầy, sổ bận: vẫn phải chốt, không thì trang quay mãi và cuộc này kẹt luôn
        nhat_ky.log.exception("Không ghi được câu trả lời %s", l.ma)
        trang_thai, loi = (
            "loi",
            f"Zero trả lời xong nhưng không ghi được vào ổ đĩa ({e}). Xem ổ còn chỗ không, chép câu này lại rồi gửi lại.",
        )
        tin = {
            "ma": l.ma,
            "vai": "zero",
            "chu": khoa.che(l.chu, l.bi_mat),
            "buoc": list(l.buoc.values()),
            "trang_thai": trang_thai,
            "loi": loi,
            "ms": ms,
            "luc": kho.bay_gio(),
            "tep": [],
            "mang": {},
            "tra_loi_cho": l.hoi["ma"],
        }
        _ghi_bu(
            lambda: kho.ghi(
                l.bo_nao, "UPDATE tin SET trang_thai='loi', chu=?, loi=? WHERE ma=? AND trang_thai='dang'", tin["chu"], tin["loi"], l.ma
            )
        )
    l.phat("xong", tin=tin)
    if l.goc is l and not tat_may:  # tắt ngang thì để dở, lần sau còn biết là chưa trả lời xong
        _dang_khep[l.hoi_thoai] = asyncio.create_task(asyncio.to_thread(gan_harness.khep, l, tin["chu"], True))
    dang_chay.pop(l.ma, None)
    l.du.clear()
    vua_xong[l.ma] = l
    if l.cha:
        l.goc.con |= {m: l.buoc[m] for m in l.da_duyet if m in l.buoc}
    for c in [c for c in dang_chay.values() if c.cha is l]:
        c.ly_do_dung = l.ly_do_dung
        c.viec.cancel()
    if len(vua_xong) > 100:
        vua_xong.popitem(last=False)
    shutil.rmtree(l.tam, ignore_errors=True)
    nhat_ky.ghi(l.bo_nao, "Lượt " + trang_thai, f"{l.ma} {ms} ms, {len(l.buoc)} bước. {loi or ''}", loi=trang_thai == "loi")
    if l.lan and not tat_may:  # Zero đang tắt thì để dở, lúc mở lại mới quyết
        try:
            theo_lich.xong_luot(l, trang_thai, khoa.che(loi, l.bi_mat))
        except (OSError, sqlite3.Error):
            nhat_ky.log.exception("Chưa ghi được lần chạy %s, sẽ ghi lại", l.lan)
            _ghi_bu(lambda: theo_lich.xong_luot(l, trang_thai, khoa.che(loi, l.bi_mat)))
        except Exception:
            nhat_ky.log.exception("Không chốt được lần chạy %s", l.lan)
    mang.sau_luot(l, trang_thai)


_bu: set = set()


def _ghi_bu(ghi: Callable[[], object]) -> None:
    """Ổ đầy hay sổ bận lúc chốt: ghi lại tới khi được, không thì Thử lại và lịch của việc này kẹt tới lúc mở lại Zero."""

    async def lam():
        while True:
            await asyncio.sleep(GHI_LAI)
            try:
                return ghi()
            except (OSError, sqlite3.Error):
                continue

    v = asyncio.get_running_loop().create_task(lam())
    _bu.add(v)
    v.add_done_callback(_bu.discard)


def hien_tai(ma: str) -> dict:
    """Trạng thái lúc này của câu đang chạy, chồng lên khuôn của `hoi_thoai.tin_ra`. Trang bày trọn nó trong một lần vẽ rồi nghe tiếp từ sự kiện sau `den`.
    Lấy `hien` trước: phần còn lại có mới hơn thì sự kiện kế chỉ đặt lại đúng giá trị đó."""
    l = dang_chay.get(ma) or vua_xong.get(ma)
    if not l:
        return {}
    h = l.hien
    return {
        "chu": h.chu,
        "buoc": list(l.buoc.values()),
        "mang": l.vet.get("mang", {}),
        "nghi": {"y": list(l.y_nghi), "ms": int(l.nghi_xong * 1000) or None},
        "tiep": {"den": h.den, "gom": h.gom, "y": h.y, "im": int((time.monotonic() - l.luc_phat) * 1000)},
    }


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


async def dung(ma: str, bo_nao: str = "") -> None:
    l = dang_chay.get(ma)
    if not l and bo_nao:  # câu đã vào sổ mà lượt hỏng ngay trước lúc chạy: không ai chốt nó, và cuộc bị khoá theo
        kho.ghi(bo_nao, "UPDATE tin SET trang_thai='loi', loi='Câu này chưa chạy được.' WHERE ma=? AND trang_thai='dang'", ma)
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


# ---------- thẻ ----------
def moc_the() -> str:
    """Thẻ hiện trước lúc này là quá hạn, không bấm được nữa."""
    return (datetime.now().astimezone() - HAN_THE).isoformat(timespec="seconds")


async def hien_the(
    l: Luot,
    nhan: str,
    cong_cu: str,
    tham_so: dict,
    buoc: str | None = None,
    luon: str = "",
    can_cu: str = "",
    nhan_ai: dict | None = None,
    canh: str = "",
    an: tuple[str, ...] = (),
) -> tuple[bool, str]:
    """Hiện thẻ, đợi người bấm tối đa mười phút. Trả về (được làm, lời nói lại cho model). Không ai bấm thì thẻ còn bấm được trong 24 giờ. `luon`: xem `quyen.luon_dong_y`. `an`: tham số chỉ máy cần, thẻ không bày ra.
    Người sửa lời trên thẻ thì `tham_so` được thay ngay tại chỗ."""
    con, l = l, l.goc
    if con is not l:
        nhan = f"Phần việc giao riêng: {nhan}"
    the = {
        "ma": kho.ma_moi(),
        "tin": l.ma,
        "nhan": nhan,
        "cong_cu": cong_cu,
        "tham_so": khoa.che(
            _cat(
                {k: v for k, v in ket_noi.mo_goi(cong_cu, tham_so)[1].items() if k not in an},
                the_gui.TRAN if the_gui.o_chu(cong_cu, tham_so) else CAT_CHU,
            ),
            l.bi_mat,
        ),
        "trang_thai": "cho",
        "buoc": buoc if con is l else None,
        "luc": kho.bay_gio(),
        "luon": luon,
        "can_cu": can_cu,
        "nhan_ai": nhan_ai or {},
    }
    kho.them(
        l.bo_nao,
        "the",
        **{**the, "tham_so": json.dumps(the["tham_so"], ensure_ascii=False), "nhan_ai": json.dumps(the["nhan_ai"], ensure_ascii=False)},
        hoi_thoai=l.hoi_thoai,
        lan=l.lan,
        du=khoa.ma_hoa(tham_so),
        canh=canh,
    )
    l.the_canh[the["ma"]] = canh
    doi = _the_cho[the["ma"]] = asyncio.get_running_loop().create_future()
    the["noi"] = xin_trang.cac_noi(tham_so) if luon == "ca_trang" else []
    the["gui"] = the_gui.cho_trang(l.bo_nao, cong_cu, tham_so, the["tham_so"])
    l.the[the["ma"]] = the
    l.phat("the", the=the)
    mang.the_moi(l, the)
    if l.nen:  # không ai ngồi trước trang nên báo ngay, không đợi hết mười phút
        _bao_can_bam(l.bo_nao, l.nguoi["ma"], {**the, "hoi_thoai": l.hoi_thoai, "lan": l.lan})
    elif l.tg:
        telegram.xep(l.bo_nao, l.nguoi["ma"], "the", the["ma"], telegram.cho_rieng(l.tg["chat"]))
    else:
        telegram.xep(l.bo_nao, l.nguoi["ma"], "the", the["ma"], sau=telegram.CHO_THE)
    try:
        kq = await asyncio.wait_for(
            doi, min(DOI_NEN, dong_co.DOI_NGUOI_BAM) if l.nen and (the["gui"] or cong_cu == THE_DOI_GOC) else dong_co.DOI_NGUOI_BAM
        )  # việc nền soạn mấy thư liền: đừng đứng đợi từng thẻ
    except TimeoutError:
        kq = "cho_muon"
        if not l.nen:
            _bao_can_bam(l.bo_nao, l.nguoi["ma"], {**the, "hoi_thoai": l.hoi_thoai, "lan": None})
    the_gui.nhan(con, l, the, tham_so, buoc)
    _dong_the(l, the["ma"], kq)
    if kq != "dong_y" and buoc:
        con.tu_choi.add(buoc)
    co = "Gửi" if the["gui"] else "Đồng ý"  # đúng chữ trên nút người dùng đang thấy
    return kq == "dong_y", {
        "dong_y": "",
        "khong": f"{l.nguoi['ten']} đã bấm Không. Việc này CHƯA làm. Đừng tìm đường khác, nói rõ là chưa làm.",
        "cho_muon": f"Chưa ai bấm. Việc này CHƯA làm. Thẻ vẫn còn trên trang trong 24 giờ, {l.nguoi['ten']} bấm {co} lúc nào thì Zero làm "
        "đúng việc này lúc đó. Đừng tìm đường khác, đừng gọi lại. "
        + ("Làm tiếp các phần khác, rồi trong câu trả lời nói rõ phần này" if l.nen else "Trả lời luôn: nói rõ là chưa làm và")
        + " đang chờ bấm "
        + co
        + ".",
    }.get(kq, "")


def _bao_can_bam(bo_nao: str, nguoi: str, the: dict) -> None:
    v = the["lan"] and theo_lich.cua_lan(bo_nao, the["lan"])
    ts = the["tham_so"] if isinstance(the["tham_so"], dict) else json.loads(the["tham_so"])
    # Chữ dài nhất là chữ sẽ gửi: để lên đầu cho người quyết được mà chưa cần mở. Lệnh máy thì nhãn đã nói thay.
    chu = "" if the["cong_cu"] == "Bash" else max((c for c in ts.values() if isinstance(c, str)), key=len, default="")
    bao.gui(
        bo_nao,
        nguoi,
        "can_quyet",
        f"Cần bấm: {v['ten']}" if v else "Zero đang chờ bấm Đồng ý",
        f"{chu[:300]} · {the['nhan']}" if chu else the["nhan"],
        hoi_thoai=the["hoi_thoai"],
        tin=the["tin"],
        viec=v["ma"] if v else "",
        the=the["ma"],
    )


def _dong_the(l: Luot, ma: str, kq: str) -> None:
    doi = _the_cho.pop(ma, None)
    if not doi:
        return
    if not doi.done():
        doi.set_result(kq)
    the = l.the[ma] = {**l.the[ma], "trang_thai": kq}
    kho.sua(l.bo_nao, "the", ma, trang_thai=kq, bam_luc=kho.bay_gio(), da_chay=int(kq != "cho_muon"))
    l.phat("the", the=the)
    if kq != "cho_muon":
        bao.the_da_bam(l.bo_nao, ma)
    nhat_ky.ghi(l.bo_nao, f"Thẻ {kq}", f"{the['nhan']} {json.dumps(the['tham_so'], ensure_ascii=False)}")


_NGUOI_HOI = "ifnull((SELECT q.vet ->> '$.nguoi' FROM tin a JOIN tin q ON q.ma=a.tra_loi_cho WHERE a.ma=t.tin), h.nguoi)"  # cuộc cũ có vài người nhắn: thẻ của câu ai hỏi thì chỉ người đó bấm


def the_cua(bo_nao: str, nguoi: str, ma: str) -> dict:
    t = kho.mot(bo_nao, f"SELECT t.*, {_NGUOI_HOI} cua FROM the t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.ma=? AND cua=?", ma, nguoi)
    if not t:
        raise Loi("Không có thẻ này.", ma=404)
    return t


async def bam(
    bo_nao: str, nguoi: dict, ma: str, dong_y: bool, tg: dict | None = None, luon: bool = False, sua: list[dict] | None = None
) -> dict:
    """Bấm thẻ, từ trang web hay từ nơi khác. `luon`: từ giờ thôi hỏi việc này, chỉ Chủ và Quản lý; ở thẻ mở trang web thì là cho cả trang trong cuộc này. `sua`: lời đang hiện trên thẻ gửi tin, gửi thư, xem `the_gui`. Lượt còn đợi thì chạy tiếp ngay. Lượt đã hết thì mở lượt nối tiếp và trả về `tin_zero` của nó."""
    for _ in range(100):  # thẻ vừa hết mười phút đúng lúc này: đợi lượt kia ghi nó thành thẻ bấm muộn đã, kẻo báo nhầm là đã bấm rồi
        if not ((doi := _the_cho.get(ma)) and doi.done()):
            break
        await asyncio.sleep(0)
    t = the_cua(bo_nao, nguoi["ma"], ma)
    ca_trang = t["luon"] == "ca_trang"
    if luon and not (dong_y and (ca_trang or t["luon"] == "duoc" and la_quan_ly(bo_nao, nguoi))):
        raise Loi("Việc này không bỏ hỏi từ thẻ được.", "Bấm Đồng ý để làm đúng lần này.", 403)
    moi = the_gui.soan(bo_nao, t, sua) if dong_y and sua and t["trang_thai"] in ("cho", "cho_muon") else None
    bo_hoi = xin_trang.cho_ca_trang if ca_trang else quyen.bo_hoi
    doi, kq = _the_cho.get(ma), "dong_y" if dong_y else "khong"
    if doi and not doi.done():
        if moi:
            the_gui.ghi(bo_nao, nguoi, t, moi)
        ra = {"luon": bo_hoi(bo_nao, nguoi, t)} if luon else {}
        doi.set_result(kq)
        return ra
    if dong_y and (cam := quyen.chan_the(bo_nao, nguoi, t)):  # vừa mất quyền dùng ứng dụng đó, hay ứng dụng vừa về Chỉ xem
        raise Loi(cam, "Nhờ Chủ hay Quản lý đổi ở trang Ứng dụng rồi bấm lại.", 403)
    if dong_y:  # việc của thẻ làm tiếp trong đúng bản đã hỏi, và người bấm thấy nó
        hoi_thoai.dua_len(bo_nao, t["tin"])
        t["hoi_thoai"] = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], t["tin"])["hoi_thoai"]
    # Hai nơi cùng bấm thì chỉ một nơi đổi được dòng này
    if not kho.ghi(
        bo_nao, "UPDATE the SET trang_thai=?, bam_luc=? WHERE ma=? AND trang_thai='cho_muon' AND luc>=?", kq, kho.bay_gio(), ma, moc_the()
    ):
        raise Loi("Thẻ này đã bấm rồi hoặc đã hết hạn.", "Cần làm lại thì nhắn Zero.", 409)
    if moi:
        the_gui.ghi(bo_nao, nguoi, t, moi)
    bao.the_da_bam(bo_nao, ma)
    nhat_ky.ghi(bo_nao, f"Thẻ {kq}, bấm muộn", t["nhan"])
    if not dong_y:
        await gan_harness.tu_choi_muon(thu_muc.nha(bo_nao), t)
        return {}
    ra = {"luon": bo_hoi(bo_nao, nguoi, t)} if luon else {}
    if t["cong_cu"] == dong_co.THE_DOI_MODEL:  # việc đang đợi tự thấy thẻ này đã bấm
        return {}
    return {"tin_zero": await _chay_the(bo_nao, nguoi, t, tg), **ra}


async def _chay_the(bo_nao: str, nguoi: dict, t: dict, tg: dict | None = None, theo: str = "", bo: str = "") -> dict:
    """Lượt nối tiếp cho thẻ bấm muộn: `dung_the` cho đúng công cụ, đúng tham số đã duyệt đi qua một lần. `theo`, `bo`: đang thử lại lượt nối tiếp trước, xem `thu_lai`."""
    cu = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], t["tin"])
    hoi = hoi_thoai.lay_tin(bo_nao, nguoi["ma"], cu["tra_loi_cho"])
    dap = _noi_tiep(bo_nao, {**cu, "ma": theo or cu["ma"], "lan": t["lan"]}, hoi, tg, bo, the=t["ma"])
    l = Luot(bo_nao, nguoi, t["hoi_thoai"], dap["ma"], hoi=hoi, lan=t["lan"], tg=tg)
    l.vet["the"], l.the_duyet = t["ma"], {**t, "tham_so": khoa.giai(t["du"])}
    viec = json.dumps(l.the_duyet["tham_so"], ensure_ascii=False)
    await _bat_dau(
        l,
        f"[{nguoi['ten']} vừa bấm Đồng ý cho thẻ chờ từ {t['luc'][:16].replace('T', ' ')}. Gọi ngay công cụ này, đúng một lần, đúng tham số dưới đây, không hỏi lại.\nCông cụ: {t['cong_cu']}\n"
        f"Xong thì làm nốt phần còn thiếu của câu hỏi cũ, nếu có. Trả lời ngắn: việc vừa làm và kết quả, không lặp lại câu trả lời trước.]\n{viec}",
    )
    return hoi_thoai.tin_ra(bo_nao, dap)[0]


def con_bam_muon(l: Luot, buoc: str | None) -> bool:
    """Thẻ của bước này chưa ai bấm và vẫn bấm được sau khi lượt xong."""
    return any(t["buoc"] == buoc and t["trang_thai"] == "cho_muon" for t in l.goc.the.values()) if buoc else False


def dung_the(l: Luot, cong_cu: str, buoc: str | None) -> dict | None:
    """Tham số đã duyệt, nếu lượt này chạy tiếp một thẻ bấm muộn của đúng công cụ đó và chưa dùng. Dùng được đúng một lần, kể cả qua lần mở lại."""
    t = l.the_duyet
    if not t or t["cong_cu"] != cong_cu or not kho.ghi(l.bo_nao, "UPDATE the SET da_chay=1 WHERE ma=? AND da_chay=0", t["ma"]):
        return None
    t["da_chay"] = 1
    if buoc in l.buoc:
        _doi_buoc(l, buoc, tham_so=_cat(ket_noi.mo_goi(cong_cu, t["tham_so"])[1]))
    if t.get("nguoi_sua"):
        the_gui.da_sua(l, cong_cu, t["tham_so"], buoc)
    return t["tham_so"]


def dau(bo_nao: str, ma_ht: str) -> str:
    """Dấu của một hội thoại, đổi khi có tin mới, lượt xong, hay thẻ đổi trạng thái."""
    t = ma_ht and kho.mot(
        bo_nao,
        "SELECT t.ma, t.trang_thai, h.luc FROM tin t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.hoi_thoai=? ORDER BY t.so DESC LIMIT 1",
        ma_ht,
    )  # luc: câu thử lại đứng ở giữa cuộc thì tin cuối không đổi
    the = kho.doc(bo_nao, "SELECT trang_thai FROM the WHERE hoi_thoai=? ORDER BY rowid", ma_ht) if t else []
    hoi = (
        kho.doc(bo_nao, "SELECT ma FROM tin WHERE hoi_thoai=? AND vai='nguoi' ORDER BY so DESC LIMIT 3", ma_ht) if t else []
    )  # câu của nơi khác lọt vào cùng lúc trang tự gửi thì trang nhận ra nhờ mã
    return f"{t['ma']} {t['trang_thai']} {t['luc']} @{','.join(h['ma'] for h in hoi)} {' '.join(x['trang_thai'] for x in the)}" if t else ""


def dau_ds(bo_nao: str, nguoi: str) -> str:
    """Dấu của danh sách cuộc, đổi khi có cuộc mới, tin mới ở cuộc nào đó, hay đổi tên."""
    h = kho.mot(bo_nao, "SELECT count(*) n, max(luc) luc, sum(length(ten)) ten FROM hoi_thoai WHERE nguoi=? AND an=0", nguoi)
    return f"{h['n']} {h['luc']} {h['ten']}"


def _the_vua_tu_choi(bo_nao: str, nguoi: dict, ma_ht: str, tin_nay: str) -> str:
    """Thẻ bị bấm Không sau khi lượt đã hết: Claude chưa biết, kể cho nó ở câu tiếp theo."""
    ds = kho.doc(
        bo_nao,
        """SELECT nhan FROM the WHERE hoi_thoai=? AND trang_thai='khong' AND da_chay=0 AND bam_luc>=(SELECT max(t.luc) FROM tin t WHERE t.hoi_thoai=the.hoi_thoai
        AND t.vai='zero' AND t.so<(SELECT so FROM tin WHERE ma=?))""",
        ma_ht,
        tin_nay,
    )
    return "".join(f'[{nguoi["ten"]} đã bấm Không cho thẻ "{t["nhan"]}". Việc đó không làm.]\n' for t in ds)


def the_cu(bo_nao: str, t: dict) -> bool:
    """Thẻ lệnh máy hay thẻ xin phép của bản trước: ngoài trang Code không còn công cụ đó nên bấm cũng không chạy được."""
    return (
        not t["cong_cu"].startswith("mcp__")
        and t["cong_cu"] != dong_co.THE_DOI_MODEL
        and not kho.mot(bo_nao, "SELECT 1 FROM ma_phien WHERE hoi_thoai=?", t["hoi_thoai"])
    )


def _bo_viec_dai(bo_nao: str) -> int:
    """Việc chia mục của bản trước còn dở: không còn ai chạy tiếp kiểu đó, nên nói rõ đã tới đâu để người dùng nhắn lại."""
    ds = kho.doc(
        bo_nao,
        "SELECT d.ma, d.tin, d.ten, (SELECT count(*) FROM muc WHERE viec=d.ma) tong, (SELECT count(*) FROM muc WHERE viec=d.ma AND trang_thai='xong') xong FROM viec_dai d WHERE d.trang_thai='dang'",
    )
    for d in ds:
        kho.sua(bo_nao, "viec_dai", d["ma"], trang_thai="dung", cho="")
        kho.ghi(
            bo_nao,
            "UPDATE tin SET trang_thai='loi', loi=? WHERE ma=? AND trang_thai='dang'",
            f'Zero vừa lên bản mới lúc việc này đang làm dở, xong {d["xong"]} trên {d["tong"]} mục. Nhắn "làm tiếp phần còn lại" thì Zero làm nốt.',
            d["tin"],
        )
    return len(ds)


def don_sau_khi_tat() -> None:
    """Lúc mở lại: lượt dở dang của lần chạy trước thành lỗi có lý do, thẻ đang chờ thành thẻ bấm muộn, việc theo lịch bị cắt ngang thì quyết tiếp."""
    from .mang import tro_chuyen

    for bo_nao in kho.moi_bo_nao():
        try:
            tro_chuyen.noi_lai_ban(bo_nao)
        except Exception:  # sổ lạ tới mức nào thì Zero cũng phải mở được
            nhat_ky.log.exception("Không nối lại được các bản của trợ lý %s", bo_nao)
        n = _bo_viec_dai(bo_nao) + kho.ghi(
            bo_nao, "UPDATE tin SET trang_thai='loi', loi=?, vet=json_set(vet, '$.nguon_loi', 'ha_tang') WHERE trang_thai='dang'", BI_TAT
        )
        kho.ghi(bo_nao, "UPDATE the SET trang_thai=CASE WHEN du IS NULL THEN 'het_han' ELSE 'cho_muon' END WHERE trang_thai='cho'")
        for t in kho.doc(bo_nao, "SELECT ma, cong_cu, hoi_thoai FROM the WHERE trang_thai='cho_muon'"):
            if the_cu(bo_nao, t):
                kho.sua(bo_nao, "the", t["ma"], trang_thai="het_han")
        for t in kho.doc(
            bo_nao,
            f"""SELECT t.*, {_NGUOI_HOI} nguoi FROM the t JOIN hoi_thoai h ON h.ma=t.hoi_thoai WHERE t.trang_thai='cho_muon' AND t.luc>=?
                AND NOT EXISTS(SELECT 1 FROM bao WHERE the=t.ma)""",
            moc_the(),
        ):
            _bao_can_bam(bo_nao, t["nguoi"], t)
        theo_lich.bo_cach_cu(bo_nao)
        theo_lich.sau_khi_tat(bo_nao)
        if n:
            nhat_ky.ghi(bo_nao, "Dọn sau khi tắt", f"{n} lượt dở dang")
    shutil.rmtree(kho.goc / "tam", ignore_errors=True)
