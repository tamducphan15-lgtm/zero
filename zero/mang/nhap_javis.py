"""Mang thứ cần giữ từ một bộ não Javis sang bộ não đang mở (câu 12): quét, xem trước, tích, nhập ở nền, hoàn tác cả lần.

Thư mục Javis chỉ đọc. Mỗi mục đã nhập có một dòng trong `nhap_muc` kèm dấu của thứ vừa tạo, nên nhập lại không nhân đôi, và hoàn tác không đụng thứ người dùng đã sửa.
Chuyên gia và quy trình chép nguyên vào `Từ Javis/`, dòng sổ của chúng (nhom `chuyen_gia`, `quy_trinh`) là chỗ đợt 4D lấy ra dùng."""
import asyncio
import hashlib
import json
import os
import re
import shutil
import threading
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends

from .. import doc_vp, hoi_thoai, kho, lich, nhat_ky
from ..duong import bo, can, chi_chu
from ..loi import Loi
from . import bo_nao, tri_nho

BANG = ["""
    CREATE TABLE nhap_lan(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, nguon TEXT NOT NULL, luc TEXT NOT NULL, trang_thai TEXT NOT NULL, tong INTEGER NOT NULL,
        xong INTEGER NOT NULL DEFAULT 0, kq TEXT NOT NULL DEFAULT '{}');
    CREATE TABLE nhap_muc(nguon TEXT NOT NULL, khoa TEXT NOT NULL, lan TEXT NOT NULL, nhom TEXT NOT NULL, ten TEXT NOT NULL, dau TEXT NOT NULL, dich TEXT NOT NULL, PRIMARY KEY(nguon, khoa));
    CREATE INDEX nhap_muc_theo_lan ON nhap_muc(lan);
    CREATE INDEX nhap_muc_theo_khoa ON nhap_muc(khoa);
"""]
# nhap_lan.trang_thai: dang | xong | dut (Zero tắt giữa chừng) | dang_bo | bo. nhap_muc.dich: [[loại, mã, dấu], ...], loại là tên bảng hoặc `tep`.
NHOM = {"tri_nho": ("Trí nhớ", "Thành điều nhớ, giữ ngày cũ."), "bai_hoc": ("Bài học của trợ lý", "Luật chủ dặn thì dùng ngay. Điều trợ lý tự rút ra thì để tắt, bật ở trang Bài học."),
        "ghi_chu": ("Ghi chú và Wiki", "Chép vào thư mục của bộ não, giữ nguyên cây thư mục."), "tep": ("Tệp", "Chép vào thư mục của bộ não, giữ nguyên cây thư mục."),
        "cach_lam": ("Kỹ năng", "Thành cách làm sẵn. Cái nào gọi công cụ riêng của Javis thì để tắt."),
        "chuyen_gia": ("Chuyên gia", "Zero chưa có trang chuyên gia. Chép vào thư mục Từ Javis để dành, có trang thì lấy ra dùng."),
        "quy_trinh": ("Quy trình", "Zero chưa có trang quy trình. Chép vào thư mục Từ Javis để dành, có trang thì lấy ra dùng."),
        "viec": ("Việc theo lịch", "Mang sang ở trạng thái tắt. Mỗi việc chỉ bật ở một bên: tắt bên Javis rồi mới bật ở đây."),
        "hoi_thoai": ("Lịch sử hội thoại", "Mỗi ngày một cuộc, để tra lại chuyện cũ.")}
LOAI = {"user": "ban_than", "preference": "ua_thich", "business": "kinh_doanh", "decision": "quyet_dinh"}
SAN_CUA_JAVIS = {"javis-builder", "ingest-source", "query-wiki", "lint-wiki", "notes", "html-to-webcake", "security-audit"}
CHI_DAN = {"claude.md", "agents.md", "gemini.md"}  # để nguyên tên thì chương trình khác tưởng là lời dặn cho nó
RAC = re.compile(r"^(desktop\.ini|thumbs\.db|\.ds_store|~\$.*|.*\.tmp)$", re.I)
CHO = "Từ Javis"
CHUA_DOC = "Chưa đọc được: tệp còn trên OneDrive hoặc đang bị chương trình khác giữ. Bấm chuột phải vào tệp, chọn Luôn giữ trên thiết bị này, rồi quét lại"
TRAN_BUOC = 6000  # cách làm dài hơn thì để ở tệp, các bước chỉ tới tệp đó


@dataclass
class Muc:
    khoa: str  # đường dẫn trong bộ não Javis, kèm #mã khi một tệp có nhiều mục
    nhom: str
    ten: str
    dau: str
    mo_ta: str = ""
    co: int = 0
    xa: bool = False  # tệp OneDrive chưa tải về
    kin: bool = False
    vat: list = field(default_factory=list)  # thứ sẽ có ở Zero: ("tep", nguồn, đích) hoặc (bảng, {cột}); hội thoại kèm danh sách tin


# ---------- đọc tệp của Javis ----------
def dau_tep(chu: str) -> tuple[dict, str]:
    """Đầu tệp kiểu YAML thành từ điển chữ. Chỉ lấy `tên: giá trị` ở lề trái, thiếu thì coi như không có."""
    dong = chu.lstrip("﻿").splitlines()
    if not dong or dong[0].strip() != "---":
        return {}, chu
    het = next((i for i, d in enumerate(dong[1:], 1) if d.strip() == "---"), 0)
    dong_ = het + 1
    if not het:  # quên đóng: hết các dòng kiểu `tên: giá trị` là hết đầu tệp
        het = dong_ = next((i for i, d in enumerate(dong[1:], 1) if not re.match(r"[\w-]+\s*:|\s+\S", d)), len(dong))
    ra, ten = {}, ""
    for d in dong[1:het]:
        if m := re.match(r"([\w-]+)\s*:\s*(.*)$", d):
            ten = m[1].lower()
            ra[ten] = "" if m[2].strip() in (">", "|", ">-", "|-", ">+", "|+") else m[2].strip().strip("\"'")
        elif ten and d.startswith((" ", "\t")):
            ra[ten] = (ra[ten] + " " + d.strip()).strip()
    return ra, "\n".join(dong[dong_:])


