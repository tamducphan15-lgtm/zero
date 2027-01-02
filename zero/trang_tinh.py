"""Tệp của trang web. Trong trang gốc, địa chỉ mỗi tệp JS và CSS mang dấu của chính nội dung tệp (`?v=`), nên trình duyệt giữ mãi, mở lần sau không hỏi lại tệp nào. Tệp đổi thì dấu đổi: sang bản mới là trang tự nạp đúng tệp mới, tệp không đổi thì khỏi tải lại.
Mã trong `web/` vẫn viết `import "./goi.js"` như thường: bảng `importmap` ở đầu trang dịch sang địa chỉ có dấu. Trang gốc cũng gọi trước mọi tệp màn đầu cần, để trình duyệt tải một lượt thay vì mở tệp này mới biết tệp kia."""

import gzip
import hashlib
import json
import mimetypes
import os
import re
from pathlib import Path

from fastapi import Request
from fastapi.responses import Response

WEB = Path(__file__).resolve().parent.parent / "web"
KIEU = {".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".woff2": "font/woff2"}
GIU_MAI, HOI_LAI = "public, max-age=31536000, immutable", "no-cache"
_NAP = re.compile(r"""^(?:import|export)\b[^;"'()]*["'](\.{1,2}/[^"']+\.js)["']""", re.M)
_nho: dict[str, tuple] = {}  # đường tệp -> (giờ sửa và cỡ, dấu, nội dung)
_trang: tuple = (None, "")


def _doc(tep: str, st: os.stat_result) -> tuple[str, bytes]:
    moc = (st.st_mtime_ns, st.st_size)
    if (cu := _nho.get(tep)) and cu[0] == moc:
        return cu[1:]
    du = Path(tep).read_bytes()
    _nho[tep] = moc, hashlib.sha256(du).hexdigest()[:12], du
    return _nho[tep][1:]


_da_nen: dict[str, tuple[str, bytes]] = {}  # đường tệp -> (dấu, nội dung đã nén)


def _nen(tep: str, dau: str, du: bytes) -> bytes:
    if (cu := _da_nen.get(tep)) and cu[0] == dau:
        return cu[1]
    _da_nen[tep] = dau, gzip.compress(du, 6)
    return _da_nen[tep][1]


def _hinh_co_dau(chu: str) -> str:
    """Địa chỉ mỗi hình trong `chu` mang dấu của nội dung hình. Chrome, Edge chỉ xét lại logo của ứng dụng đã cài khi địa chỉ đổi: hình mới ở địa chỉ cũ thì máy người dùng giữ logo cũ mãi."""

    def thay(k: re.Match) -> str:
        tep = WEB / k[1]
        return f"{k[0]}?v={_doc(str(tep), tep.stat())[0]}" if tep.is_file() else k[0]

    return re.sub(r'(?<=")/web/([^"?]+\.(?:png|svg))(?=")', thay, chu)


def tra(duong: str, yc: Request) -> Response | None:
    tep = (WEB / duong).resolve()
    if not tep.is_relative_to(WEB) or not tep.is_file():
        return None
    dau, du = _doc(str(tep), tep.stat())
    if tep.name == "manifest.json":
        du = _hinh_co_dau(du.decode("utf-8")).encode()
        dau = hashlib.sha256(du).hexdigest()[:12]
    # Địa chỉ mang dấu của bản khác với tệp đang nằm trên đĩa (đang cập nhật, trang của bản cũ) thì đừng để trình duyệt giữ. Phông đổi nội dung thì đổi tên tệp
    giu = tep.suffix == ".woff2" or yc.query_params.get("v") == dau
    chung = {"Cache-Control": GIU_MAI if giu else HOI_LAI, "ETag": f'"{dau}"'}
    if yc.headers.get("if-none-match", "").removeprefix("W/") == chung["ETag"]:
        return Response(status_code=304, headers=chung)
    if tep.suffix in (".js", ".css") and "gzip" in yc.headers.get(
        "accept-encoding", ""
    ):  # mở từ điện thoại qua mạng: nhẹ còn chừng một phần ba
        du, chung = _nen(str(tep), dau, du), chung | {"Content-Encoding": "gzip", "Vary": "Accept-Encoding"}
    return Response(du, media_type=KIEU.get(tep.suffix) or mimetypes.guess_type(tep.name)[0] or "application/octet-stream", headers=chung)


def _quet(tm: Path):
    for x in os.scandir(tm):
        if x.is_dir():
            yield from _quet(x.path)
        elif x.name.endswith((".js", ".css", ".html")):
            yield x.path, x.stat()


def trang_goc() -> str:
    """`index.html` đã gắn dấu, kèm bảng dịch địa chỉ, kiểu dáng của từng mảng và lời gọi trước cho mọi tệp màn đầu cần."""
    global _trang
    ds = sorted(_quet(WEB))
    moc = [(t, s.st_mtime_ns, s.st_size) for t, s in ds]
    if _trang[0] == moc:
        return _trang[1]
    tep = {"/web/" + Path(t).relative_to(WEB).as_posix(): _doc(t, s) for t, s in ds}
    dia = {d: f"{d}?v={dau}" for d, (dau, _) in tep.items()}
    can, doi = [], ["/web/js/chinh.js", *(d for d in dia if re.fullmatch(r"/web/js/mang/[^/]+\.js", d))]
    while doi:
        if (d := doi.pop(0)) not in can and d in tep:
            can.append(d)
            doi += [os.path.normpath(f"{d}/../{x}").replace("\\", "/") for x in _NAP.findall(tep[d][1].decode("utf-8"))]
    chu = re.sub(r'(?<=")/web/[^"?]+\.(?:js|css)(?=")', lambda k: dia.get(k[0], k[0]), tep["/web/index.html"][1].decode("utf-8"))
    dau_trang = [
        f'<script type="importmap">{json.dumps({"imports": {d: x for d, x in dia.items() if d.endswith(".js")}}, separators=(",", ":"))}</script>',
        *(f'<link rel="stylesheet" href="{x}">' for d, x in dia.items() if re.fullmatch(r"/web/mang/[^/]+\.css", d)),
        *(f'<link rel="modulepreload" href="{dia[d]}">' for d in can),
    ]
    _trang = moc, _hinh_co_dau(chu).replace("</head>", "\n".join(dau_trang) + "\n</head>", 1)
    return _trang[1]
