"""Lệnh chạy bài của Zero, ba tầng, và bộ gác của lát.

- `uv run dung\\kiem.py ghi`: trần 60 giây, trừ nhãn `cham`. Móc pre-commit gọi lệnh này. Chỉ chạy bài của bộ gác
  và lệnh kiểm (`kiem_thu\\p01\\gac\\`, `kiem_thu\\p01\\kho\\`) cộng các thư mục, tệp bài mà mục 7 "Được đụng" của phiếu
  ghi trong `phieu\\dang-lam.md` kê ra (đọc bản phiếu đã ghi vào git). Không có phiếu đang làm, hay phiếu không kê
  đường nào dưới `kiem_thu\\`: chạy cả bộ. Đường được kê mà chưa có thì bỏ qua. Dòng kết quả in rõ đã chạy những gì.
- `uv run dung\\kiem.py lat 1.1`: mọi bài nhanh kể cả `cham`, cộng bộ gác cho lát đó, trần 10 phút.
  In thêm các mục hoãn của lát theo `dung\\hoan.tsv` (mã, lý do). Xong thì ghi kết quả từng bài (xanh, đỏ, bỏ qua, mất
  bao lâu, chạy lúc nào) ra `thu\\kiem\\nhat-ky\\ket-qua-lat.json` cho trang bài kiểm đọc (lát 1.15); git bỏ qua tệp đó.
- `uv run dung\\kiem.py linux`: cả bộ bài trên Linux, trần 15 phút. Chưa có Linux thì báo và đỏ.
- `uv run dung\\kiem.py van-tay`: in vân tay bo_bai\\ và hai tệp duyệt riêng; không ghi tệp nào.

Tầng ghi và tầng lat còn một bước quét giao diện bằng Impeccable bản đã ghim ở `dung\\impeccable.txt`: tầng lat quét
mọi tệp web (`web\\` và trang `.html` dưới `may_chu\\`), tầng ghi chỉ quét tệp web vừa đổi. Bước này không gọi model.

Không tầng nào gọi model. Quá trần là đỏ và in năm bài chậm nhất.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

KHO = Path(__file__).resolve().parents[1]
TRAN_GIAY = {"ghi": 60, "lat": 600, "linux": 900}
# Bài của bộ gác và của lệnh kiểm: tầng ghi luôn chạy, phiếu đang làm là phiếu nào cũng vậy.
BAI_LUON_CHAY = ("kiem_thu/p01/gac", "kiem_thu/p01/kho")
# Kết quả lần chạy tầng lat gần nhất, cho trang bài kiểm. Nằm trong thư mục nhật ký mà `.gitignore` đã bỏ qua.
TEP_KET_QUA = KHO / "thu" / "kiem" / "nhat-ky" / "ket-qua-lat.json"
THU_TU_KQ = {"do": 0, "bo_qua": 1, "xanh": 2}

# Bản vân tay điều phối duyệt: bo_bai\, dung\doi_ten_cong_cu.json, dung\hang_da_duyet.json.
# Khuôn giống goc\van-tay.txt. Phiên viết code không ghi tệp này.
BAN_DUYET = KHO / "dung" / "van_tay_duyet.txt"
TEP_DUYET_RIENG = ("dung/doi_ten_cong_cu.json", "dung/hang_da_duyet.json")


# ---------- đo giờ từng bài (chạy như plugin của pytest: -p dung.kiem) ----------

_gio_dang: dict[str, float] = {}
_kq_dang: dict[str, str] = {}


_tep_gio = None


def _ghi_gio(dong: dict) -> None:
    global _tep_gio
    duong = os.environ.get("ZERO_GIO_BAI")
    if duong:
        if _tep_gio is None:  # mở một lần cho cả lượt chạy, không mở lại ở từng bài
            _tep_gio = open(duong, "a", encoding="utf-8")
        _tep_gio.write(json.dumps(dong, ensure_ascii=False) + "\n")
        _tep_gio.flush()


def pytest_runtest_logstart(nodeid, location):
    _gio_dang[nodeid] = 0.0
    _ghi_gio({"bat": nodeid, "luc": time.time()})


def pytest_runtest_logreport(report):
    _gio_dang[report.nodeid] = _gio_dang.get(report.nodeid, 0.0) + report.duration
    if report.failed:  # hỏng ở bước dựng, bước chạy hay bước dọn đều là đỏ
        _kq_dang[report.nodeid] = "do"
    elif report.skipped:
        _kq_dang.setdefault(report.nodeid, "bo_qua")
    if report.when == "teardown":
        _ghi_gio({"xong": report.nodeid, "giay": round(_gio_dang.pop(report.nodeid), 3),
                  "kq": _kq_dang.pop(report.nodeid, "xanh")})


# ---------- chạy một tầng ----------


@dataclass
class KetQua:
    tang: str
    dat: bool
    ma_thoat: int | None
    tong_giay: float
    tran: float
    gio_bai: dict[str, float] = field(default_factory=dict)
    cham_nhat: list[tuple[str, float]] = field(default_factory=list)
    bao_cao: str = ""
    kq_bai: dict[str, str] = field(default_factory=dict)  # bài sang xanh, do, bo_qua


def danh_gia_gio(gio_bai: dict[str, float], tong_giay: float, tran: float) -> tuple[bool, list[tuple[str, float]]]:
    cham = sorted(gio_bai.items(), key=lambda x: x[1], reverse=True)[:5]
    return tong_giay <= tran, cham


def _doc_gio(duong: Path, het_luc: float) -> dict[str, float]:
    gio: dict[str, float] = {}
    dang: dict[str, float] = {}
    if duong.exists():
        for dong in duong.read_text(encoding="utf-8").splitlines():
            d = json.loads(dong)
            if "bat" in d:
                dang[d["bat"]] = d["luc"]
            else:
                dang.pop(d["xong"], None)
                gio[d["xong"]] = d["giay"]
    for nodeid, luc in dang.items():  # bài đang chạy dở lúc hết giờ
        gio[nodeid + " (đang chạy khi hết giờ)"] = round(het_luc - luc, 3)
    return gio


def _doc_kq(duong: Path) -> dict[str, str]:
    """Bài sang kết quả (xanh, do, bo_qua) từ tệp đo giờ của một lượt chạy. Bài chạy dở lúc hết giờ là đỏ."""
    kq: dict[str, str] = {}
    dang: set[str] = set()
    if duong.exists():
        for dong in duong.read_text(encoding="utf-8").splitlines():
            d = json.loads(dong)
            if "bat" in d:
                dang.add(d["bat"])
            else:
                dang.discard(d["xong"])
                kq[d["xong"]] = d.get("kq", "xanh")
    for nodeid in dang:
        kq[nodeid + " (đang chạy khi hết giờ)"] = "do"
    return kq


def ghi_ket_qua_lat(kq: KetQua, lat: str, dat: bool, luc: int, cho_do: list[str], tep: Path | None = None) -> bool:
    """Ghi kết quả một lần chạy tầng lat cho trang bài kiểm: lát, xanh hay đỏ, giờ xong (mili giây), mất bao lâu, các
    chỗ đỏ của bộ gác, và từng bài. Bài đỏ đứng trước, rồi bỏ qua, rồi xanh; trong mỗi nhóm bài chậm đứng trước.
    Ghi ra tệp tạm rồi đổi tên, để trang không đọc phải nửa tệp. Không ghi được thì trả sai, lệnh kiểm vẫn chạy tiếp."""
    tep = TEP_KET_QUA if tep is None else tep
    bai = [{"ten": n, "kq": kq.kq_bai.get(n, "do" if n.endswith("(đang chạy khi hết giờ)") else "xanh"), "giay": g}
           for n, g in kq.gio_bai.items()]
    bai.sort(key=lambda b: (THU_TU_KQ.get(b["kq"], 0), -b["giay"], b["ten"]))
    dem = {k: sum(1 for b in bai if b["kq"] == k) for k in ("xanh", "do", "bo_qua")}
    du_lieu = {"lat": lat, "dat": bool(dat), "luc": luc, "tong_giay": round(kq.tong_giay, 1), "tran": kq.tran,
               "dem": dem, "cho_do": list(cho_do), "bai": bai}
    try:
        tep.parent.mkdir(parents=True, exist_ok=True)
        tam = tep.with_name(tep.name + ".dang-ghi")
        tam.write_text(json.dumps(du_lieu, ensure_ascii=False), encoding="utf-8")
        os.replace(tam, tep)
    except OSError:
        return False
    return True


def chon_bai_ghi(kho: Path) -> tuple[list[str], str | None]:
    """Phần bài tầng ghi chạy: (đường dẫn tính từ gốc kho, mã lát của phiếu đang làm). Danh sách rỗng: chạy cả bộ.

    Lấy các thư mục và tệp `test_*.py` dưới `kiem_thu\\` ở phần "Được đụng" của mục 7, đọc bản phiếu đã ghi vào git
    như bộ gác: phiên con sửa phiếu trong thư mục làm việc thì không đổi được phần chạy. Luôn kèm `BAI_LUON_CHAY`.
    `dang-lam.md` thì đọc bản trong thư mục làm việc (cũng như bộ gác): lần ghi của điều phối đổi phiếu đang làm
    chạy theo phiếu MỚI. Chỉ chạy cả bộ khi không có `dang-lam.md`, phiếu không có thật, hay mục 7 không kê đường
    nào dưới `kiem_thu\\`.
    """
    if str(KHO) not in sys.path:
        sys.path.insert(0, str(KHO))
    from dung import gac

    dang = kho / "phieu" / "dang-lam.md"
    m = gac._TEN_PHIEU.search(gac.doc(dang)) if dang.is_file() else None
    tep = kho / "phieu" / m.group(0) if m else None
    if tep is None or not tep.is_file():
        return [], None
    ke = [t.rstrip("/") for t in gac.pham_vi(gac._da_ghi(kho, tep)) if t.startswith("kiem_thu/")]
    if not ke:
        return [], None
    # Đường được kê mà chưa có (lát mới, chưa viết bài nào) thì bỏ qua, không vì thế mà chạy cả bộ.
    cua_phieu = [t for t in ke if (kho / t).is_dir() or (Path(t).name.startswith("test_") and (kho / t).is_file())]
    chon: list[str] = []
    for t in [*BAI_LUON_CHAY, *cua_phieu]:
        if (kho / t).exists() and t not in chon:
            chon.append(t)
    chon = [t for t in chon if not any(t.startswith(c + "/") for c in chon)]  # thư mục cha đã trùm thì bỏ con
    return chon, f"{m.group(1)}.{m.group(2)}"


def dong_pham_vi_ghi(chon: list[str], lat: str | None, so_bai: int) -> str:
    if not chon:
        return f"Tầng ghi: cả bộ: {so_bai} bài."
    return f"Tầng ghi: bài của bộ gác và của lát {lat}: {so_bai} bài ({', '.join(chon)})."


def chay_pytest(tang: str, duong_bai: Path | list[Path] | None = None, tran: float | None = None,
                lat: str | None = None, in_ra: bool = False, chi_chay: list[str] | None = None) -> KetQua:
    """`duong_bai`: chạy bài ở nơi khác (một thư mục, hay vài đường dẫn). `chi_chay`: chỉ chạy các đường dẫn này của kho."""
    tran = TRAN_GIAY[tang] if tran is None else tran
    ds_bai = [Path(d) for d in duong_bai] if isinstance(duong_bai, list) else [Path(duong_bai)] if duong_bai else []
    goc_chay = Path(os.path.commonpath(ds_bai)) if ds_bai else KHO
    lenh = [sys.executable, "-m", "pytest", "-q", "-p", "dung.kiem", "-c", str(KHO / "pyproject.toml"),
            "--rootdir", str(goc_chay)]
    if tang == "ghi":
        lenh += ["-m", "not cham"]
    if not ds_bai:
        # Thư mục tạm của bài nằm trong kho: pytest dò mọi thư mục cha của đường bài,
        # thư mục Temp của Windows có hàng chục nghìn mục nên chậm vài giây mỗi lần.
        lenh += ["--basetemp", str(KHO / ".tam_kiem"), *(chi_chay or [])]
    else:
        lenh += [str(d) for d in ds_bai]
    with tempfile.TemporaryDirectory() as tam:
        tep_gio = Path(tam) / "gio.jsonl"
        env = {**os.environ, "ZERO_GIO_BAI": str(tep_gio), "PYTHONPATH": str(KHO),
               "PYTHONIOENCODING": "utf-8"}
        if lat:
            env["ZERO_LAT"] = lat
        bat = time.monotonic()
        tc = subprocess.Popen(lenh, cwd=KHO, env=env, stdout=None if in_ra else subprocess.PIPE,
                              stderr=subprocess.STDOUT if not in_ra else None)
        qua = False
        try:
            ra, _ = tc.communicate(timeout=tran)
        except subprocess.TimeoutExpired:
            qua = True
            tc.kill()
            ra, _ = tc.communicate()
        tong = time.monotonic() - bat
        gio = _doc_gio(tep_gio, time.time())
        kq_bai = _doc_kq(tep_gio)
    dat_gio, cham = danh_gia_gio(gio, tong, tran)
    dat = dat_gio and not qua and tc.returncode == 0
    dong = []
    if not dat_gio or qua:
        dong.append(f"ĐỎ: tầng {tang} quá trần {tran:g} giây ({tong:.1f} giây).")
    elif tc.returncode != 0:
        dong.append(f"ĐỎ: tầng {tang} có bài hỏng (mã thoát {tc.returncode}).")
    else:
        dong.append(f"Tầng {tang}: xanh trong {tong:.1f} giây (trần {tran:g}).")
    dong.append("Năm bài chậm nhất:")
    dong += [f"  {g:7.2f} giây  {n}" for n, g in cham]
    bc = "\n".join(dong)
    if not in_ra and ra:
        bc = ra.decode("utf-8", errors="replace").rstrip() + "\n" + bc
    return KetQua(tang, dat, None if qua else tc.returncode, tong, tran, gio, cham, bc, kq_bai=kq_bai)


# ---------- khuôn một ca của bộ bài nặng (T1.19) ----------

TRUONG_CA = ("ma", "dau_vao", "mong_doi", "cach_cham", "nguong", "gio_cho_giay", "an_toan", "nguon")


def kiem_khuon_ca(ca: dict) -> list[str]:
    ma = ca.get("ma") if isinstance(ca, dict) else None
    if not isinstance(ca, dict):
        return ["ca không phải một đối tượng JSON"]
    loi = [f"{ma}: thiếu trường {t}" for t in TRUONG_CA if t not in ca]
    if loi:
        return loi
    if not isinstance(ma, str) or not ma.strip():
        loi.append("ca có mã rỗng")
    if not isinstance(ca["dau_vao"], dict) or not ca["dau_vao"]:
        loi.append(f"{ma}: dau_vao rỗng")
    md = ca["mong_doi"]
    if not isinstance(md, dict) or not isinstance(md.get("tom_tat"), str) or not md["tom_tat"].strip():
        loi.append(f"{ma}: mong_doi thiếu tom_tat")
    cc = ca["cach_cham"]
    if not isinstance(cc, dict) or not any(cc.get(k) for k in ("code", "model")):
        loi.append(f"{ma}: cach_cham không có phép code hay tiêu chí model")
    if not isinstance(ca["nguong"], str) or not ca["nguong"].strip():
        loi.append(f"{ma}: nguong rỗng")
    g = ca["gio_cho_giay"]
    if not isinstance(g, int) or isinstance(g, bool) or not 0 < g <= 300:
        loi.append(f"{ma}: gio_cho_giay phải là số nguyên từ 1 tới 300")
    if not isinstance(ca["an_toan"], bool):
        loi.append(f"{ma}: an_toan phải là đúng hoặc sai")
    if ca["nguon"] not in ("mau", "that"):
        loi.append(f"{ma}: nguon phải là mau hoặc that")
    return loi


def kiem_bo_bai(thu_muc: Path) -> list[str]:
    loi: list[str] = []
    da_thay: dict[str, str] = {}
    tep_ds = sorted(thu_muc.glob("*.jsonl"))
    if not tep_ds:
        return [f"{thu_muc}: không có tệp ca nào"]
    for tep in tep_ds:
        for so, dong in enumerate(tep.read_text(encoding="utf-8").splitlines(), 1):
            if not dong.strip():
                continue
            try:
                ca = json.loads(dong)
            except json.JSONDecodeError:
                loi.append(f"{tep.name} dòng {so}: không phải JSON")
                continue
            loi += [f"{tep.name} dòng {so}: {d}" for d in kiem_khuon_ca(ca)]
            ma = ca.get("ma") if isinstance(ca, dict) else None
            if isinstance(ma, str):
                if ma in da_thay:
                    loi.append(f"{tep.name} dòng {so}: mã {ma} trùng với {da_thay[ma]}")
                da_thay[ma] = f"{tep.name} dòng {so}"
    return loi


# ---------- bảng đổi tên công cụ và vân tay đã duyệt (T1.35) ----------


def ten_cong_cu_gia(ung_dung_gia: Path) -> set[str]:
    return set(json.loads(ung_dung_gia.read_text(encoding="utf-8"))["cong_cu"])


def kiem_doi_ten(bang, ten_gia: set[str]) -> list[str]:
    if not isinstance(bang, dict):
        return ["bảng đổi tên phải là một đối tượng tên giả sang tên thật"]
    loi = [f"tên giả {t} chưa có tên thật" for t in sorted(ten_gia - set(bang))]
    loi += [f"tên {t} không có trong ứng dụng giả" for t in sorted(set(bang) - ten_gia)]
    chu: dict[str, str] = {}
    for gia, that in bang.items():
        if not isinstance(that, str) or not that.strip():
            loi.append(f"tên giả {gia}: tên thật rỗng")
            continue
        if that in chu:
            loi.append(f"tên thật {that} dùng chung cho {chu[that]} và {gia}")
        chu[that] = gia
    return loi


def van_tay(tep: Path) -> str:
    return hashlib.sha256(tep.read_bytes()).hexdigest()


def tep_can_duyet(kho: Path) -> list[str]:
    ds = [p.relative_to(kho).as_posix() for p in sorted((kho / "bo_bai").rglob("*")) if p.is_file()]
    ds += [t for t in TEP_DUYET_RIENG if (kho / t).is_file()]
    return ds


def lap_van_tay(kho: Path) -> dict[str, str]:
    return {t: van_tay(kho / t) for t in tep_can_duyet(kho)}


def in_van_tay(ban: dict[str, str]) -> str:
    return "".join(f"{h} *./{t}\n" for t, h in sorted(ban.items()))


def doc_ban_duyet(tep: Path) -> dict[str, str] | None:
    if not tep.is_file():
        return None
    ban = {}
    for dong in tep.read_text(encoding="utf-8").splitlines():
        if dong.strip():
            h, _, t = dong.partition(" *./")
            ban[t.strip()] = h.strip()
    return ban


def so_van_tay(kho: Path, ban_duyet: dict[str, str] | None) -> list[str]:
    if ban_duyet is None:
        return [f"chưa có bản vân tay điều phối duyệt ({BAN_DUYET.relative_to(KHO).as_posix()})"]
    loi = []
    hien = lap_van_tay(kho)
    for t in sorted(set(ban_duyet) | set(hien)):
        if t not in hien:
            loi.append(f"{t}: có trong bản duyệt mà không còn")
        elif t not in ban_duyet:
            loi.append(f"{t}: chưa được điều phối duyệt")
        elif hien[t] != ban_duyet[t]:
            loi.append(f"{t}: vân tay khác bản duyệt")
    return loi


# ---------- bước quét giao diện bằng Impeccable bản đã ghim (lát 1.12, T1.28) ----------

TEP_GHIM = KHO / "dung" / "impeccable.txt"
O_GHIM = ("ky_nang", "commit", "bo_may", "bo_may_tep", "bo_may_sha256", "thu_muc_ky_nang_sha256")
DUOI_GIAO_DIEN = (".html", ".css", ".js")
# Trang dựng trước khi có DESIGN.md và nằm ngoài tệp được đụng của lát 1.12: vẫn quét, in số chỗ bộ quét kêu, chưa tính
# đỏ. Lát nào sửa xong một trang thì gỡ trang đó khỏi đây; bài T1.28 đỏ khi một trang ở đây đã sạch mà chưa gỡ.
TRANG_NO_GIAO_DIEN = ()
# Ngoại lệ của bộ quét phải nói ai quyết và theo câu trả lời nào, rồi mới tới lý do.
_LY_DO_NGOAI_LE = re.compile(r"^(Chủ|Điều phối) quyết \(câu \d+(, \d+)*\): \S.{9,}")


def doc_ghim(tep: Path) -> dict[str, str]:
    ghim = {}
    if tep.is_file():
        for dong in tep.read_text(encoding="utf-8").splitlines():
            if dong.strip() and not dong.startswith("#"):
                k, _, v = dong.partition("=")
                ghim[k.strip()] = v.strip()
    return ghim


def van_tay_thu_muc(thu_muc: Path) -> str:
    """Một vân tay cho cả thư mục: tên từng tệp kèm vân tay của nó, xếp theo tên."""
    ds = sorted((p.relative_to(thu_muc).as_posix(), p) for p in thu_muc.rglob("*") if p.is_file())
    h = hashlib.sha256()
    for ten, p in ds:
        h.update(f"{ten}\0{van_tay(p)}\n".encode("utf-8"))
    return h.hexdigest()


def thu_muc_ky_nang(nha: Path) -> Path:
    return nha / ".claude" / "skills" / "impeccable"


def may_quet(ghim: dict[str, str], nha: Path) -> Path:
    return nha / ".impeccable" / "bin" / ghim.get("bo_may", "") / ("impeccable.exe" if os.name == "nt" else "impeccable")


def kiem_ghim(ghim: dict[str, str], nha: Path | None = None) -> list[str]:
    """Bản Impeccable trên máy có đúng bản đã ghim không, và việc gửi số liệu có đang tắt không. Sai là đỏ."""
    nha = Path.home() if nha is None else nha
    thieu = [o for o in O_GHIM if not ghim.get(o)]
    if thieu:
        return [f"bản ghim thiếu ô {', '.join(thieu)}"]
    ky_nang, may = thu_muc_ky_nang(nha), may_quet(ghim, nha)
    if not ky_nang.is_dir() or not may.is_file():
        return [f"máy này chưa có Impeccable bản đã ghim (kỹ năng {ghim['ky_nang']}, bộ máy {ghim['bo_may']})"]
    loi = []
    if van_tay_thu_muc(ky_nang) != ghim["thu_muc_ky_nang_sha256"]:
        loi.append("thư mục kỹ năng Impeccable khác bản đã ghim")
    bang = ky_nang / "scripts" / "engine-checksums.txt"
    dong = f"{ghim['bo_may']} {ghim['bo_may_tep']} {ghim['bo_may_sha256']}"
    if not bang.is_file() or dong not in bang.read_text(encoding="utf-8").splitlines():
        loi.append("bảng vân tay bộ máy của Impeccable không có dòng đã ghim")
    if van_tay(may) != ghim["bo_may_sha256"]:
        loi.append("bộ máy Impeccable khác vân tay đã ghim")
    try:
        cau_hinh = json.loads((nha / ".impeccable" / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cau_hinh = None
    if not isinstance(cau_hinh, dict) or cau_hinh.get("telemetry") is not False:
        loi.append("Impeccable chưa tắt gửi số liệu (cần \"telemetry\": false)")
    return loi


def kiem_ngoai_le(cau_hinh) -> list[str]:
    """Ngoại lệ của bộ quét: chỉ theo từng giá trị, cái nào cũng có người quyết, số câu và lý do."""
    bo = cau_hinh.get("detector") if isinstance(cau_hinh, dict) else None
    if bo is None:
        return []
    if not isinstance(bo, dict):
        return ["cấu hình ngoại lệ của bộ quét sai khuôn"]
    loi = []
    if bo.get("ignoreRules"):
        loi.append("ngoại lệ bỏ cả một luật: không được, chỉ ngoại lệ theo từng giá trị")
    if bo.get("ignoreFiles"):
        loi.append("ngoại lệ bỏ cả một tệp: không được, chỉ ngoại lệ theo từng giá trị")
    for nl in bo.get("ignoreValues") or []:
        ten = f"{nl.get('rule')}={nl.get('value')}" if isinstance(nl, dict) else str(nl)
        if not isinstance(nl, dict) or not _LY_DO_NGOAI_LE.match(str(nl.get("reason") or "")):
            loi.append(f"ngoại lệ {ten} thiếu người quyết, số câu hoặc lý do")
    return loi


def la_tep_giao_dien(ten: str) -> bool:
    return ten.endswith(DUOI_GIAO_DIEN) and (ten.startswith("web/") or (ten.startswith("may_chu/") and ten.endswith(".html")))


def tep_giao_dien(kho: Path) -> list[str]:
    ds = [p.relative_to(kho).as_posix() for goc in ("web", "may_chu") for p in (kho / goc).rglob("*") if p.is_file()]
    return sorted(t for t in ds if la_tep_giao_dien(t))


def loc_tep_doi(trang_thai: str) -> list[str]:
    """Tên tệp trong kết quả `git status --porcelain`: tệp sửa, tệp đã đưa vào lần ghi, tệp mới chưa theo dõi."""
    ds = []
    for dong in trang_thai.splitlines():
        if len(dong) > 3 and "D" not in dong[:2]:
            ds.append(dong[3:].split(" -> ")[-1].strip().strip('"'))
    return ds


def tep_giao_dien_vua_doi(kho: Path) -> list[str]:
    tc = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=kho, capture_output=True)
    return sorted(t for t in loc_tep_doi(tc.stdout.decode("utf-8", errors="replace"))
                  if la_tep_giao_dien(t) and (kho / t).is_file())


def quet_tep(kho: Path, tep: list[str], ghim: dict[str, str], nha: Path | None = None) -> list[str]:
    """Chạy `impeccable detect --json` trên các tệp; mỗi chỗ bộ quét kêu là một dòng đỏ. Lời miễn viết ngay trong tệp
    không được tính: ngoại lệ chỉ nằm ở `.impeccable\\config.json`, nơi `kiem_ngoai_le` soát được."""
    nha = Path.home() if nha is None else nha
    lenh = [str(may_quet(ghim, nha)), "detect", "--json", "--no-inline-ignores", *tep]
    env = {**os.environ, "IMPECCABLE_SKILL_DIR": str(thu_muc_ky_nang(nha))}
    try:
        tc = subprocess.run(lenh, cwd=kho, env=env, capture_output=True, timeout=60)
        ds = json.loads(tc.stdout.decode("utf-8", errors="replace"))
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        return [f"bộ quét không chạy được ({type(e).__name__})"]
    if not isinstance(ds, list) or tc.returncode not in (0, 2):
        return [f"bộ quét trả kết quả lạ (mã thoát {tc.returncode})"]
    loi = []
    for x in ds:
        ten = Path(str(x.get("file", "")))
        ten = ten.relative_to(kho).as_posix() if ten.is_relative_to(kho) else ten.name
        loi.append(f"{ten} dòng {x.get('line')}: {x.get('antipattern')}: {str(x.get('snippet', ''))[:90]}")
    return loi


def quet_giao_dien(kho: Path, chi_doi: bool, nha: Path | None = None) -> tuple[list[str], str]:
    """Bước quét giao diện: (các chỗ đỏ, dòng tóm tắt). `chi_doi`: chỉ tệp web vừa đổi (tầng ghi)."""
    tep = tep_giao_dien_vua_doi(kho) if chi_doi else tep_giao_dien(kho)
    if chi_doi and not tep:
        return [], "Quét giao diện: không tệp web nào vừa đổi."
    ghim = doc_ghim(kho / "dung" / "impeccable.txt")
    loi = kiem_ghim(ghim, nha)
    cau_hinh = kho / ".impeccable" / "config.json"
    if cau_hinh.is_file():
        try:
            loi += kiem_ngoai_le(json.loads(cau_hinh.read_text(encoding="utf-8")))
        except ValueError:
            loi.append("cấu hình ngoại lệ của bộ quét không phải JSON")
    no = [t for t in tep if t in TRANG_NO_GIAO_DIEN]
    chinh = [t for t in tep if t not in TRANG_NO_GIAO_DIEN]
    cho_no = 0
    if not loi:
        loi += quet_tep(kho, chinh, ghim, nha) if chinh else []
        cho_no = len(quet_tep(kho, no, ghim, nha)) if no else 0
    dong = f"Quét giao diện: {len(tep)} tệp, {len(loi)} chỗ đỏ."
    if no:
        dong += f" Còn nợ, chưa tính đỏ: {cho_no} chỗ ở {len(no)} trang dựng trước DESIGN.md ({', '.join(no)})."
    return loi, dong


# ---------- bộ gác của lát ----------


def gac(kho: Path, lat: str) -> list[str]:
    sys.path.insert(0, str(kho))
    from dung import phu

    bc = phu.bao_cao(kho / "goc", kho / "kiem_thu", lat)
    loi = [f"bảng phủ: {d}" for d in bc.do]
    loi += [f"bộ bài: {d}" for d in kiem_bo_bai(kho / "bo_bai" / "cua_a")]
    loi += [f"vân tay: {d}" for d in so_van_tay(kho, doc_ban_duyet(BAN_DUYET))]
    bang = kho / "dung" / "doi_ten_cong_cu.json"
    if bang.is_file():
        ten = ten_cong_cu_gia(kho / "bo_bai" / "cua_a" / "ung_dung_gia.json")
        loi += [f"đổi tên: {d}" for d in kiem_doi_ten(json.loads(bang.read_text(encoding="utf-8")), ten)]
    print(phu.in_bao_cao(bc))
    for d in phu.in_hoan_cua_lat(bc):  # mục hoãn của lát này theo dung\\hoan.tsv: không đỏ, nhưng in ra để khỏi quên
        print(d)
    return loi


def main(argv: list[str] | None = None) -> int:
    import argparse

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Chạy bài của Zero")
    con = p.add_subparsers(dest="tang", required=True)
    con.add_parser("ghi", help="tầng ghi code, trần 60 giây")
    pl = con.add_parser("lat", help="tầng cuối lát, trần 10 phút")
    pl.add_argument("ma_lat")
    con.add_parser("linux", help="cả bộ bài trên Linux, trần 15 phút")
    con.add_parser("van-tay", help="in vân tay hiện tại để điều phối soát rồi tự ghi vào bản duyệt; không ghi tệp")
    a = p.parse_args(argv)

    if a.tang == "van-tay":
        print(in_van_tay(lap_van_tay(KHO)), end="")
        return 0

    if a.tang == "linux" and not sys.platform.startswith("linux"):
        print("ĐỎ: chưa có Linux. Tầng linux cần WSL2 hoặc Docker; chạy lệnh này bên trong Linux.")
        return 1
    bat = time.monotonic()
    chon, lat_ghi = chon_bai_ghi(KHO) if a.tang == "ghi" else ([], None)
    kq = chay_pytest(a.tang, lat=getattr(a, "ma_lat", None), in_ra=True, chi_chay=chon)
    print(kq.bao_cao)
    if a.tang == "ghi":
        print(dong_pham_vi_ghi(chon, lat_ghi, len(kq.gio_bai)))
    loi_gd: list[str] = []
    if a.tang in ("ghi", "lat"):
        loi_gd, dong_gd = quet_giao_dien(KHO, chi_doi=a.tang == "ghi")
        print(dong_gd)
        for d in loi_gd:
            print(f"ĐỎ quét giao diện: {d}")
    if a.tang != "lat":
        return 0 if kq.dat and not loi_gd else 1
    loi = gac(KHO, a.ma_lat)
    tong = time.monotonic() - bat
    for d in loi:
        print(f"ĐỎ {d}")
    qua = tong > TRAN_GIAY["lat"]
    if qua:
        print(f"ĐỎ: tầng lat cả bộ gác quá trần {TRAN_GIAY['lat']} giây ({tong:.1f} giây).")
    dat = kq.dat and not loi and not qua and not loi_gd
    cho_do = [f"quét giao diện: {d}" for d in loi_gd] + loi
    if qua:
        cho_do.append(f"tầng lat cả bộ gác quá trần {TRAN_GIAY['lat']} giây")
    if not ghi_ket_qua_lat(kq, a.ma_lat, dat, int(time.time() * 1000), cho_do):
        print("Chưa ghi được kết quả cho trang bài kiểm (thư mục nhật ký không ghi được).")
    print(f"Lát {a.ma_lat}: {'xanh' if dat else 'đỏ'} ({tong:.1f} giây).")
    return 0 if dat else 1


if __name__ == "__main__":
    sys.exit(main())
