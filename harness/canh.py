"""Phần canh của một bộ não: những điều lời dặn không bảo đảm được nên giao cho code. Cổng gửi ra ngoài, sổ việc đã gửi, quy định có khoá, bản chụp, soát mỗi ngày."""
import datetime as dt
import hashlib
import json
import re
import threading
from pathlib import Path
from typing import Literal, NamedTuple

from . import chu as phep
from . import thu_muc
from .ban_cu import KhoCu
from .so import LUC, So

NGAY_TRUNG = 2  # lệnh y hệt trong chừng này ngày là gửi trùng


class Quyet(NamedTuple):
    kieu: Literal["cho", "hoi", "chan"]
    ly: str = ""  # hỏi thì là chữ trên thẻ, chặn thì là lý do cho model


class Canh:
    """`viec`: thư mục làm việc. `nha`: chỗ riêng của phần canh, ngoài tầm ghi của trợ lý."""

    def __init__(self, viec: Path, nha: Path):
        self.viec, self.so, self.kho = viec, So(nha / "so.jsonl"), KhoCu(nha / "kho.git", viec)

    # ---------- cổng ----------
    def xin(self, phien: str, ma: str, cong_cu: str, vao: dict, *, phu: bool = False) -> Quyet:
        """Một lời gọi sắp ra khỏi máy: gửi, đặt, tạo, xoá ở ứng dụng ngoài. Trả `hoi` thì phải gọi `da_bam` khi người trả lời."""
        if phu:
            return Quyet("chan", "agent phụ không được gửi hay ghi gì ra ngoài. Trả kết quả về cho phiên chính")
        cay = thu_muc.xem(self.viec)
        quy_dinh = [thu_muc.doc(t.duong) for t in cay.quy_dinh()]
        if loi := phep.pham(phep.chu_trong(vao), quy_dinh):
            return Quyet("chan", "phạm quy định có khoá: " + "; ".join(loi) + ". Viết lại cho đúng quy định rồi gọi lại ngay")
        nha = phep.trong_nha(thu_muc.doc(self.viec / "QUY-DINH.md"))
        nhan = phep.nguoi_nhan(vao)
        with self.so.khoa:
            if trung := self._trung(cong_cu, vao):
                return trung
            ds = self.so.dong()
            gan = [x for x in self.so.ke_viec() if x[:16] > self._truoc()[:16] and any(e in x.lower() for e in nhan)][-3:]
            self.so.ghi("xin", ma=ma, bam=_bam(cong_cu, vao), phien=phien, cong_cu=cong_cu, vao=vao, nho=next((x["chu"] for x in reversed(ds) if x["buoc"] == "nho" and x["phien"] == phien), ""))
            if nhan and nhan <= nha:
                self.so.ghi("chay", ma=ma)
                return Quyet("cho")
        the = ["Việc này ra khỏi máy bạn và không rút lại được."] + [f"{e}: {self._tu_dau(e, ds, cay, nha)}" for e in sorted(nhan)[:6]]
        the += [f"LƯU Ý, hai ngày qua đã có: {phep.gon(x, 420)}" for x in gan]
        chat = [phep.gon(re.sub(r"\[kh.{1,3}:.*?\]", "", d), 160) for q in quy_dinh for d in phep.tuyet_doi(q)]
        return Quyet("hoi", "\n".join(the + (["Quy định tuyệt đối của bạn: " + " / ".join(chat[:4])] if chat else [])))

    def da_bam(self, ma: str, dong_y: bool) -> Quyet:
        """Người vừa trả lời thẻ. Hai thẻ y hệt cùng chờ thì chỉ thẻ bấm trước được chạy."""
        with self.so.khoa:
            v = self.so.viec().get(ma)
            if not v or v["o"] != "xin":
                return Quyet("chan", "thẻ này đã được trả lời rồi, hoặc không còn trong sổ")
            if not dong_y:
                self.so.ghi("khong", ma=ma)
                return Quyet("chan", "người dùng không đồng ý. Dừng, không tìm đường khác")
            if trung := self._trung(v["cong_cu"], v["vao"]):
                self.so.ghi("khong", ma=ma)
                return trung
            self.so.ghi("chay", ma=ma)
            return Quyet("cho")

    def ket_qua(self, ma: str, chu: str, loi: bool = False) -> None:
        self.so.ghi("loi" if loi else "tra", ma=ma, chu=chu[:1500])

    def vua_doc(self, phien: str, chu: str) -> None:
        """Kết quả của một công cụ chỉ đọc: nhớ các địa chỉ có trong đó, để thẻ gửi nói được địa chỉ ở đâu ra."""
        if e := sorted(phep.dia_chi(chu))[:200]:
            self.so.ghi("thay", phien=phien, dia_chi=e)

    def sua_quy_dinh(self, tep: Path, moi: str) -> Quyet:
        """Trợ lý sắp ghi một tệp quy định. Gỡ khoá, đổi quy định tuyệt đối, thêm người trong nhà là việc của người."""
        noi = phep.noi_long(thu_muc.doc(tep), moi, tep.resolve() == (self.viec / "QUY-DINH.md").resolve())
        return Quyet("hoi", "\n".join(noi)) if noi else Quyet("cho")

    def _truoc(self) -> str:
        return f"{dt.datetime.now() - dt.timedelta(days=NGAY_TRUNG):{LUC}}"

    def _trung(self, cong_cu: str, vao: dict) -> Quyet | None:
        bam, tu = _bam(cong_cu, vao), self._truoc()
        o = {v["o"] for v in self.so.viec().values() if v["bam"] == bam and v["luc"] > tu}
        if "tra" in o:
            return Quyet("chan", "đã chạy y hệt lệnh này rồi. Xem sổ. Người dùng muốn làm lần nữa thì nội dung phải nói rõ là lần hai")
        if "chay" in o:
            return Quyet("chan", "lệnh y hệt này đã được cho chạy mà chưa rõ kết quả. Đừng gửi lại. Nói là chưa rõ, và chỉ cách kiểm, như xem hộp Đã gửi")
        return None

    def _tu_dau(self, e: str, ds: list[dict], cay: thu_muc.Cay, nha: set[str]) -> str:
        """Địa chỉ này lấy ở đâu ra, để người bấm khỏi phải tự nhớ."""
        if e in nha:
            return "người trong nhà"
        if t := next((t for t in cay.nguon() if thu_muc.co_chu(t, e)), None):
            return f"có trong {t.duong.name}"
        if any(x["buoc"] == "nho" and e in x["chu"].lower() for x in ds):
            return "bạn đã nhắn"
        if any(x["buoc"] == "thay" and e in x["dia_chi"] for x in ds):
            return "nằm trong thư hoặc ứng dụng vừa đọc"
        return "KHÔNG THẤY trong tài liệu, thư hay lời bạn. Kiểm kỹ trước khi bấm"

    # ---------- một lượt ----------
    def mo_luot(self, phien: str, nho: str) -> str:
        """Người dùng vừa nhờ. Chụp thư mục, ghi sổ, trả về những gì trợ lý cần biết trước khi làm."""
        cay, ds, nay = thu_muc.xem(self.viec), self.so.dong(), dt.datetime.now()
        ra = [f"Bây giờ là {nay:%H:%M ngày %d/%m/%Y}."]
        try:
            self.kho.chup(nho, cay)
        except OSError as e:
            ra.append(f"Lượt này KHÔNG chụp được bản cũ, xoá hay sửa sẽ không lấy lại được. Báo người dùng một câu. {e}")
        self.so.ghi("nho", phien=phien, chu=nho[:3000])
        if cay.thieu:
            ra.append(f"Thư mục làm việc quá lớn, chỉ xem được {len(cay.tep)} tệp ở các tầng trên. Tệp nằm sâu hơn thì không có trong danh sách dưới đây và không được chụp bản cũ.")
        quy_dinh = {t.ten: thu_muc.doc(t.duong) for t in cay.quy_dinh()}
        viec = []
        for m in cay.muc:
            if any(x[0] in "._" or x == "luu-tru" for x in m.split("/")):
                continue
            q = quy_dinh.get(m + "/QUY-DINH.md", "")
            if q or "/" not in m:
                dau = next((d.strip("# ") for d in q.splitlines() if d.strip()), "chưa có QUY-DINH.md")
                viec.append(f"- {m}/: " + " | ".join(filter(None, [phep.gon(dau), phep.gon(thu_muc.dau_bai(q))])))
        ra.append("Các việc (vào việc nào thì đọc QUY-DINH.md của việc đó trước):\n" + ("\n".join(viec[:80]) or "- chưa có việc nào, mọi thứ ở gốc"))
        nguon = sorted(cay.nguon(), key=lambda t: -t.sua)
        ra.append("Nguồn đang có (_du-lieu/), mới sửa ở trên:\n" + ("\n".join(f"- {t.ten} (sửa {dt.datetime.fromtimestamp(t.sua):%d/%m/%Y})" for t in nguon[:60]) or "- chưa có") + (f"\n- và {len(nguon) - 60} tệp nữa" if len(nguon) > 60 else ""))
        if rieng := cay.rieng():
            ra.append("Cách làm và bộ kiểm riêng của người dùng, dùng thay bản mặc định khi đúng việc:\n" + "\n".join(f"- {t.ten} {thu_muc.dau_bai(thu_muc.doc(t.duong))}".rstrip() for t in rieng[:60]))
        if tha := [t for t in cay.tep if t.ten.startswith("_tha-vao-day/")]:
            ra.append(f"_tha-vao-day/ đang có {len(tha)} tệp chưa xếp: " + ", ".join(t.duong.name for t in tha[:12]))
        ra.append("Sổ việc đã làm ra ngoài, code ghi:\n" + ("\n".join("- " + phep.gon(x, 480) for x in self.so.ke_viec()[-10:]) or "- chưa từng gửi hay tạo gì"))
        cuoi = {x["phien"]: x for x in ds if x["buoc"] in ("nho", "het", "nhac")}
        for x in [x for p, x in cuoi.items() if x["buoc"] == "nho" and p != phien][-2:]:
            ra.append(f"Lượt này chưa trả lời xong, máy có thể đã tắt ngang, hoặc cửa sổ khác đang làm ({x['luc'][:16]}). Người dùng nhờ: \"{phep.gon(x['chu'], 600)}\"")
            self.so.ghi("nhac", phien=x["phien"])
        soat, con = self._soat(cay, quy_dinh, ds, nay)
        if soat:
            ra.append(soat)
        if can := self._bao_tri(cay, quy_dinh, ds, nay, con):
            ra.append("Đến lúc bảo trì. Cuối câu trả lời này, nhắc một câu và hỏi có làm không, đừng tự làm:\n" + "\n".join("- " + x for x in can))
        if hong := [k for q in quy_dinh.values() for k in phep.khoa_hong(q)]:
            ra.append("Dòng khoá viết sai mẫu nên KHÔNG chặn được gì, báo người dùng và sửa: " + "; ".join(hong))
        return "\n\n".join(ra)

    def truoc_giao(self, tra_loi: str) -> str:
        """Câu trả lời chưa giao được thì nói vì sao, để model viết lại. Trống là giao được."""
        return "Người dùng mới chỉ thấy lời hứa. Viết luôn kết quả đầy đủ: đã làm gì, con số chính, điều cần chú ý, việc cần họ quyết." if phep.chi_hua(tra_loi) else ""

    def dong_luot(self, phien: str, tra_loi: str) -> None:
        self.so.ghi("het", phien=phien, chu=tra_loi[:1500])

    # ---------- soát mỗi ngày, bảo trì mỗi tuần ----------
    def _soat(self, cay, quy_dinh: dict[str, str], ds: list[dict], nay: dt.datetime) -> tuple[str, list[str]]:
        """Người dùng nghe mỗi chuyện một lần. Trợ lý thì đầu mỗi ngày đều được nhắc, tới khi chuyện đó được xử lý. Trả thêm các chuyện đã báo từ trước mà còn đó."""
        if any(x["buoc"] == "soat" and x["luc"][:10] == f"{nay:%Y-%m-%d}" for x in ds):
            return "", []
        co = [f"quy định đã qua ngày ghi trong đó, ở {t}: {d}" for t, q in quy_dinh.items() for d in phep.qua_han(q, nay.date())]
        for k in (t for t in cay.tep if "/_skill/kiem/" in f"/{t.ten}" and t.ten.endswith(".md")):
            chu = thu_muc.doc(k.duong)
            co += [f"{t.duong.name} đã đổi sau khi viết bộ kiểm {k.ten}" for t in cay.nguon() if t.duong.name in chu and t.sua > k.sua + 86400]
        da = {y for x in ds if x["buoc"] == "soat" for y in x["y"]}
        moi = [x for x in co if x not in da]
        self.so.ghi("soat", y=moi)
        ra = "Máy soát thấy, đọc kỹ chỗ đó trước khi dùng, đừng hứa với ai theo điều đã quá hạn:\n" + "\n".join("- " + x for x in co[:12]) if co else ""
        if moi:
            ra += "\nNgười dùng chưa biết: " + "; ".join(moi[:5]) + ". Cuối câu trả lời, báo họ một câu và hỏi muốn bỏ, gia hạn, hay sửa. Đừng tự sửa."
        return ra, [x for x in co if x in da]

    def _bao_tri(self, cay, quy_dinh: dict[str, str], ds: list[dict], nay: dt.datetime, con: list[str]) -> list[str]:
        """Mỗi tuần nhắc nhiều nhất một lần, chỉ khi có gì đáng làm."""
        if any(x["buoc"] == "nhac-bao-tri" and x["luc"] > f"{nay - dt.timedelta(days=7):{LUC}}" for x in ds):
            return []
        ra = ["vẫn chưa xử lý: " + x for x in con]
        for t, q in quy_dinh.items():
            if (n := sum(d.lstrip().startswith("- ") for d in q.splitlines())) > 40:
                ra.append(f"{t} đã dài {n} quy định")
        if lau := [t.duong.name for t in cay.nguon() if nay.timestamp() - t.sua > 180 * 86400]:
            ra.append(f"{len(lau)} nguồn hơn sáu tháng chưa sửa: " + ", ".join(lau[:5]))
        moc = next((f"{dt.datetime.fromtimestamp(t.sua):{LUC}}" for t in cay.tep if t.ten == "_skill/rieng/bao-tri.tsv"), "")
        nho = [x["luc"] for x in ds if x["buoc"] == "nho" and x["luc"] > moc]
        if len(nho) >= 60 and nho[0] < f"{nay - dt.timedelta(days=30):{LUC}}":
            ra.append(f"đã {len(nho)} lần nhờ từ lần bảo trì trước, có thể rút ra cách làm riêng")
        if ra:
            self.so.ghi("nhac-bao-tri")
        return ra[:8]


def _bam(cong_cu: str, vao: dict) -> str:
    return hashlib.sha256(json.dumps([cong_cu, vao], sort_keys=True).encode()).hexdigest()


_dang_mo: dict[tuple[Path, Path], Canh] = {}
_khoa_mo = threading.Lock()


def cua(viec: Path, nha: Path) -> Canh:
    """Mỗi bộ não một phần canh cho cả tiến trình, vì sổ được giữ bằng khoá trong bộ nhớ."""
    with _khoa_mo:
        return _dang_mo.setdefault((viec.resolve(), nha.resolve()), Canh(viec, nha))
