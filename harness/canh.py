"""Phần canh của một bộ não: những điều lời dặn không bảo đảm được nên giao cho code. Cổng gửi ra ngoài, sổ việc đã gửi, quy định có khoá, soát mỗi ngày.

Quy định là các dòng chữ do nơi gọi đưa vào, mỗi điều một dòng `- ...`. Phần này không biết chúng nằm ở đâu."""
import datetime as dt
import hashlib
import json
import re
import threading
from pathlib import Path
from typing import Callable, Sequence

from . import chu as phep
from . import muc
from .muc import Muc, Quyet
from .so import LUC, So

NHIEU_QUY_DINH = 40  # nhiều hơn thì nhắc gộp
NGAY_TRUNG = 2  # lệnh y hệt trong chừng này ngày là gửi trùng


class Canh:
    """`nha`: chỗ riêng của phần canh, ngoài tầm ghi của trợ lý."""

    def __init__(self, nha: Path):
        self.so = So(nha / "so.jsonl")

    # ---------- cổng ----------
    def xin(self, phien: str, luot: str, ma: str, cong_cu: str, vao: dict, *, kenh: str, ung_dung: Muc = "de_xuat", muc_cua: Callable[[str], Muc | None] = lambda k: None,
            luon_hoi: bool = False, lich: bool = False, da_duyet: bool = False, co_nguoi: bool = False, nhac: str = "", ten: dict[str, str] | None = None, phu: bool = False,
            ai: str = "", quy_dinh: Sequence[str] = (), tim_tep: Callable[[str], str] = lambda chu: "", nen_biet: Sequence[str] = ()) -> Quyet:
        """Một lời gọi sắp làm đổi thứ gì ở ngoài máy: gửi, đặt, tạo, xoá. Trả `hoi` thì phải gọi `da_bam` khi người trả lời.
        `kenh`: mã của ứng dụng, để mã người bên này không lẫn với bên kia. `lich`: việc hẹn giờ, mỗi lần chạy là một lần mới. `da_duyet`: người dùng đã duyệt cho chính việc hẹn giờ này tự gửi, nên nơi chưa chọn mức cũng gửi. Ai ở Chỉ đọc hay Đề xuất thì vẫn theo mức của họ.
        `co_nguoi`: có người ngồi đó vừa nhờ, nên gửi cho người đang bị cấm thì hỏi riêng lần này thay vì chặn. `nhac`: điều nơi gọi biết thêm về người nhận, có thì luôn hỏi. `ten`: tên của nơi nhận, đã biết từ trước.
        `ai`: người nhờ. Gửi trùng thì so với cả bộ não, còn ai đã gửi gì cho ai thì chỉ kể cho chính người đó. `quy_dinh`: quy định đang dùng. `tim_tep`: tên một tệp có chữ này, trống là không tệp nào. `nen_biet`: điều Zero thấy người dùng nên biết trước khi việc này đi, có thì luôn hỏi."""
        if phu:
            return Quyet("chan", "agent phụ không được gửi hay ghi gì ra ngoài. Trả kết quả về cho phiên chính")
        if loi := phep.pham(phep.chu_trong(vao), quy_dinh):
            bam = _bam(cong_cu, vao)
            if not (co_nguoi and any(x["buoc"] == "cam" and x["bam"] == bam and x["phien"] == phien for x in self.so.dong())):
                self.so.ghi("cam", bam=bam, phien=phien)
                return Quyet("chan", "phạm quy định có khoá: " + "; ".join(loi) + ". Viết lại cho đúng quy định rồi gọi lại ngay. Chỉ khi người dùng vừa nói rõ là vẫn muốn gửi đúng như vậy lần này thì gọi lại y nguyên: thẻ sẽ hiện để chính họ bấm cho phép riêng một lần")
            nhac = "\n".join(filter(None, [nhac, *(f"LƯU Ý: Trái điều bạn đã dặn: {phep.gon(_bo_khoa(d), 160)}. Bấm là cho phép riêng lần này, quy định vẫn giữ" for d in loi[:2])]))
        cam, kin = phep.nhay_cam(phep.chu_trong(vao))
        if cam:
            return Quyet("chan", f"trong nội dung có {', '.join(cam)}. Zero không gửi thứ này cho ai. Bỏ đi rồi gọi lại, và nói với người dùng là đã bỏ")
        if kin:
            nhac = f"LƯU Ý: trong nội dung có {', '.join(kin)}. Đúng là cần gửi cho người này không" + ("\n" + nhac if nhac else "")
        if luu_y := [f"LƯU Ý: {phep.gon(x, 220)}" for x in (*phep.ngo(phep.chu_trong(vao), quy_dinh)[:2], *nen_biet)]:
            nhac = "\n".join([nhac] * bool(nhac) + luu_y)
        nhan, chua_ro = phep.nguoi_nhan(cong_cu, vao, kenh)
        cac_muc = {k: muc_cua(k) or ("toan_quyen" if da_duyet else None) for k in nhan}
        chua_ro = chua_ro and not da_duyet
        chi_doc = [nhan[k] for k, m in cac_muc.items() if m == "doc"]
        if chi_doc and co_nguoi and ung_dung != "doc":
            nhac = f"LƯU Ý: bạn đang đặt {', '.join(chi_doc)} ở Chỉ đọc. Bấm là chỉ gửi riêng lần này" + ("\n" + nhac if nhac else "")
            cac_muc = {k: "de_xuat" if m == "doc" else m for k, m in cac_muc.items()}
        elif chi_doc:
            return Quyet("chan", f"người dùng đã đặt {', '.join(chi_doc)} ở mức Chỉ đọc, nên không gửi gì cho họ. " +
                         ("Nói rõ điều đó và hỏi có gửi cho những người còn lại không" if len(nhan) > 1 else "Nói rõ điều đó, và rằng họ đổi được bằng một câu nói với bạn"))
        with self.so.khoa:
            cac = list(self.so.viec().values())
            lap = self._lap(cac, cong_cu, vao, luot, lich)
            if lap and lap.kieu == "chan":
                return lap
            cua_toi = [v for v in cac if v.get("ai", "") == ai]
            biet = {k for v in cua_toi if v["o"] == "tra" and v["nguoi_bam"] for k in v.get("nhan", ())}
            gan = [v for v in cua_toi if v["luc"] > self._truoc() and v["o"] in ("tra", "chay") and set(v.get("nhan", ())) & nhan.keys()][-3:]
            if lap and lap.ly.startswith("LƯU Ý: đã làm y hệt") and not nhan and not chua_ro and ung_dung == "toan_quyen":
                lap = None  # như đồng bộ sổ: không gửi cho ai, làm lại theo lời nhờ thì không hại gì
            k = muc.xet(ung_dung, cac_muc, biet, chua_ro=chua_ro, luon_hoi=luon_hoi)
            if k == "chan":
                return Quyet("chan", "ứng dụng này đang ở mức Chỉ đọc. Nói rõ điều đó, để sẵn nội dung cho người dùng")
            if k == "cho" and (lap or nhac or not lich and any(v["o"] == "chay" for v in gan)):  # lần trước chưa rõ đã tới nơi chưa
                k = "hoi"  # không có thẻ thì không ai thấy là vừa gửi rồi
            ds = [x for x in self.so.dong() if x["buoc"] != "nho" or x.get("ai", "") == ai]
            self.so.ghi("xin", ma=ma, bam=_bam(cong_cu, vao), phien=phien, ai=ai, luot=luot, cong_cu=cong_cu, vao=vao, nhan=list(nhan), nho=next((x["chu"] for x in reversed(ds) if x["buoc"] == "nho" and x["phien"] == phien), ""))
            if k == "cho":
                self.so.ghi("chay", ma=ma)
                return Quyet("cho")
        the = [nhac] * bool(nhac) + ["Việc này ra khỏi máy bạn và không rút lại được."] + ([lap.ly] if lap else [])
        the += ["LƯU Ý: Zero chưa rõ việc này tới tay ai. Xem kỹ trước khi bấm"] if chua_ro else []
        the += [f"{_goi(nhan[k], (ten or {}).get(k))}: {'có tên trong thứ vừa tra' if (d := self._tu_dau(k, nhan[k], ds, tim_tep, biet)).startswith(('KHÔNG', 'Zero KHÔNG')) and (ten or {}).get(k) else d}" for k in sorted(nhan)[:6] if nhan[k] != "?"]
        the += [_ke_gan(v) for v in gan] if not lap else []
        chat = [phep.gon(_bo_khoa(d), 160) for q in quy_dinh for d in phep.tuyet_doi(q)]
        ngo = [d for d in "\n".join(the).split("\n") if d.startswith("LƯU Ý") or "KHÔNG THẤY" in d]
        the.insert(0, f"Nên xem kỹ trước khi bấm: có {len(ngo)} điều cần để ý." if ngo else "Nên gửi: đã biết rõ nơi nhận, chưa gửi lần nào giống vậy, không trái điều bạn đã dặn." if nhan else "Nên xem lại nội dung rồi bấm.")
        return Quyet("hoi", "\n".join(the + (["Quy định tuyệt đối của bạn: " + " / ".join(chat[:4])] if chat else [])))

    def da_bam(self, ma: str, dong_y: bool, vao: dict | None = None) -> Quyet:
        """Người vừa trả lời thẻ. Hai thẻ y hệt cùng chờ thì chỉ thẻ bấm trước được chạy. `vao`: người đã sửa lời ngay trên thẻ thì đây là bản họ duyệt."""
        with self.so.khoa:
            cac = self.so.viec()
            v = cac.get(ma)
            if not v or v["o"] != "xin":
                return Quyet("chan", "thẻ này đã được trả lời rồi, hoặc không còn trong sổ")
            if not dong_y:
                self.so.ghi("khong", ma=ma)
                return Quyet("chan", "người dùng không đồng ý. Dừng, không tìm đường khác")
            vao = v["vao"] if vao is None else vao
            bam = _bam(v["cong_cu"], vao)
            if any(x["bam"] == bam and x["chay_thu"] > v["xin_thu"] and x["o"] in ("chay", "tra") for x in cac.values()):
                self.so.ghi("khong", ma=ma)
                return Quyet("chan", "việc y hệt vừa được làm ở một thẻ khác rồi")
            self.so.ghi("chay", ma=ma, vao=vao, bam=bam, nguoi_bam=True)
            return Quyet("cho")

    def ket_qua(self, ma: str, chu: str, loi: bool = False) -> None:
        self.so.ghi("loi" if loi else "tra", ma=ma, chu=chu[:1500])

    def vua_doc(self, phien: str, chu: str) -> None:
        """Kết quả của một công cụ chỉ đọc: nhớ các địa chỉ có trong đó, để thẻ gửi nói được địa chỉ ở đâu ra."""
        if e := sorted(phep.dia_chi(chu))[:200]:
            self.so.ghi("thay", phien=phien, dia_chi=e)

    def _truoc(self) -> str:
        return f"{dt.datetime.now() - dt.timedelta(days=NGAY_TRUNG):{LUC}}"

    def _lap(self, cac: list[dict], cong_cu: str, vao: dict, luot: str, lich: bool) -> Quyet | None:
        """Lệnh y hệt đã chạy trong hai ngày qua. Model tự lặp trong cùng một lượt thì chặn. Người nhờ lại ở câu sau thì để người quyết."""
        bam, tu = _bam(cong_cu, vao), self._truoc()
        cu = [v for v in cac if v["bam"] == bam and v["luc"] > tu and v["o"] in ("tra", "chay")]
        if any(v.get("luot") == luot for v in cu):
            return Quyet("chan", "đã chạy y hệt lệnh này trong lượt này rồi. Đừng gọi lại. Kết quả lần đầu chưa rõ thì nói là chưa rõ, và chỉ cách kiểm")
        if not cu or lich:
            return None
        luc = f"{dt.datetime.strptime(cu[-1]['luc'], LUC):%H:%M ngày %d/%m}"
        return Quyet("hoi", f"LƯU Ý: đã làm y hệt việc này lúc {luc} rồi. Bấm là làm thêm một lần nữa" if cu[-1]["o"] == "tra" else
                     f"LƯU Ý: lúc {luc} đã làm y hệt việc này mà không rõ xong chưa. Xem lại trong ứng dụng trước khi bấm, kẻo thành hai lần")

    def _tu_dau(self, k: str, e: str, ds: list[dict], tim_tep: Callable[[str], str], biet: set[str]) -> str:
        """Nơi nhận này lấy ở đâu ra, để người bấm khỏi phải tự nhớ."""
        if k in biet:
            return "bạn đã từng gửi"
        e = e.lower()
        if tep := tim_tep(e):
            return f"có trong {tep}"
        if any(x["buoc"] == "nho" and e in x["chu"].lower() for x in ds):
            return "bạn đã nhắn"
        if any(x["buoc"] == "thay" and e in x["dia_chi"] for x in ds):
            return "nằm trong thư hoặc ứng dụng vừa đọc"
        if "@" not in e and not re.search(r"\d{8}", e) and k.split(":")[0] not in ("email", "dt"):
            return "Zero KHÔNG THẤY đây là ai. Tìm tên trước khi bấm"
        return "KHÔNG THẤY trong tài liệu, thư hay lời bạn. Kiểm kỹ trước khi bấm"

    # ---------- một lượt ----------
    def mo_luot(self, phien: str, nho: str, quy_dinh: Sequence[str] = (), ai: str = "") -> str:
        """Người dùng vừa nhờ. Ghi sổ, trả về điều trợ lý cần biết trước khi làm. Trống là không có gì."""
        ds, nay = self.so.dong(), dt.datetime.now()
        self.so.ghi("nho", phien=phien, ai=ai, chu=nho[:3000])
        gan = [v["luc"] > self._truoc() for v in self.so.viec().values() if v.get("ai", "") == ai and v["o"] in ("tra", "chay")]
        ra = ["Sổ việc đã gửi ra ngoài trong hai ngày qua, máy ghi. Còn nữa thì tra bằng `xem_so`:\n" + "\n".join("- " + phep.gon(x, 320) for x in self.so.ke_viec(ai=ai, da_di=True)[-min(sum(gan), 5):])] if any(gan) else []
        soat, con = self._soat(quy_dinh, ds, nay)
        ra += [soat] if soat else []
        if can := self._bao_tri(quy_dinh, ds, nay, con):
            ra.append("Đến lúc bảo trì. Cuối câu trả lời này, nhắc một câu và hỏi có làm không, đừng tự làm:\n" + "\n".join("- " + x for x in can))
        return "\n\n".join(ra)

    def dong_luot(self, phien: str, tra_loi: str) -> None:
        self.so.ghi("het", phien=phien, chu=tra_loi[:1500])

    # ---------- soát mỗi ngày, bảo trì mỗi tuần ----------
    def _soat(self, quy_dinh: Sequence[str], ds: list[dict], nay: dt.datetime) -> tuple[str, list[str]]:
        """Người dùng nghe mỗi chuyện một lần. Trợ lý thì đầu mỗi ngày đều được nhắc, tới khi chuyện đó được xử lý. Trả thêm các chuyện đã báo từ trước mà còn đó."""
        if any(x["buoc"] == "soat" and x["luc"][:10] == f"{nay:%Y-%m-%d}" for x in ds):
            return "", []
        co = [d for q in quy_dinh for d in phep.qua_han(q, nay.date())]
        if not co:
            return "", []
        da = {y for x in ds if x["buoc"] == "soat" for y in x["y"]}
        moi = [x for x in co if x not in da]
        self.so.ghi("soat", y=moi)
        ra = "Quy định đã qua ngày ghi trong đó, đừng hứa với ai theo điều này:\n" + "\n".join("- " + x for x in co[:12])
        if moi:
            ra += "\nNgười dùng chưa biết: " + "; ".join(moi[:5]) + ". Cuối câu trả lời, báo họ một câu và hỏi muốn bỏ, gia hạn, hay sửa. Đừng tự sửa."
        return ra, [x for x in co if x in da]

    def _bao_tri(self, quy_dinh: Sequence[str], ds: list[dict], nay: dt.datetime, con: list[str]) -> list[str]:
        """Mỗi tuần nhắc nhiều nhất một lần, chỉ khi có gì đáng làm."""
        if any(x["buoc"] == "nhac-bao-tri" and x["luc"] > f"{nay - dt.timedelta(days=7):{LUC}}" for x in ds):
            return []
        ra = ["quy định đã quá hạn mà chưa xử lý: " + x for x in con] + ([f"đã có {len(quy_dinh)} quy định, nên gộp bớt"] if len(quy_dinh) > NHIEU_QUY_DINH else [])
        if ra:
            self.so.ghi("nhac-bao-tri")
        return ra[:8]