def _ngay(*chu) -> str | None:
    for c in chu:
        try:
            return datetime.combine(date.fromisoformat(str(c)[:10]), datetime.min.time().replace(hour=12)).astimezone().isoformat(timespec="seconds")
        except ValueError:
            continue
    return None


def _cat(chu: str, tran: int) -> str:
    """Cắt ở cuối câu gần nhất."""
    chu = chu.strip()
    if len(chu) <= tran:
        return chu
    ngan = chu[:tran]
    cho = max(ngan.rfind(". "), ngan.rfind("\n"))
    return ngan[: cho + 1].strip() if cho > tran // 2 else ngan.rsplit(" ", 1)[0] + "…"


def _bam(*vat) -> str:
    return hashlib.sha256(json.dumps(vat, ensure_ascii=False).encode()).hexdigest()[:24]


class Quet:
    """Đi một lượt qua thư mục. Chỉ mở tệp trí nhớ, kỹ năng, chuyên gia, việc theo lịch; ghi chú và tệp thì chỉ xem tên, cỡ, giờ sửa."""

    def __init__(self, goc: Path, tai: set[str] = frozenset()):
        self.goc, self.muc, self.khong, self.tai = goc, [], {}, tai  # tai: tệp OneDrive người dùng đã tích, được mở để máy tải về
        self.ten_cg: dict[str, str] = {}
        self.cay: dict[str, dict[str, tuple[Path, os.stat_result]]] = {}
        for t in kho.cac_tep(goc):
            duong = Path(t.path)
            tuong = duong.relative_to(goc).as_posix()
            if not RAC.match(t.name):
                self._xep(tuong, duong, t.stat())
        if not self.cay.keys() & {"memory", "agents", "workflows", "skills", "javis"}:
            raise Loi("Thư mục này không giống một bộ não Javis: không thấy memory, agents, workflows, skills hay Javis bên trong.", self._goi_y())
        self.muc_luc = self._muc_luc()
        for ham in (self._chuyen_gia, self._tri_nho, self._bai_hoc, self._ky_nang, self._viec, self._hoi_thoai, self._ghi_chu):
            ham()

    def _xep(self, tuong: str, duong: Path, st: os.stat_result) -> None:
        self.cay.setdefault(tuong.split("/")[0].casefold() if "/" in tuong else "", {})[tuong] = (duong, st)

    def _goi_y(self) -> str:
        con = sorted({t.split("/")[0] for ds in self.cay.values() for t in ds if re.match(r"[^/]+/(memory|agents|Javis)/", t, re.I)})
        return f"Bên trong có {', '.join(con)}: chọn một trong các thư mục đó." if con else "Chọn đúng thư mục của một bộ não."

    def _trong(self, mau: str, *cay: str) -> Iterator[tuple[str, re.Match, Path, os.stat_result]]:
        """Tệp khớp mẫu. Nhiều chỗ thì lấy chỗ đầu tiên có tệp: Javis đời cũ để ở chỗ khác, chỗ cũ có thể còn sót."""
        for c in cay:
            tim = [(t, m, *self.cay[c][t]) for t in sorted(self.cay.get(c, {}), key=kho.bo_dau) if (m := re.fullmatch(mau, t, re.I))]
            if tim:
                yield from tim
                return

    def _bo(self, ly_do: str, ten: str) -> None:
        if ten not in (ds := self.khong.setdefault(ly_do, [])):
            ds.append(ten)

    def _doc(self, duong: Path, st: os.stat_result) -> str | None:
        """Trống là chưa đọc được: tệp còn trên mạng, hoặc đang bị khoá."""
        if kho.chua_tai_ve(st) and duong.relative_to(self.goc).as_posix() not in self.tai:
            return None
        try:
            return duong.read_bytes().decode("utf-8-sig", "replace")
        except OSError:
            return None

    def _them(self, khoa: str, nhom: str, ten: str, st: os.stat_result, vat: list, dau: str = "", **kem) -> None:
        kin = bo_nao.ten_kin(khoa.split("#")[0].split("/")[-1]) or any(bo_nao.chu_kin("\n".join(map(str, v[1].values()))) for v in vat if v[0] != "tep")
        self.muc.append(Muc(khoa, nhom, ten.strip() or khoa, dau or f"{st.st_size}:{int(st.st_mtime)}", co=st.st_size, xa=kho.chua_tai_ve(st), kin=kin, vat=vat, **kem))

    def _tron_tep(self, nhom: str, thu_muc: str, mau: str, *cay: str) -> None:
        for t, m, duong, st in self._trong(mau, *cay):
            chu = self._doc(duong, st)
            d, _ = dau_tep(chu or "")
            self._them(t, nhom, d.get("name") or m[1], st, [("tep", duong, f"{CHO}/{thu_muc}/{duong.name}")], mo_ta=_cat(d.get("role") or d.get("description") or "", 160))
            self.ten_cg.setdefault(m[1].casefold(), d.get("name") or m[1])

    def _chuyen_gia(self) -> None:
        self._tron_tep("quy_trinh", "Quy trình", r"(?:Javis/)?workflows/([^/]+)\.md", "workflows", "javis")
        self.ten_cg.clear()
        self._tron_tep("chuyen_gia", "Chuyên gia", r"(?:Javis/)?agents/([^/]+)\.md", "agents", "javis")

    def _muc_luc(self) -> dict[str, tuple[str, str]]:
        ra = {}
        for _, _, duong, st in self._trong(r"memory/[^/]+\.md", "memory"):
            for ten, slug, ta in re.findall(r"^\s*[-*]\s*\[([^\]]+)\]\(facts/([^)]+?)\.md\)\s*(?:[-–—:]\s*)?(.*)$", self._doc(duong, st) or "", re.M):
                ra.setdefault(slug.casefold(), (ten.strip(), ta.strip()))
        return ra

    def _tri_nho(self) -> None:
        ds = []
        for t, m, duong, st in self._trong(r"memory/facts/([^/]+)\.md", "memory"):
            slug, chu = m[1], self._doc(duong, st)
            ten, ta = self.muc_luc.get(slug.casefold(), ("", ""))
            d, than = dau_tep(chu or "")
            if d.get("superseded_by"):
                self._bo("Điều nhớ đã có điều mới thay", ten or slug)
                continue
            if tua := re.match(r"\s*#\s+(.+)\n?", than):
                ten, than = ten or tua[1].strip(), than[tua.end():]
            than = re.sub(r"\n{2,}", "\n", than).strip()
            if chu is not None and not than:
                self._bo("Điều nhớ trống", ten or slug)
                continue
            if ten and not set(re.findall(r"\w+", kho.bo_dau(ten))) <= set(re.findall(r"\w+", kho.bo_dau(than))):
                than = f"{ten}: {than}"
            vat, dich = [], f"{CHO}/Trí nhớ/{duong.name}"
            if len(than) > 600:
                vat.append(("tep", duong, dich))
                than = _cat(than, 590 - len(dich) - 20) + f" (Đủ ở tệp {dich})"
            luc = _ngay(d.get("updated"), d.get("created")) or datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(timespec="seconds")
            loai = LOAI.get(d.get("type", "").casefold(), "kinh_doanh")
            soat = (date.fromisoformat(luc[:10]) + timedelta(days=tri_nho.LOAI[loai][1])).isoformat()
            vat.append(("dieu", {"loai": loai, "chu": than, "luc": luc, "soat": soat}))
            ds.append((luc, t, ten or slug.replace("-", " "), st, vat, f"{tri_nho.LOAI[loai][0]}, {luc[8:10]}/{luc[5:7]}/{luc[:4]}" + (f". {ta}" if ta else "")))
        for _, t, ten, st, vat, mo_ta in sorted(ds, key=lambda x: x[:2]):  # cũ trước, như thứ tự người dùng đã nói
            self._them(t, "tri_nho", ten, st, vat, mo_ta=mo_ta)

    def _bai_hoc(self) -> None:
        def mot(t, st, cg, chu, cua_chu, luc):
            chu = re.sub(r"^\[(\d{4}-\d\d-\d\d)\]\s*", "", chu).strip()
            ten = self.ten_cg.get(cg.casefold(), cg)
            self._them(f"{t}#{_bam(chu)[:10]}", "bai_hoc", _cat(chu, 140), st, [("bai_hoc", {"khi_nao": f"Làm việc của {ten}", "dung_la": chu, "nguon": "nguoi" if cua_chu else "ai", "bat": int(cua_chu), "luc": luc})],
                       dau=_bam(chu), mo_ta=f"{ten}, {'chủ dặn' if cua_chu else 'tự rút ra'}")
        for t, m, duong, st in self._trong(r"memory/agents/([^/]+)/MEMORY\.md", "memory"):
            if (chu := self._doc(duong, st)) is None:
                self._bo(CHUA_DOC, t)
                continue
            muc = ""
            for d in chu.splitlines():
                if d.startswith("## "):
                    muc = kho.bo_dau(d[3:]).strip()
                elif d.lstrip().startswith(("- ", "* ")) and muc in ("luat chu dan", "bai hoc (tu hoc)"):
                    dong = d.strip()[2:].strip()
                    if dong:
                        mot(t, st, m[1], dong, muc == "luat chu dan", _ngay(dong[1:11], date.fromtimestamp(st.st_mtime)))
        for t, m, duong, st in self._trong(r"Javis/learned/agents/((?!.*\.private\.json$)[^/]+)\.json", "javis"):
            if (chu := self._doc(duong, st)) is None:
                self._bo(CHUA_DOC, t)
                continue
            try:
                ds = json.loads(chu)
                for b in ds.get("lessons") or []:
                    if b.get("status") == "active" and str(b.get("text") or "").strip():
                        mot(t, st, m[1], str(b["text"]), False, _ngay(b.get("created_at"), date.fromtimestamp(st.st_mtime)))
            except (ValueError, AttributeError):
                self._bo("Tệp hỏng, không đọc được", t)

    def _ky_nang(self) -> None:
        bo_ky: dict[str, dict] = {}
        for t, m, duong, st in self._trong(r"(?:\.claude/)?skills/([^/]+)/(.+)", "skills", ".claude"):
            bo_ky.setdefault(m[1], {})[m[2]] = (t, duong, st)
        for slug, tep in bo_ky.items():
            chinh = next((v for k, v in tep.items() if k.casefold() == "skill.md"), None)
            if slug.casefold() in SAN_CUA_JAVIS:
                self._bo("Kỹ năng có sẵn của Javis, Zero tự làm được", slug)
            elif not chinh:
                self._bo("Kỹ năng thiếu tệp SKILL.md", slug)
            else:
                t, duong, st = chinh
                d, than = dau_tep(self._doc(duong, st) or "")
                than, cho = than.strip(), f"{CHO}/Kỹ năng/{slug}"
                can_tep = len(than) > TRAN_BUOC or len(tep) > 1
                buoc = than if len(than) <= TRAN_BUOC else f"Đọc hết tệp {cho}/SKILL.md rồi làm đúng theo đó."
                if can_tep:
                    buoc += f"\n\nTệp đi kèm nằm ở {cho}/."
                rieng = bool(re.search(r"\bjavis_\w|\bmcp__|\bJAVIS_", than))
                ten = d.get("name") or slug
                vat = [("tep", v[1], f"{cho}/{k}") for k, v in sorted(tep.items())] if can_tep else []
                self._them(t, "cach_lam", ten, st, [*vat, ("cach_lam", {"ten": ten[:120], "khi_nao": _cat(d.get("description") or f"Khi cần {ten}", 220), "cac_buoc": buoc, "trang_thai": "tat" if rieng else "dung",
                    "luc": _ngay(date.fromtimestamp(st.st_mtime))})], mo_ta=("Dùng công cụ riêng của Javis nên để tắt. " if rieng else "") + _cat(d.get("description") or "", 160))

    def _viec(self) -> None:
        def mot(khoa, st, ten, giao, kieu, l, goc_):
            ghi = lich.bang_loi(l)
            if goc_:  # lịch Zero chưa có kiểu tương ứng
                ten, ghi = f"{ten} (lịch cũ {goc_})", f"Lịch cũ {goc_} Zero chưa có kiểu tương ứng, tạm đặt {ghi}"
            self._them(khoa, "viec", ten, st, [("viec", {"ten": ten[:120], "loi_giao": giao, "kieu": kieu, "lich": json.dumps(l), "bat": 0, "luc": kho.bay_gio()})],
                       dau=_bam(ten, giao, l), mo_ta=f"{'Nhắc' if kieu == 'nhac' else 'Zero làm'}. {ghi}")
        for t, m, duong, st in self._trong(r"Javis/loops/([^/]+)\.md", "javis"):
            if (chu := self._doc(duong, st)) is None:
                self._bo(CHUA_DOC, t)
                continue
            d, than = dau_tep(chu)
            giao = than.strip() or d.get("goal", "")
            if not giao:
                self._bo("Tệp hỏng, không đọc được", t)
                continue
            phut = int(d["interval_min"]) if d.get("interval_min", "").isdigit() else 60
            mot(t, st, d.get("name") or m[1], giao, "lam", {"kieu": "moi", "phut": min(max(phut, lich.PHUT_IT_NHAT), 60 * 24 * 31)}, "")
        for t, _, duong, st in self._trong(r"Javis/reminders\.json", "javis"):
            if (chu := self._doc(duong, st)) is None:
                self._bo(CHUA_DOC, t)
                continue
            try:
                ds = json.loads(chu)["reminders"]
            except (ValueError, KeyError, TypeError):
                self._bo("Tệp hỏng, không đọc được", t)
                continue
            for r in ds:
                giao, ten = str(r.get("text") or "").strip(), str(r.get("label") or "").strip()
                if r.get("status") not in ("pending", "paused") or not (giao or ten):
                    continue
                ten = ten or hoi_thoai.ten_tu_cau(giao)
                if r.get("mode") == "script":
                    self._bo("Việc chạy tệp lệnh riêng của Javis", ten)
                    continue
                l, goc_ = _lich(r)
                if not l:
                    self._bo("Lời nhắc một lần đã qua giờ", ten)
                    continue
                mot(f"{t}#{r.get('id')}", st, ten, giao or ten, "nhac" if r.get("mode") == "notify" else "lam", l, goc_)

    def _hoi_thoai(self) -> None:
        for t, m, duong, st in self._trong(r"memory/conversations/(\d{4}-\d\d-\d\d)\.md", "memory"):
            if (chu := self._doc(duong, st)) is None:
                self._them(t, "hoi_thoai", f"Ngày {m[1]}", st, [])
                continue
            tin = []
            for gio, noi in re.findall(r"^## (\d\d:\d\d)[^\n]*\n(.*?)(?=^## \d\d:\d\d|\Z)", chu, re.M | re.S):
                if c := re.match(r"\s*\*\*Bạn:\*\*\s*(.*?)\n\s*\n\*\*[^*\n]{1,60}:\*\*\s*(.*)\Z", noi, re.S):
                    tin.append((f"{m[1]}T{gio}", bo_nao.che_kin(c[1].strip()), bo_nao.che_kin(c[2].strip())))
            if tin:
                self._them(t, "hoi_thoai", f"Javis ngày {m[1][8:]}/{m[1][5:7]}/{m[1][:4]}", st, [("hoi_thoai", {"ten": f"Javis ngày {m[1][8:]}/{m[1][5:7]}/{m[1][:4]}", "luc": _gio(tin[-1][0])}, tin)],
                           mo_ta=f"{len(tin)} câu. {_cat(tin[0][1], 100)}")
            else:
                self._bo("Hội thoại không đọc được sạch", t)

    def _ghi_chu(self) -> None:
        dung = {m.khoa.split("#")[0] for m in self.muc} | {str(Path(v[1]).relative_to(self.goc).as_posix()) for m in self.muc for v in m.vat if v[0] == "tep"}
        for cay, ds in self.cay.items():
            for t, (duong, st) in sorted(ds.items(), key=lambda x: kho.bo_dau(x[0])):
                if cay in ("javis", "memory", "skills", "agents", "workflows") or t in dung or any(p.startswith(".") for p in t.split("/")[:-1]):
                    if re.fullmatch(r"Javis/plugins/[^/]+/plugin\.(json|ya?ml|py)", t, re.I):
                        self._bo("Plugin, chỉ chạy được trong Javis", t.split("/")[2])
                    elif t.casefold().startswith("javis/scripts/"):
                        self._bo("Tệp lệnh riêng của Javis", t)
                    elif t.casefold() == "javis/kanban.json":
                        self._bo("Bảng việc Kanban của Javis", t)
                    continue
                dich = f"{CHO}/Chỉ dẫn/{t.replace('/', ' - ')}" if duong.name.casefold() in CHI_DAN else t
                self._them(t, "ghi_chu" if duong.suffix.casefold() == ".md" else "tep", t, st, [("tep", duong, dich)])


