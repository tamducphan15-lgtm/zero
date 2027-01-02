"""Chủ nhà: báo sáu sự kiện của một lượt cho lớp canh trong thư mục trợ lý (`canh-giu/canh.py`), đúng dạng Claude Code báo, và nghe nó trả lời.

Lớp canh giữ sổ, khoá quy định, chống gửi trùng, bản chụp. Ở đây chỉ thêm ba mức quyền của Zero, xét trước: bên nào chặt hơn thì thắng. Lớp canh hỏng hay quá giờ thì chặn mọi việc gửi ra ngoài."""

import contextlib
import json
import re
import subprocess
import sys
import threading
from collections.abc import Callable
from pathlib import Path

from . import cong, giu_nha, kho_git, may, phep, suc_canh
from .cong import TEN_MUC, Muc, Quyet  # noqa: F401  nơi khác vẫn gọi qua tệp này
from .loi import Loi

CHO = 60  # giây: lần chụp đầu của một thư mục vài nghìn tệp mất chừng mười giây

KHOA = re.compile(r"\s*\[kh(?:oá|óa):[^\]]*\]", re.I)  # phần khoá trong một dòng quy định, máy đọc chứ người không cần đọc
KHACH = "mcp__khach__send_message"  # tên việc trong sổ của mọi tin trả lời khách
SO_HONG = "sổ đã gửi đang hỏng hoặc đang bị chương trình khác giữ"
KHONG_DAP = "chương trình canh không trả lời"


class _Hong(Exception):
    """Chương trình canh không làm được một lời gọi: `ly` là lời thường, `chi_tiet` cho nhật ký."""

    def __init__(self, ly: str, chi_tiet: str):
        super().__init__(ly)
        self.ly, self.chi_tiet = ly, chi_tiet


_DA_CO = re.compile(
    r"LƯU Ý, hai ngày qua đã có: (\d{4})-(\d\d)-(\d\d) (\d\d:\d\d) \| [^|]*\| (.*?) \| (CHƯA CHẠY|KHÔNG RÕ|BÁO LỖI|máy chủ trả lời)", re.S
)


def _de_doc(dong: str) -> str:
    """Dòng "hai ngày qua đã có" lấy nguyên từ sổ, toàn chữ máy: kể lại bằng một câu người đọc được."""
    if not (m := _DA_CO.match(dong)):
        return dong
    de = re.search(r"(?:subject|title|tieu_de): ([^;]+)", m[5]) or re.search(r"(?:body|text|message|content|noi_dung): ([^;]+)", m[5])
    sao = {"CHƯA CHẠY": "còn đang chờ bấm", "KHÔNG RÕ": "chưa rõ đã đi chưa", "BÁO LỖI": "bị lỗi, chưa đi"}.get(m[6], "đã đi")
    return (
        f"LƯU Ý: hai ngày qua đã có việc gửi cho nơi này{f', “{phep.gon(de[1], 80)}”' if de else ''}, lúc {m[4]} ngày {m[3]}/{m[2]}, {sao}"
    )


