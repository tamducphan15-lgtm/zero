"""Sinh phiếu việc từ bản gốc: chép phần trích đúng từng chữ, không gõ lại.

`uv run dung\\phieu.py 2.1`: phiếu đã có thì chép lại mục 4 (câu trả lời) và mục 5 (đoạn Nguyên lý) từ
`goc\\`, chép lại từng dòng danh mục ở mục 6 từ `goc\\tinh-nang\\`, giữ nguyên các mục điều phối viết; chưa có thì dựng phiếu mới đủ 11 mục từ dòng của lát trong
`goc\\danh-sach-lat.md`. Trích câu có dấu `[Đã sửa hoặc làm rõ ở câu N]` thì tự kèm câu N. Sinh xong
chạy bộ gác của phiếu (khuôn, câu trích, dòng danh mục, số mục); đỏ thì không ghi tệp.
`--xem` chỉ in ra, không ghi.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

KHO = Path(__file__).resolve().parents[1]
if str(KHO) not in sys.path:
    sys.path.insert(0, str(KHO))

from dung import gac  # noqa: E402


def dong_cau(goc: Path) -> dict[int, list[str]]:
    """Số câu sang các dòng của câu đó trong phong-van.md (dòng đầu và các dòng thụt vào ngay sau)."""
    cau: dict[int, list[str]] = {}
    dang: list[str] | None = None
    for dong in gac.doc(goc / "phong-van.md").split("\n"):
        m = re.match(r"(\d+)\. ", dong)
        if m:
            dang = cau.setdefault(int(m.group(1)), [])
            dang = dang if not dang else None  # số lặp lại ở chỗ khác: giữ câu gặp trước
        elif not (dang is not None and dong[:1] in (" ", "\t") and dong.strip()):
            dang = None
        if dang is not None:
            dang.append(dong.translate(gac.GACH))
    return cau


def cau_kem(goc: Path, ds: list[int]) -> list[int]:
    """Thêm mọi câu N mà câu được trích ghi `[Đã sửa hoặc làm rõ ở câu N]`, cho tới khi hết."""
    cau = dong_cau(goc)
    du, cho = set(), list(ds)
    while cho:
        so = cho.pop()
        if so in du:
            continue
        if so not in cau:
            raise KeyError(f"phong-van.md không có câu {so}")
        du.add(so)
        m = gac._DA_SUA.search(cau[so][0])
        cho += [int(n) for n in re.findall(r"\d+", m.group(1))] if m else []
    return sorted(du)


def _trich(dong_ds: list[str]) -> str:
    return "\n".join("> " + d if d else ">" for d in dong_ds)


def muc_4(goc: Path, ds: list[int]) -> str:
    cau = dong_cau(goc)
    return "\n\n".join(_trich(cau[so]) for so in cau_kem(goc, ds))


def trich_nguyen_ly(goc: Path, ma: str) -> list[str]:
    """P, F: từ dòng đầu mục tới trước đầu mục kế. C a.b: quyết định thiết kế số b của cấu thành C a."""
    dong = gac.doc(goc / "nguyen-ly-ban-goc.md").translate(gac.GACH).split("\n")

    def tim(mau: str, tu: int = 0) -> int:
        for i in range(tu, len(dong)):
            if re.match(mau, dong[i]):
                return i
        raise KeyError(f"nguyen-ly-ban-goc.md không có {ma}")

    m = re.fullmatch(r"C(\d+)\.(\d+)", ma)
    if m:
        bat = tim(rf"{m.group(2)}\. ", tim(r"### Các quyết định thiết kế", tim(rf"## C{m.group(1)}\. ")))
        dung = r"\d+\. |#|\s*$"
    else:
        bat, dung = tim(rf"#{{2,3}} {re.escape(ma)}\. "), r"#"
    het = bat + 1
    while het < len(dong) and not re.match(dung, dong[het]):
        het += 1
    while not dong[het - 1].strip():
        het -= 1
    return dong[bat:het]


def muc_5(goc: Path, ds_ma: list[str]) -> str:
    return "\n\n".join(f"**{ma}**\n\n{_trich(trich_nguyen_ly(goc, ma))}" for ma in ds_ma)


DAU_MUC_6 = ("Nguyên văn dòng danh mục của Javis cũ, script chép. Mọi chi tiết trong dòng đều phải có chỗ trong lát này, "
             "hoặc ghi vào bàn giao vì sao không. Chỗ nào trái câu trả lời ở mục 4 thì theo câu trả lời; trái Nguyên lý "
             "thì theo Nguyên lý. Dòng này mô tả Javis cũ, không phải thiết kế mới: tên hàm, tên tệp ở đó chỉ để tham khảo.")
DAU_BANG_6 = ("| Mã | Cỡ | Tính năng | Nó làm gì, giới hạn và mặc định thật | Trạng thái | Nơi trong code |\n"
              "|---|---|---|---|---|---|")
KHONG_MA = "Không có mã: đây là nền cho các lát sau, hoặc thứ Javis cũ chưa có."


def muc_6(goc: Path, lat: str, than_cu: str = "") -> str | None:
    """Mục 6 với dòng của từng mã LỚN, NHỎ của lát chép nguyên văn từ `goc\\tinh-nang`. Lát không có mã: None.

    Phiếu đã có bảng thì giữ chữ ngoài bảng và thứ tự dòng, thay từng dòng bằng nguyên văn, bỏ mã thừa,
    thêm mã thiếu vào cuối bảng. Chưa có bảng thì dựng mới.
    """
    can = [m for m, _, _ in gac.ma_cua_lat(goc, lat)]
    if not can:
        return None
    dm = gac.dong_danh_muc(goc)
    thieu = [m for m in can if m not in dm]
    if thieu:
        raise KeyError(f"goc/tinh-nang không có dòng của mã {', '.join(thieu)}")
    ra, da, cuoi = [], [], None
    for dong in than_cu.strip("\n").split("\n"):
        m = gac._DONG_MA.match(dong)
        if not m:
            ra.append(dong)
        elif m.group(1) in can and m.group(1) not in da:
            ra.append(dm[m.group(1)])
            da.append(m.group(1))
            cuoi = len(ra)
    if cuoi is None:
        return DAU_MUC_6 + "\n\n" + DAU_BANG_6 + "\n" + "\n".join(dm[m] for m in can)
    ra[cuoi:cuoi] = [dm[m] for m in can if m not in da]
    return "\n".join(ra)


def _thay_than(van: str, so: int, than: str) -> str:
    dau = list(gac._DAU_MUC.finditer(van))
    for i, m in enumerate(dau):
        if int(m.group(1)) == so:
            het = dau[i + 1].start() if i + 1 < len(dau) else len(van)
            return van[:m.end()] + "\n\n" + than + "\n\n" + van[het:]
    raise KeyError(f"phiếu không có mục {so}")


def _ten_tep(lat: str, ten: str) -> str:
    khong_dau = unicodedata.normalize("NFD", ten.lower().replace("đ", "d"))
    khong_dau = "".join(c for c in khong_dau if not unicodedata.combining(c))
    return f"phieu-{lat.replace('.', '-')}-{re.sub(r'[^a-z0-9]+', '-', khong_dau).strip('-')}.md"


def _phieu_moi(goc: Path, lat: str, o: list[str]) -> str:
    bai = "\n".join(f"- {b}: (điều phối viết)" for b in re.findall(r"T\d+\.\d+", o[6])) or "- (điều phối viết)"
    than = {
        1: "(Điều phối viết.)", 2: "- (Điều phối viết.)", 3: "1. (Điều phối viết.)",
        4: muc_4(goc, gac.cau_cua_dong(o)), 5: muc_5(goc, gac.nguyen_ly_cua_dong(o)),
        6: muc_6(goc, lat) or KHONG_MA,
        7: "**Được đụng**\n- (điều phối viết)\n\n**Được đọc**\n- (điều phối viết)\n\nCần tệp khác thì dừng và ghi vào bàn giao.",
        8: f"{bai}\n- Mọi bài nhanh của các lát trước vẫn xanh.\n\nLệnh: `uv run dung\\kiem.py lat {lat}`. Viết bài trước, "
           "cho thấy nó đỏ, rồi mới viết code. Không sửa bài cho dễ. Mỗi bài mang nhãn mã bài, lát, mã tính năng, câu.",
        9: "- Không đổi nội dung bản gốc.\n- Không đụng `goc\\`, `bo_bai\\`, `D:\\Javis`, bộ não thật, khoá thật.",
        10: "Phiên điều phối chép nguyên văn bàn giao của lát trước vào đây trước khi mở phiên. Chưa có thì không mở.",
        11: "Phiên con điền khi dừng, dù xong hay chưa:\n- Đã làm, kèm tệp:\n- Bài xanh, bài đỏ, lệnh chạy lại:\n"
            "- Chưa làm:\n- Còn nghi ngờ, hợp đồng muốn đổi:\n- Bước kế tiếp:\n- Số lần gọi công cụ và mức đầy lúc dừng:",
    }
    dau = (f"# Phiếu việc {lat}: {o[1]}\n\nMột phiên mới, chỉ làm phiếu này. Tới 60% mức đầy thì ghi mục 11 rồi dừng. "
           "Phần trích ở mục 4 và 5 do script chép từ bản gốc, không sửa. Đọc theo thứ tự: phiếu này, rồi "
           "`goc\\goc-ky-thuat.md`.\n\n")
    return dau + "\n\n".join(f"## {so}. {ten}\n\n{than[so]}" for so, ten in gac.TEN_MUC.items()) + "\n"


def sinh(kho: Path, lat: str) -> tuple[str, list[str]]:
    """Trả (chữ của phiếu, lỗi của bộ gác trên phiếu đó). Không ghi tệp."""
    goc, thu_muc = kho / "goc", kho / "phieu"
    o = gac.dong_lat(goc, lat)
    if o is None:
        raise KeyError(f"danh-sach-lat.md không có dòng đủ 8 cột cho lát {lat}")
    tep = gac.tep_phieu(thu_muc, lat)
    if tep is None:
        van = _phieu_moi(goc, lat, o)
    else:
        van = gac.doc(tep)
        muc = gac.tach_muc(van)
        da_trich = [so for so in map(gac._so_cau, gac.doan_trich(muc.get(4, ("", ""))[1])) if so]
        nguyen_ly = re.findall(r"^\*\*([PCF]\d+(?:\.\d+)?)\*\*$", muc.get(5, ("", ""))[1], re.M)
        van = _thay_than(van, 4, muc_4(goc, sorted(set(da_trich) | set(gac.cau_cua_dong(o)))))
        van = _thay_than(van, 5, muc_5(goc, nguyen_ly or gac.nguyen_ly_cua_dong(o)))
        m6 = muc_6(goc, lat, muc.get(6, ("", ""))[1])
        if m6 is not None:
            van = _thay_than(van, 6, m6)
    return van, gac.kiem_van_phieu(van, lat, thu_muc, goc)


def main(argv: list[str] | None = None) -> int:
    import argparse

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Sinh phiếu việc từ bản gốc")
    p.add_argument("ma_lat")
    p.add_argument("--xem", action="store_true", help="chỉ in phiếu ra, không ghi tệp")
    a = p.parse_args(argv)
    try:
        van, loi = sinh(KHO, a.ma_lat)
    except KeyError as e:
        print(f"ĐỎ {e.args[0]}")
        return 1
    for d in loi:
        print(f"ĐỎ {d}")
    if a.xem:
        print(van, end="")
    elif not loi:
        tep = gac.tep_phieu(KHO / "phieu", a.ma_lat) or KHO / "phieu" / _ten_tep(a.ma_lat, gac.dong_lat(KHO / "goc", a.ma_lat)[1])
        if tep.is_file() and b"\r\n" in tep.read_bytes():
            van = van.replace("\n", "\r\n")  # giữ kiểu xuống dòng của tệp đang có
        tep.write_bytes(van.encode("utf-8"))
        print(f"Đã ghi {tep.relative_to(KHO).as_posix()}.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