def _gio(chu: str) -> str:
    return datetime.fromisoformat(chu).astimezone().isoformat(timespec="seconds")


def _lich(r: dict) -> tuple[dict | None, str]:
    """Lịch của Zero, và lịch gốc khi Zero chưa có kiểu tương ứng. Trống là đã qua giờ."""
    if r.get("cron"):
        l = _cron(str(r["cron"]))
        return l or {"kieu": "ngay", "gio": "08:00"}, "" if l else str(r["cron"])
    if r.get("repeat_min"):
        phut = int(r["repeat_min"])
        if phut % 1440 == 0 and r.get("due_at"):
            toi = datetime.fromtimestamp(float(r["due_at"]))
            if phut == 1440:
                return {"kieu": "ngay", "gio": f"{toi:%H:%M}"}, ""
            if phut == 10080:
                return {"kieu": "tuan", "thu": [toi.weekday()], "gio": f"{toi:%H:%M}"}, ""
        return {"kieu": "moi", "phut": min(max(phut, lich.PHUT_IT_NHAT), 60 * 24 * 31)}, ""
    toi = datetime.fromtimestamp(float(r.get("due_at") or 0))
    return ({"kieu": "mot_lan", "luc": toi.isoformat(timespec="seconds")} if toi > datetime.now() else None), ""