class ChuNha:
    def __init__(self, nha: Path):
        self.nha = nha
        self._da_mo: set[str] = set()  # các cuộc đã báo mở phiên từ lúc Zero chạy
        self._cho: dict[str, dict] = {}  # việc đã hỏi cổng mà chưa có kết quả: phần chung của sự kiện, theo mã

    def bao(self, su_kien: str, phien: str, **kem) -> str:
        """Báo một sự kiện, trả về nguyên chữ lớp canh in ra. Hỏng ở lúc nào thì người dùng cũng được báo."""
        try:
            return self._chay(su_kien, phien, **kem)
        except _Hong as e:
            suc_canh.ghi_hong(self.nha, su_kien, e.ly, e.chi_tiet, phien)
            raise Loi("Lớp canh của Zero đang hỏng.", "Mở lại Zero để nó tự sửa.", 503) from e

    def _chay(self, su_kien: str, phien: str, **kem) -> str:
        so = self.nha / "canh-giu" / "so.jsonl"
        truoc = so.stat().st_size if so.is_file() else 0
        d = {"hook_event_name": su_kien, "session_id": phien, "cwd": str(self.nha / "cong-viec"), **{k: v for k, v in kem.items() if v}}
        try:
            r = subprocess.run(
                [sys.executable, "-B", str(self.nha / "canh-giu" / "canh.py")],
                input=json.dumps(d, ensure_ascii=False).encode("utf-8", "replace"),
                capture_output=True,
                timeout=CHO,
                env=kho_git.bien_sach(),
                creationflags=may.AN,
            )
        except (OSError, subprocess.TimeoutExpired) as e:
            raise _Hong(
                "chương trình canh trả lời quá lâu, máy có thể đang bận"
                if isinstance(e, subprocess.TimeoutExpired)
                else suc_canh.ly_do(repr(e)),
                repr(e)[:500],
            ) from e
        if r.returncode:
            loi = r.stderr.decode("utf-8", "replace")[-2000:]
            raise _Hong(suc_canh.ly_do(loi), loi)
        ra = r.stdout.decode("utf-8", "replace").strip()
        # Tệp canh rỗng cũng tắt êm. Mở phiên thì luôn kể giờ, câu nhờ và câu trả lời thì luôn vào sổ
        if (
            su_kien == "SessionStart"
            and "Bây giờ là" not in ra
            or su_kien in ("UserPromptSubmit", "Stop")
            and not ra
            and (not so.is_file() or so.stat().st_size == truoc)
        ):
            raise _Hong(KHONG_DAP, ra[:300] or "(trống)")
        return ra

    def _bao_sau(self, su_kien: str, phien: str, **kem) -> None:
        """Việc đã xảy ra rồi: lớp canh hỏng thì vào nhật ký (ở `bao`), không ném lỗi. Ném thì model tưởng việc chưa làm và làm lại."""
        with contextlib.suppress(Loi):
            self.bao(su_kien, phien, **kem)

    # ---------- cổng ----------
    def _hoi_cong(self, ma: str, chung: dict, vao: dict) -> Quyet:
        try:
            giu_nha.can_nguyen(self.nha)
        except Loi as e:
            suc_canh.ghi_hong(self.nha, "soát sổ", SO_HONG, e.loi, chung["phien"])
            return Quyet("chan", suc_canh.cau_hong(self.nha))
        try:
            ra = self.bao("PreToolUse", **chung, tool_use_id=ma, tool_input=vao)
        except Loi:
            return Quyet("chan", suc_canh.cau_hong(self.nha))
        try:
            tra = json.loads(ra)["hookSpecificOutput"]
            q = Quyet({"allow": "cho", "deny": "chan", "ask": "hoi"}[tra["permissionDecision"]], tra.get("permissionDecisionReason", ""))
            suc_canh.ghi_tot(self.nha)
            return q
        except (ValueError, KeyError, TypeError):  # tệp canh rỗng hay lạ. Chỉ công cụ mở trang web thì lớp canh im thật, để nơi gọi tự hỏi
            if not ra and re.search(r"fetch|url|web|brows", chung["tool_name"].split("__")[-1].lower()):
                return Quyet("hoi")
            suc_canh.ghi_hong(self.nha, "PreToolUse", KHONG_DAP, ra[:300] or "(trống)", chung["phien"])
            return Quyet("chan", suc_canh.cau_hong(self.nha))

    def tu_kiem(self) -> str:
        """Chạy thử lớp canh: mở phiên, rồi hỏi cổng một câu mà nó luôn cho qua. Không ghi sổ, không báo ai. Trả về lý do hỏng, trống là chạy tốt."""
        try:
            giu_nha.can_nguyen(self.nha)
            self._chay("SessionStart", "", ke_lai=True)
            return "" if '"allow"' in self._chay("PreToolUse", "", tool_name="mcp__zero__read", tool_use_id="tu-kiem") else KHONG_DAP
        except _Hong as e:
            return e.ly
        except Loi:
            return SO_HONG

    def xin(
        self,
        phien: str,
        luot: str,
        ma: str,
        cong_cu: str,
        vao: dict,
        *,
        kenh: str,
        ung_dung: Muc = "de_xuat",
        muc_cua: Callable[[str], Muc | None] = lambda k: None,
        luon_hoi: bool = False,
        nhac: str = "",
        phu: str = "",
        ai: str = "",
        lan: str = "",
        nen_biet=(),
        tu_y: bool = False,
    ) -> Quyet:
        """Một việc sắp ra khỏi máy. `phu`: mã của phần việc giao riêng, `lan`: mã lần chạy của việc hẹn giờ. `tu_y`: người dùng chưa nhờ gửi."""
        v = cong.xem(cong_cu, vao, kenh, ung_dung, muc_cua, luon_hoi, nhac, nen_biet, tu_y)
        if q := cong.truoc_canh(v):
            return q
        chung = {
            "phien": phien,
            "tool_name": cong_cu,
            "agent_id": phu,
            "ai": ai,
            "lan_chay": lan,
            "doi": True,
            "nhan": [x for x in v.nhan.values() if x != "?"],
            "tin": v.tin_het,
        }
        q = self._hoi_cong(ma, chung, vao)
        if q.kieu != "chan":
            self._cho[ma] = {**chung, "vao": vao}
        return cong.sau_canh(v, q, _de_doc)

    def sua_quy_dinh(self, phien: str, cong_cu: str, vao: dict) -> Quyet:
        """Sắp ghi một tệp QUY-DINH.md. Lớp canh chỉ nói khi lần sửa nới điều đang giữ chặt, im là được ghi."""
        try:
            ra = self.bao("PreToolUse", phien, tool_name=cong_cu, tool_use_id="quy-dinh", tool_input=vao)
        except Loi:
            return Quyet("chan", suc_canh.cau_hong(self.nha))
        if not ra:  # im là được, nhưng tệp canh rỗng cũng im: hỏi thêm một câu mà nó luôn trả lời
            return self._hoi_cong("quy-dinh", {"phien": phien, "tool_name": "mcp__zero__read"}, {})
        try:
            tra = json.loads(ra)["hookSpecificOutput"]
            return Quyet("hoi" if tra["permissionDecision"] == "ask" else "chan", tra.get("permissionDecisionReason", ""))
        except (ValueError, KeyError, TypeError):
            return Quyet("chan", suc_canh.cau_hong(self.nha))

    def da_bam(self, ma: str, dong_y: bool, vao: dict | None = None) -> Quyet:
        """Người vừa trả lời thẻ. Bấm Có thì qua cổng lần nữa, với đúng bản sắp gửi: hai thẻ y hệt chỉ một thẻ được chạy, và sổ biết việc này đã bắt đầu. `vao`: người đã sửa lời ngay trên thẻ."""
        cu = self._cho.get(ma)
        if not dong_y:
            self.tu_choi(ma, cu["phien"] if cu else "")
            return Quyet("chan", "người dùng không đồng ý. Dừng, không tìm đường khác")
        if not cu:
            return Quyet("chan", "thẻ này đã được trả lời rồi, hoặc không còn trong sổ")
        chung = {k: v for k, v in cu.items() if k != "vao"}
        if (q := self._hoi_cong(ma, {**chung, "da_bam": True}, vao := cu["vao"] if vao is None else vao)).kieu != "cho":
            return Quyet("chan", q.ly or suc_canh.cau_hong(self.nha))
        self._cho[ma] = {**chung, "vao": vao}
        giu_nha.chep(self.nha, chi_so=True)  # sổ mất đúng lúc thư đang đi thì vẫn biết là đã xin gửi
        return q

    def gui_khach(self, ma: str, phien: str, vao: dict, ai: str) -> None:
        """Nhân viên đã đọc câu trả lời khách và bấm Gửi: qua cổng đúng một lần, không hỏi lại. Không qua thì ném lỗi. `ma` là mã của lần bấm này, cũng là `lan_chay`: hai câu "Dạ vâng ạ" cho cùng một khách là hai lần gửi, không phải gửi trùng."""
        chung = {"phien": phien, "tool_name": KHACH, "ai": ai, "lan_chay": ma}
        q = self._hoi_cong(ma, {**chung, "da_bam": True}, vao)
        if q.kieu == "cho":
            self._cho[ma] = {**chung, "vao": vao}
        elif m := re.match(r"phạm quy định có khoá: (.+)\. Viết lại cho đúng quy định", q.ly, re.S):
            raise Loi(
                f"Chưa gửi, câu này phạm quy định: {KHOA.sub('', m[1]).rstrip('.')}.",
                "Sửa câu rồi bấm Gửi lại. Muốn đổi quy định thì người quản lý sửa ở trang Quy định.",
                409,
            )
        else:
            raise Loi("Chưa gửi được vì phần giữ an toàn của Zero đang hỏng.", "Mở lại Zero để nó tự sửa, rồi bấm Gửi lại.", 503)

    def tu_choi(self, ma: str, phien: str) -> None:
        self._cho.pop(ma, None)
        self._bao_sau("PostToolUseFailure", phien, tool_name="mcp__zero__send", tool_use_id=ma, error="người dùng bấm Không", tu_choi=True)

    def ket_qua(self, ma: str, chu: str, loi: bool = False) -> None:
        cu = self._cho.pop(ma, None)
        if cu:
            self._bao_sau(
                "PostToolUseFailure" if loi else "PostToolUse",
                cu["phien"],
                tool_name=cu["tool_name"],
                tool_use_id=ma,
                tool_input=cu["vao"],
                doi=True,
                **{"error" if loi else "tool_response": chu or "(trống)"},
            )
            giu_nha.chep(self.nha, chi_so=True)  # không đợi hết lượt: sổ mất ngay sau đây thì vẫn nhớ là đã gửi

    def vua_doc(self, phien: str, chu: str) -> None:
        """Một công cụ chỉ đọc vừa trả về: lớp canh nhớ các địa chỉ có trong đó, để thẻ gửi nói được địa chỉ ở đâu ra."""
        if phep.dia_chi(chu):
            self._bao_sau("PostToolUse", phien, tool_name="mcp__zero__read", tool_use_id="doc", tool_input={}, tool_response=chu)

    # ---------- một lượt ----------
    def da_mo(self, phien: str) -> bool:
        return phien in self._da_mo

    def mo_phien(self, phien: str, ke_lai: bool = False) -> str:
        """Điều model cần biết khi chưa nhớ gì: giờ, các mảng việc, nguồn, cách làm riêng, sổ. `ke_lai`: vẫn cuộc cũ, nhưng máy trả lời không giữ phiên nên phải nghe lại."""
        ra = self.bao("SessionStart", phien, ke_lai=ke_lai)
        self._da_mo.add(phien)
        return ra

    def mo_luot(self, phien: str, nho: str, ai: str = "") -> str:
        """Người vừa nhờ. Lần đầu của một cuộc từ lúc Zero chạy thì mở phiên trước. Trả về điều model cần biết."""
        ra = [] if self.da_mo(phien) else [self.mo_phien(phien)]
        return "\n\n".join(filter(None, [*ra, self.bao("UserPromptSubmit", phien, prompt=nho or "(không có chữ)", ai=ai)]))

    def dong_luot(self, phien: str, tra_loi: str, cho_bam: list[str] = (), lan_hai: bool = True) -> str:
        """Câu trả lời đã viết xong. Trả về lý do phải viết tiếp, trống là được. `lan_hai`: đã bắt viết tiếp một lần rồi."""
        try:
            ra = self.bao("Stop", phien, last_assistant_message=tra_loi, stop_hook_active=lan_hai, cho_bam=list(cho_bam), chua_thay=True)
        except Loi:
            return ""  # câu trả lời đã xong, lớp canh hỏng không được làm mất nó
        try:
            return json.loads(ra).get("reason", "") if ra else ""
        except (ValueError, AttributeError):  # lớp canh in ra thứ lạ cũng là hỏng
            return ""

    def chup(self, vi: str) -> None:
        """Giữ lại thư mục như lúc này, trước khi người dùng sửa trên trang."""
        subprocess.run(
            [sys.executable, "-B", str(self.nha / "canh-giu" / "canh.py"), "chup", vi],
            capture_output=True,
            timeout=CHO,
            env=kho_git.bien_sach(),
            creationflags=may.AN,
        )

    def sua_nguon(self) -> None:
        """Nguồn chỉ đổi tên, đổi chỗ thì harness sửa đường dẫn trong mục Nguồn ngay, không đợi lời nhờ sau."""
        subprocess.run(
            [sys.executable, "-B", str(self.nha / "canh-giu" / "canh.py"), "nguon"],
            capture_output=True,
            timeout=CHO,
            env=kho_git.bien_sach(),
            creationflags=may.AN,
        )

    # ---------- sổ ----------
    def _lenh(self, ten: str, *a: str) -> str:
        tep = self.nha / "canh-giu" / f"{ten}.py"  # chỉ Windows có đuôi .py, xem bộ cài
        r = subprocess.run(
            [sys.executable, "-B", str(tep if tep.exists() else tep.with_suffix("")), *a],
            capture_output=True,
            timeout=CHO,
            env=kho_git.bien_sach(),
            creationflags=may.AN,
        )
        return (r.stdout + r.stderr).decode("utf-8", "replace").strip()

    def xem_so(self, tu_khoa: str, chuyen: bool = False, day_du: bool = False) -> str:
        return self._lenh(
            "so",
            *(["--chuyen"] if chuyen else []),
            *(["--day-du"] if chuyen and day_du else []),
            *(t for t in tu_khoa.split() if not t.startswith("--")),
        )

    def viec_ra_ngoai(self) -> list[dict]:
        """500 việc đã ra khỏi máy gần nhất, mới trước."""
        try:
            return json.loads(self._lenh("so", "--may"))
        except ValueError:
            raise Loi("Chưa đọc được sổ đã gửi.", "Mở lại Zero để nó cài lại phần này.", 503) from None

    def co_the_da_gui(self, lan: str) -> bool:
        """Lần chạy này của việc hẹn giờ đã có thứ gì ra khỏi máy, hay có thể đã ra. Đọc thẳng sổ: thư đang đi lúc máy tắt thì chỉ có dòng bắt đầu, chưa có kết quả. Không mở được sổ thì coi là đã gửi. Dòng cụt vì mất điện thì bỏ qua, như lớp canh."""
        ds = []
        try:
            for d in (self.nha / "canh-giu" / "so.jsonl").read_bytes().split(b"\n"):
                with contextlib.suppress(ValueError):
                    ds.append(json.loads(d))
        except OSError:
            return True
        cua_lan = {d["ma"] for d in ds if d["buoc"] == "xin" and d.get("lan_chay") == lan}
        return any(d.get("ma") in cua_lan and (d["buoc"] in ("chay", "tra") or d.get("tu_gui")) for d in ds)

    def cac_ban(self, cac_duong: list[str]) -> list[dict]:
        """Các bản cũ của một tệp trong kho của harness, mới trước: {ma, luc, dau}. `cac_duong`: chỗ đang nằm và những chỗ nó từng nằm. `dau` là dấu nội dung kiểu git, giống nhau là cùng một bản."""
        ra, lenh = (
            [],
            lambda *nhanh: self._git(
                "log", *nhanh, "--no-renames", "--raw", "--no-abbrev", "--format=%x1e%h|%cI", "-n", "60", "--", *cac_duong
            ),
        )
        phu = [
            ma
            for p in (self.nha / "canh-giu" / "kho.git" / "refs" / "heads").glob("truoc-*")
            if re.fullmatch(r"[0-9a-f]{40}", ma := p.read_text("utf-8", "replace").strip())
        ]  # lịch sử của lần kho bị mất, xem giu_nha
        for k in (lenh("HEAD", *phu) or lenh("HEAD") or b"").decode("utf-8", "replace").split("\x1e")[1:]:
            dau, *dong = k.strip().split("\n")
            ma, luc = dau.split("|")
            for d in dong[1:]:
                if (p := d.split()) and p[4][0] != "D":
                    ra.append({"ma": f"git-{ma}", "luc": luc, "dau": p[3]})
        return ra

    def doc_ban(self, ma: str, cac_duong: list[str], truoc: bool = False) -> bytes | None:
        """Nội dung một bản cũ, None là không có. `truoc`: ở lần chụp ngay trước đó."""
        if not re.fullmatch(r"git-[0-9a-f]{4,40}", ma):
            return None
        return next(
            (
                tho
                for d in cac_duong
                if (tho := self._git("cat-file", "blob", f"{ma.removeprefix('git-')}{'~1' if truoc else ''}:{d}")) is not None
            ),
            None,
        )

    def da_mat(self) -> list[dict]:
        """Các tệp biến mất trong 30 ngày qua mà nội dung không dời sang chỗ khác, mới trước: {duong, luc, dau, con_luc, lan}. `con_luc`: lần chụp cuối còn thấy nó. `lan`: lần chụp thấy nó mất. Dời chỗ hay đổi tên bằng Explorer thì không kể."""
        ds, con = (
            self._git("log", "--since=30.days", "--find-renames=50%", "--diff-filter=AMD", "--raw", "--no-abbrev", "--format=%x1e%cI|%h")
            or b"",
            self._git("ls-tree", "-r", "HEAD") or b"",
        )
        con = {d.split("\t", 1)[1] for d in con.decode("utf-8", "replace").split("\n") if d}
        ra, qua, toi = (
            {},
            set(),
            set(),
        )  # qua: đường dẫn đã rõ số phận. toi: nội dung mới tới một chỗ khác và còn ở đó, tính từ nay ngược về lần chụp đang xem
        for k in ds.decode("utf-8", "replace").split("\x1e")[1:]:
            dau_, *dong = k.strip().split("\n")
            luc, lan = dau_.split("|")
            toi |= {d.split()[3] for d in dong if d and d.split("\t", 1)[0].endswith(" A") and d.split("\t", 1)[1] in con}
            for d in filter(None, dong):
                dau, duong = d.split("\t", 1)
                o = dau.split()
                if duong in ra and not ra[duong]["con_luc"]:
                    ra[duong]["con_luc"] = luc
                elif duong not in qua:
                    qua.add(duong)
                    if o[4] == "D" and o[2] not in toi and not (self.nha / "cong-viec" / duong).exists():
                        ra[duong] = {"duong": duong, "luc": luc, "dau": o[2], "con_luc": "", "lan": lan}
        return list(ra.values())

    def doc_theo_dau(self, cac_dau: list[str]) -> dict[str, bytes]:
        """Nội dung của nhiều mảnh trong một lần gọi git."""
        r = subprocess.run(
            ["git", "--git-dir", str(self.nha / "canh-giu" / "kho.git"), "cat-file", "--batch"],
            input="".join(d + "\n" for d in cac_dau).encode(),
            capture_output=True,
            timeout=CHO,
            env=kho_git.bien_sach(),
            creationflags=may.AN,
        ).stdout
        ra, vt = {}, 0
        for dau in cac_dau:
            het = r.find(b"\n", vt)
            o = r[vt:het].split()
            if len(o) != 3:  # "<dấu> missing"
                vt = het + 1
                continue
            ra[dau], vt = r[het + 1 : het + 1 + int(o[2])], het + 2 + int(o[2])
        return ra

    def _git(self, *a: str) -> bytes | None:
        r = subprocess.run(
            ["git", "--git-dir", str(self.nha / "canh-giu" / "kho.git"), "-c", "core.quotepath=off", "--literal-pathspecs", *a],
            capture_output=True,
            timeout=CHO,
            env=kho_git.bien_sach(),
            creationflags=may.AN,
        )
        return None if r.returncode else r.stdout

    def lay_lai(self, *a: str) -> str:
        """Một tên tệp: các bản cũ của nó. Mã bản và đường dẫn: đưa bản đó về."""
        return self._lenh("lay-lai", *filter(None, a))

    def da_gui(self) -> bool:
        so = self.nha / "canh-giu" / "so.jsonl"
        return so.is_file() and b'"buoc": "tra"' in so.read_bytes()


_dang_mo: dict[Path, ChuNha] = {}
_khoa_mo = threading.Lock()


def cua(nha: Path) -> ChuNha:
    with _khoa_mo:
        return _dang_mo.setdefault(nha, ChuNha(nha))