def _goi(hien: str, ten: str | None) -> str:
    return f"{ten} ({hien})" if ten and ten != hien else hien


def _tua(vao: dict) -> str:
    """Tiêu đề, không có thì đoạn đầu của lời gửi."""
    chu = {k.lower(): x for k, x in vao.items() if isinstance(x, str) and k.lower() in phep.NOI_DUNG}
    return phep.gon(next((chu[k] for k in ("subject", "title", "body", "message", "text", "content") if chu.get(k)), ""), 90)


def _ke_gan(v: dict) -> str:
    """Một việc gần đây với cùng người nhận, kể cho người sắp bấm thẻ."""
    luc = f"{dt.datetime.strptime(v['luc'], LUC):%H:%M ngày %d/%m}"
    return f"LƯU Ý: lúc {luc} " + ("đã gửi tới địa chỉ này" if v["o"] == "tra" else "có gửi tới địa chỉ này mà không rõ đã tới nơi chưa") + (f", nói về \"{t}\"" if (t := _tua(v["vao"])) else "")


def _bam(cong_cu: str, vao: dict) -> str:
    return hashlib.sha256(json.dumps([cong_cu, vao], sort_keys=True).encode()).hexdigest()


_dang_mo: dict[Path, Canh] = {}
_khoa_mo = threading.Lock()


def cua(nha: Path) -> Canh:
    """Mỗi bộ não một phần canh cho cả tiến trình, vì sổ được giữ bằng khoá trong bộ nhớ."""
    with _khoa_mo:
        return _dang_mo.setdefault(nha.resolve(), Canh(nha))


def _bo_khoa(d: str) -> str:
    """Quy định như người dùng viết, bỏ phần dành cho máy."""
    return re.sub(r"\[kh.{1,3}:.*?\]", "", d).strip()