def _cron(chu: str) -> dict | None:
    chu = {"@hourly": "0 * * * *", "@daily": "0 0 * * *", "@midnight": "0 0 * * *", "@weekly": "0 0 * * 0", "@monthly": "0 0 1 * *"}.get(chu.strip(), chu)
    o = chu.split()
    if len(o) != 5 or o[3] != "*":
        return None
    phut, gio, ngay, _, thu = o
    if ngay == thu == "*" and (m := re.fullmatch(r"\*/(\d+)", phut)) and gio == "*" and int(m[1]) >= lich.PHUT_IT_NHAT:
        return {"kieu": "moi", "phut": int(m[1])}
    if ngay == thu == "*" and phut.isdigit() and (m := re.fullmatch(r"\*(?:/(\d+))?", gio)):
        return {"kieu": "moi", "phut": 60 * int(m[1] or 1)}
    if not (phut.isdigit() and gio.isdigit() and int(phut) < 60 and int(gio) < 24):
        return None
    luc = f"{int(gio):02}:{int(phut):02}"
    if thu == "*":
        return {"kieu": "ngay", "gio": luc} if ngay == "*" else {"kieu": "thang", "ngay": int(ngay), "gio": luc} if ngay.isdigit() and 1 <= int(ngay) <= 31 else None
    if ngay != "*":
        return None
    cac = set()
    for khuc in thu.split(","):
        if not (m := re.fullmatch(r"([0-7])(?:-([0-7]))?", khuc)):
            return None
        cac |= {(d - 1) % 7 for d in range(int(m[1]), int(m[2] or m[1]) + 1)}  # cron: 0 và 7 là Chủ nhật. Zero: 0 là thứ Hai
    return {"kieu": "tuan", "thu": sorted(cac), "gio": luc} if cac else None


# ---------- thứ đã có ở Zero ----------
COT = {"dieu": "loai, chu, ten, xoa_luc", "bai_hoc": "khi_nao, dung_la, bat, xoa", "cach_lam": "ten, khi_nao, cac_buoc, trang_thai, xoa", "viec": "ten, loi_giao, kieu, lich, bat, xoa",
       "hoi_thoai": "ten, an, (SELECT count(*) FROM tin WHERE hoi_thoai=hoi_thoai.ma) n"}
XOA = {"dieu": "xoa_luc", "bai_hoc": "xoa", "cach_lam": "xoa", "viec": "xoa", "hoi_thoai": "an"}


def _vet(con, tep: Path, loai: str, ma: str) -> str | None:
    """Dấu của một thứ đang có ở Zero, để biết người dùng đã sửa chưa. Trống là không còn."""
    if loai == "tep":
        try:
            st = (tep / ma).stat()
        except OSError:
            return None
        return f"{st.st_size}:{int(st.st_mtime)}"
    h = con.execute(f"SELECT {COT[loai]} FROM {loai} WHERE ma=?", (ma,)).fetchone()
    return None if not h or h[XOA[loai]] else _bam(*h)


def _nguyen(loai: str, cu: str, nay: str) -> bool:
    if loai != "tep" or cu == nay:
        return cu == nay
    (co, luc), (co_, luc_) = cu.split(":"), nay.split(":")
    return co == co_ and abs(int(luc) - int(luc_)) <= 2  # tệp zip chỉ ghi giờ tới từng hai giây


def _so(con, nguon: str, m: Muc) -> dict | None:
    """Dòng sổ của mục này. Thư mục Javis dời chỗ hay chép sang máy khác thì nhận ra bằng đường dẫn trong bộ não và dấu của nó."""
    h = con.execute("SELECT * FROM nhap_muc WHERE khoa=? AND (nguon=? OR dau=?) ORDER BY nguon=? DESC LIMIT 1", (m.khoa, nguon, m.dau, nguon)).fetchone()
    return h and dict(h)


def _the_nao(con, tep: Path, nguon: str, m: Muc) -> tuple[str, dict | None]:
    """moi | co | doi (bên Javis đã sửa từ lần nhập trước) | bo (đã nhập, rồi bị xoá ở Zero)."""
    cu = _so(con, nguon, m)
    if not cu:
        return "moi", None
    if not any(_vet(con, tep, l, ma) for l, ma, _ in json.loads(cu["dich"])):
        return "bo", cu
    return ("co" if cu["dau"] == m.dau else "doi"), cu


# ---------- nhập ----------
class Kin(Exception):
    """Có vẻ chứa khoá, mật khẩu."""


def _cho(nguon: Path, tep: Path, dich: str) -> Path | None:
    """Chỗ trống để chép tới, không đè tệp của người dùng. Trống là tệp y hệt đã nằm sẵn ở đó."""
    den, so = tep / dich, 1
    while den.exists():
        if den.stat().st_size == nguon.stat().st_size and den.read_bytes() == nguon.read_bytes():
            return None
        den = (tep / dich).with_name(f"{Path(dich).stem} (Javis{f' {so}' if so > 1 else ''}){Path(dich).suffix}")
        so += 1
    return den


def _chep(nguon: Path, den: Path) -> Path:
    """Chép vào tệp tạm cạnh chỗ sẽ để. Đổi tên thành tệp thật cùng lúc với ghi sổ."""
    if bo_nao.co_kin(nguon):
        raise Kin
    den.parent.mkdir(parents=True, exist_ok=True)
    tam, st = den.with_name(f".{kho.ma_moi()}.tmp"), nguon.stat()
    shutil.copyfile(nguon, tam)
    os.utime(tam, ns=(st.st_atime_ns, st.st_mtime_ns))
    return tam


def _dat(con, bang: str, cot: dict, tin: list, nguoi: str, cu: str | None) -> str:
    ma = cu or kho.ma_moi()
    if cu:
        con.execute(f"UPDATE {bang} SET {','.join(c + '=?' for c in cot)} WHERE ma=?", (*cot.values(), ma))
    else:
        cot = {"ma": ma, **({} if bang == "bai_hoc" else {"nguoi": nguoi}), **cot}
        con.execute(f"INSERT INTO {bang}({','.join(cot)}) VALUES({','.join('?' * len(cot))})", tuple(cot.values()))
    if bang == "hoi_thoai":
        con.execute("DELETE FROM tin WHERE hoi_thoai=?", (ma,))
        for luc, hoi, tra in tin:
            hoi_ma = kho.ma_moi()
            con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc) VALUES(?,?,'nguoi',?,'xong',?)", (hoi_ma, ma, hoi, _gio(luc)))
            con.execute("INSERT INTO tin(ma, hoi_thoai, vai, chu, trang_thai, luc, tra_loi_cho) VALUES(?,?,'zero',?,'cu',?,?)", (kho.ma_moi(), ma, tra, _gio(luc), hoi_ma))  # `cu`: không phải câu Zero trả lời, bảng chất lượng không tính
    return ma


def _mot(bo_: str, nguoi: str, lan: str, nguon: str, tep: Path, m: Muc, da_nho: set[str]) -> str:
    """Nhập một mục. Trả về moi | co | cap_nhat | giu."""
    if m.kin:
        raise Kin
    with kho.mo(bo_) as con:
        the_nao, so = _the_nao(con, tep, nguon, m)
        cu = json.loads(so["dich"]) if so and the_nao == "doi" else []
        if the_nao == "co":
            return "co"
        if any((nay := _vet(con, tep, l, ma)) and not _nguyen(l, v, nay) for l, ma, v in cu):
            return "giu"
        if the_nao == "moi" and any(v[0] == "dieu" and tri_nho._gon(v[1]["chu"]) in da_nho for v in m.vat):
            return "co"
    dich, tam = [], []
    try:
        for v in m.vat:
            if v[0] == "tep":
                cho = next((tep / x[1] for x in cu if x[0] == "tep" and (len(m.vat) == 1 or x[1] == v[2])), None) or _cho(v[1], tep, v[2])
                if cho:
                    tam.append((_chep(v[1], cho), cho))
                elif bo_nao.co_kin(v[1]):
                    raise Kin
        with kho.mo(bo_) as con:
            con.execute("BEGIN IMMEDIATE")
            for v in m.vat:
                if v[0] != "tep":
                    dich.append([v[0], _dat(con, v[0], v[1], v[2] if len(v) > 2 else [], nguoi, next((x[1] for x in cu if x[0] == v[0]), None))])
            for t, cho in tam:
                os.replace(t, cho)
                dich.append(["tep", cho.relative_to(tep).as_posix()])
            if not dich:
                return "co"
            if so:
                con.execute("DELETE FROM nhap_muc WHERE nguon=? AND khoa=?", (so["nguon"], m.khoa))
            con.execute("INSERT INTO nhap_muc VALUES(?,?,?,?,?,?,?)", (nguon, m.khoa, so["lan"] if cu else lan, m.nhom, m.ten, m.dau, json.dumps([[l, ma, _vet(con, tep, l, ma)] for l, ma in dich], ensure_ascii=False)))
    finally:
        for t, _ in tam:
            t.unlink(missing_ok=True)
    return "cap_nhat" if cu else "moi"


_dung = threading.Event()  # Zero đang tắt
_song: set[str] = set()  # lần nhập, lần hoàn tác đang chạy
_nho: dict[str, Quet] = {}  # lần quét gần nhất của từng bộ não, để xem trước khỏi quét lại


def _goc(duong: str, bo_: str) -> Path:
    p = Path(duong.strip().strip('"'))
    if not p.is_absolute() or not p.is_dir():
        raise Loi(f"Không thấy thư mục {duong}.", "Bấm Chọn thư mục rồi chọn lại.")
    p = p.resolve()
    if bo_nao._long(p, kho.thu_muc_tep(bo_).resolve()) or bo_nao._long(p, kho.goc):
        raise Loi("Bộ não đang mở làm việc thẳng trên thư mục này.", "Ghi chú và tệp đã ở sẵn. Muốn nhập phần còn lại thì đổi sang một bộ não khác.", 409)
    return p


def _nguon(goc: Path) -> str:
    return os.path.normcase(str(goc))


def quet(bo_: str, duong: str) -> dict:
    goc = _goc(duong, bo_)
    q = _nho[bo_] = Quet(goc)
    tep = kho.thu_muc_tep(bo_)
    nhom = {k: [] for k in NHOM}
    with kho.mo(bo_) as con:
        da_nhap = {h["khoa"] for h in con.execute("SELECT khoa FROM nhap_muc")}
        for m in q.muc:
            nhom[m.nhom].append({"khoa": m.khoa, "ten": m.ten, "mo_ta": m.mo_ta, "co": m.co, "xa": m.xa, "kin": m.kin, "la": _the_nao(con, tep, _nguon(goc), m)[0] if m.khoa in da_nhap else "moi"})
    return {"duong": str(goc), "ten": goc.name, "nhom": [{"ma": k, "ten": t, "ghi": g, "muc": nhom[k]} for k, (t, g) in NHOM.items() if nhom[k]],
            "khong": [{"vi_sao": k, "ten": v} for k, v in q.khong.items()]}


def xem(bo_: str, duong: str, khoa: str) -> dict:
    goc = _goc(duong, bo_)
    q = _nho.get(bo_)
    if not q or q.goc != goc:
        q = _nho[bo_] = Quet(goc)
    m = next((m for m in q.muc if m.khoa == khoa), None)
    if not m:
        raise Loi("Mục này không còn trong thư mục Javis.", "Quét lại.", 404)
    if m.xa:
        return {"chu": "Tệp này còn nằm trên OneDrive, chưa tải về máy nên chưa xem trước được. Tích vào thì lúc nhập máy mới tải."}
    chinh = next((v for v in reversed(m.vat) if v[0] != "tep"), None)
    if m.kin or any(v[0] == "tep" and bo_nao.co_kin(v[1]) for v in m.vat):
        return {"chu": "Mục này có vẻ chứa khoá hay mật khẩu nên Zero không mang sang."}
    if chinh and chinh[0] == "hoi_thoai":
        return {"chu": "\n\n".join(f"{t[0][11:]} Người dùng: {t[1]}\nJavis: {t[2]}" for t in chinh[2])[:30_000]}
    if chinh:
        return {"chu": {"dieu": "{chu}", "bai_hoc": "{khi_nao}\n\n{dung_la}", "cach_lam": "{khi_nao}\n\n{cac_buoc}", "viec": "{loi_giao}"}[chinh[0]].format(**chinh[1])}
    tep = m.vat[0][1]
    if tep.suffix.lower() in bo_nao.CHU:
        return {"chu": tep.read_bytes()[:120_000].decode("utf-8-sig", "replace")[:30_000]}
    try:
        return {"chu": doc_vp.doc(goc, tep)[:30_000]}
    except Loi:
        return {"chu": "Loại tệp này không xem trước được ở đây."}


def bat_dau(bo_: str, n: dict, duong: str, chon: list[str]) -> dict:
    goc = _goc(duong, bo_)
    if not chon:
        raise Loi("Chưa tích mục nào.")
    if kho.mot(bo_, "SELECT 1 FROM nhap_lan WHERE trang_thai IN ('dang', 'dang_bo')"):
        raise Loi("Đang có một lần nhập chạy dở.", "Đợi xong rồi nhập tiếp.", 409)
    ma = kho.ma_moi()
    kho.them(bo_, "nhap_lan", ma=ma, nguoi=n["ma"], nguon=str(goc), luc=kho.bay_gio(), trang_thai="dang", tong=len(set(chon)))
    _song.add(ma)
    asyncio.get_running_loop().run_in_executor(None, _nen, ma, bo_, _nhap, n["ma"], goc, set(chon))
    return {"ma": ma}


def _nen(ma: str, bo_: str, viec, *vao) -> None:
    try:
        viec(bo_, ma, *vao)
    except Exception as e:
        nhat_ky.log.exception("Nhập từ Javis hỏng")
        kq = json.loads(kho.mot(bo_, "SELECT kq FROM nhap_lan WHERE ma=?", ma)["kq"])
        kho.sua(bo_, "nhap_lan", ma, trang_thai="dut", kq=json.dumps({**kq, "loi": e.loi if isinstance(e, Loi) else f"{type(e).__name__}: {e}"}, ensure_ascii=False))
    finally:
        _song.discard(ma)


def _nhap(bo_: str, lan: str, nguoi: str, goc: Path, chon: set[str]) -> None:
    muc, tep = [m for m in Quet(goc, {k.split("#")[0] for k in chon}).muc if m.khoa in chon], kho.thu_muc_tep(bo_)
    can_cho = sum(v[1].stat().st_size for m in muc for v in m.vat if v[0] == "tep")
    if can_cho > shutil.disk_usage(tep).free - 500_000_000:
        raise Loi(f"Ổ đĩa không đủ chỗ, cần {can_cho // 1_000_000} MB.")
    da_nho = {tri_nho._gon(d["chu"]) for d in tri_nho._song(bo_, nguoi)}
    kq = {"moi": {}, "co": 0, "cap_nhat": 0, "giu": [], "kin": [], "hong": []}
    kho.sua(bo_, "nhap_lan", lan, tong=len(muc))
    luu = datetime.now()
    for i, m in enumerate(muc):
        if _dung.is_set():
            return
        try:
            ra = _mot(bo_, nguoi, lan, _nguon(goc), tep, m, da_nho)
            if ra == "moi":
                kq["moi"][m.nhom] = kq["moi"].get(m.nhom, 0) + 1
            elif ra == "giu":
                kq["giu"].append(m.ten)
            else:
                kq[ra] += 1
        except Kin:
            kq["kin"].append(m.khoa.split("#")[0])
        except OSError as e:
            kq["hong"].append(f"{m.ten}: {e.strerror or type(e).__name__}")
        if datetime.now() - luu > timedelta(seconds=0.4):
            luu = datetime.now()
            kho.sua(bo_, "nhap_lan", lan, xong=i + 1, kq=json.dumps(kq, ensure_ascii=False))
    kho.sua(bo_, "nhap_lan", lan, xong=len(muc), trang_thai="xong", kq=json.dumps(kq, ensure_ascii=False))
    nhat_ky.ghi(bo_, "Nhập từ Javis", f"{goc}: {sum(kq['moi'].values())} mục mới")


def hoan_tac(bo_: str, ma: str) -> dict:
    h = kho.mot(bo_, "SELECT trang_thai FROM nhap_lan WHERE ma=?", ma)
    if not h or h["trang_thai"] not in ("xong", "dut"):
        raise Loi("Lần nhập này không hoàn tác được.", ma=409)
    kho.sua(bo_, "nhap_lan", ma, trang_thai="dang_bo", xong=0, tong=kho.mot(bo_, "SELECT count(*) n FROM nhap_muc WHERE lan=?", ma)["n"])
    _song.add(ma)
    asyncio.get_running_loop().run_in_executor(None, _nen, ma, bo_, _bo_lan)
    return {}


def _bo_lan(bo_: str, lan: str) -> None:
    """Thứ người dùng đã sửa thì giữ. Tệp thì chỉ xoá khi bản gốc bên Javis vẫn còn."""
    tep, giu, ds = kho.thu_muc_tep(bo_), [], kho.doc(bo_, "SELECT * FROM nhap_muc WHERE lan=?", lan)
    goc = Path(kho.mot(bo_, "SELECT nguon FROM nhap_lan WHERE ma=?", lan)["nguon"])
    thu_muc = set()
    for i, h in enumerate(ds):
        if _dung.is_set():
            return
        with kho.mo(bo_) as con:
            con_lai = False
            for loai, ma, vet in json.loads(h["dich"]):
                nay = _vet(con, tep, loai, ma)
                if nay is None:
                    continue
                if not _nguyen(loai, vet, nay) or loai == "tep" and not (goc / h["khoa"]).exists():
                    con_lai = True
                elif loai == "tep":
                    (tep / ma).unlink()
                    thu_muc |= set((tep / ma).relative_to(tep).parents)
                else:
                    con.execute(f"UPDATE {loai} SET {XOA[loai]}=? WHERE ma=?", (kho.bay_gio() if loai == "dieu" else 1, ma))
            if con_lai:
                giu.append(h["ten"])
                con.execute("UPDATE nhap_muc SET lan='' WHERE nguon=? AND khoa=?", (h["nguon"], h["khoa"]))
            else:
                con.execute("DELETE FROM nhap_muc WHERE nguon=? AND khoa=?", (h["nguon"], h["khoa"]))
            if i % 50 == 0:
                con.execute("UPDATE nhap_lan SET xong=? WHERE ma=?", (i, lan))
    for t in sorted(thu_muc - {Path(".")}, key=lambda t: -len(t.parts)):
        try:
            (tep / t).rmdir()
        except OSError:  # còn thứ khác bên trong
            pass
    kho.sua(bo_, "nhap_lan", lan, trang_thai="bo", xong=len(ds), kq=json.dumps({"da_bo": len(ds) - len(giu), "giu": giu}, ensure_ascii=False))
    nhat_ky.ghi(bo_, "Hoàn tác lần nhập từ Javis", f"bỏ {len(ds) - len(giu)}, giữ {len(giu)}")


async def chay_nen() -> None:
    _dung.clear()
    for b in kho.moi_bo_nao():
        for h in kho.doc(b, "SELECT ma FROM nhap_lan WHERE trang_thai IN ('dang', 'dang_bo')"):
            if h["ma"] not in _song:
                kho.sua(b, "nhap_lan", h["ma"], trang_thai="dut")
    try:
        await asyncio.Event().wait()
    finally:
        _dung.set()


# ---------- đường web ----------
router = APIRouter(dependencies=[Depends(chi_chu)])


@router.get("/api/nhap-javis")
def ds_nhap(b: str = Depends(bo)):
    return [{**h, "kq": json.loads(h["kq"])} for h in kho.doc(b, "SELECT * FROM nhap_lan ORDER BY rowid DESC LIMIT 20")]


@router.post("/api/nhap-javis/quet")
def quet_javis(thu_muc: str = can(), b: str = Depends(bo)):
    return quet(b, thu_muc)


@router.post("/api/nhap-javis/xem")
def xem_muc(thu_muc: str = can(), khoa: str = can(), b: str = Depends(bo)):
    return xem(b, thu_muc, khoa)


@router.post("/api/nhap-javis")
async def nhap_javis(thu_muc: str = can(), chon: list[str] = can(), n: dict = Depends(chi_chu), b: str = Depends(bo)):
    return bat_dau(b, n, thu_muc, chon)


@router.delete("/api/nhap-javis/{ma}")
async def bo_lan_nhap(ma: str, b: str = Depends(bo)):
    return hoan_tac(b, ma)
