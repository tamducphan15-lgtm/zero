"""API tự khai: tài liệu OpenAPI, Swagger hay vài lệnh curl mẫu thành công cụ dùng được ở mọi máy trả lời. Khoá chỉ chèn vào lúc gọi, không bao giờ nằm trong công cụ hay lời dẫn.

Bản khai (cột `dong_lenh`): {truyen: "api", goc, viec: [{ten, mo_ta, cach, duong, vao: [{ten, o, khuon, can, san, gui}], kieu_than, doc, rieng}], khoa: [{o, ten, khoa, mien}], dau: {...}}
`o` của tham số: path, query, header, body, than (cả thân); `gui` là tên thật trên đường gửi, khi khác `ten`. `o` của khoá: header, query, bearer, basic, cap (đổi client_id, client_secret lấy token), goc (tên miền của cửa hàng, điền vào chỗ trống trong `goc`, chỉ nhận tên miền con của `mien`).
`doc`: việc chỉ xem dù hãng bắt gọi bằng POST. `ton_tien`: việc làm phát sinh tiền thật, như lên vận đơn, nên nấc nào cũng hỏi. `rieng`: việc Zero tự làm, xem `_ma_qr`."""

import base64
import json
import re
import shlex
import time
import unicodedata
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlencode, urljoin, urlsplit

import httpx
import mcp.types as mt
import yaml

from . import goi_web, hinh_ung_dung, ket_noi, kho_ung_dung, quyen
from .loi import Loi

CHO, TRAN_CHU, TRAN_TAI_LIEU = 60, 2_000_000, 20_000_000
CACH = ("get", "post", "put", "patch", "delete")
_TEN_KHOA = re.compile(
    r"^(?:authorization|cookie|(?:[\w-]*[-_])?(?:api[-_]?key|access[-_]?token|token|secret|password|passwd|auth|key|sign|signature)|apikey|accesstoken)$",
    re.I,
)
_CHO_TIM = (
    "openapi.json",
    "swagger.json",
    "v3/api-docs",
    "v2/api-docs",
    "openapi.yaml",
    "swagger/v1/swagger.json",
    "api-json",
    "api/openapi.json",
    "docs/openapi.json",
)
TEN_BASIC = ("Tên đăng nhập", "Mật khẩu")
_token: dict[tuple, tuple[str, float]] = {}


# ---------- nhận ra và đọc ----------
def la_mau(chu: str) -> bool:
    """Lệnh curl mẫu, hoặc nguyên một tài liệu OpenAPI dán vào."""
    return bool(
        re.search(r"^\s*\$?\s*curl(?:\.exe)?\s", chu, re.M)
        or re.match(r"\s*\{\s*\"(?:openapi|swagger)\"\s*:|\s*(?:openapi|swagger)\s*:\s*['\"]?\d", chu)
    )


def tu_chu(chu: str) -> dict:
    return tu_curl(chu) if re.search(r"^\s*\$?\s*curl", chu, re.M) else tu_openapi(_phan_tich(chu), "")


async def tim(url: str) -> dict | None:
    """Địa chỉ này là tài liệu OpenAPI, hay trang tài liệu có dẫn tới một bản. Trống là không thấy."""
    async with goi_web.khach(
        timeout=30, follow_redirects=True, headers={"Accept": "application/json, application/yaml, text/html;q=0.8, */*;q=0.5"}
    ) as k:

        async def lay(d: str) -> tuple[dict | None, str, str]:
            try:
                tra = await k.get(d)
            except httpx.HTTPError:
                return None, "", d
            if not tra.is_success or len(tra.content) > TRAN_TAI_LIEU:
                return None, "", d
            try:
                j = (
                    _phan_tich(tra.text)
                    if "html" not in tra.headers.get("content-type", "") and "javascript" not in tra.headers.get("content-type", "")
                    else None
                )
            except Loi:
                j = None
            return j, tra.text, str(tra.url)

        j, chu, that = await lay(url)
        if j:
            return tu_openapi(j, that)
        if not chu:
            return None
        nguon = [chu]
        for js in re.findall(r"src=[\"']([^\"']*(?:swagger-initializer|swagger|init)[^\"']*\.js)[\"']", chu)[:3]:
            nguon.append((await lay(urljoin(that, js)))[1])
        dan = [
            m
            for n in nguon
            for m in re.findall(
                r"(?:spec-?url|data-url|url|href)[\"']?\s*[:=]\s*[\"']([^\"']+?(?:\.json|\.ya?ml|api-docs[^\"']*|openapi[^\"'./]*))[\"']",
                n,
                re.I,
            )
        ]
        goc = that if that.endswith("/") else that.rsplit("/", 1)[0] + "/"
        for d in list(
            dict.fromkeys([*(urljoin(that, m) for m in dan), *(urljoin(g, c) for g in (goc, urljoin(that, "/")) for c in _CHO_TIM)])
        )[:22]:
            if "petstore.swagger.io" in d and "petstore" not in url:  # mẫu có sẵn trong Swagger UI
                continue
            if (kq := (await lay(d)))[0]:
                return tu_openapi(kq[0], kq[2])
    return None


def _phan_tich(chu: str) -> dict:
    try:
        j = json.loads(chu)
    except ValueError:
        try:
            j = yaml.load(chu, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        except yaml.YAMLError:
            j = None
    if not isinstance(j, dict) or not ({"openapi", "swagger"} & j.keys()) or not isinstance(j.get("paths"), dict):
        raise Loi("Đoạn này không phải tài liệu OpenAPI.", "Tài liệu OpenAPI có chữ openapi hoặc swagger ở đầu và có phần paths.")
    return j


# ---------- OpenAPI ----------
def tu_openapi(d: dict, nguon: str) -> dict:
    goc = _goc(d, nguon)
    if not goc:
        raise Loi(
            "Tài liệu này không ghi địa chỉ máy chủ của API.",
            "Dán địa chỉ mạng của tài liệu thay vì dán nội dung, hoặc dán một lệnh curl mẫu.",
        )
    viec, da_co = [], set()
    for duong, muc in d["paths"].items():
        if not isinstance(muc, dict):
            continue
        for cach in CACH:
            if isinstance(o := muc.get(cach), dict) and not o.get("deprecated"):
                viec.append(_mot_viec(d, duong, cach, o, muc.get("parameters") or [], da_co))
    if not viec:
        raise Loi("Tài liệu này không có việc nào gọi được.", "Kiểm lại phần paths của tài liệu.")
    khoa = _khoa_can(d)
    tin = d.get("info") or {}
    return {
        "ten": str(tin.get("title") or "")[:40].strip() or ket_noi.ten_tu_url(goc),
        "truyen": "api",
        "goc": goc,
        "nguon": nguon,
        "viec": viec,
        "khoa": khoa,
        "dau": {},
        "bi_mat": {t: "" for k in khoa for t in _o_nhap(k)},
    }


def _goc(d: dict, nguon: str) -> str:
    if may := d.get("servers"):
        u = str(may[0].get("url") or "")
        for ten, b in (may[0].get("variables") or {}).items():
            u = u.replace("{" + ten + "}", str((b or {}).get("default", "")))
        u = urljoin(nguon, u) if nguon else u
    elif d.get("host"):
        u = f"{'https' if 'https' in (d.get('schemes') or ['https']) else d['schemes'][0]}://{d['host']}{d.get('basePath') or ''}"
    else:
        u = urljoin(nguon, d.get("basePath") or "/") if nguon else ""
    return u.rstrip("/") if re.match(r"https?://", u) else ""


def _mo_ref(d: dict, k, sau: int = 0, da: tuple = ()):
    """Thay $ref bằng thứ nó chỉ tới, cắt ở tầng sâu và chỗ vòng lại."""
    if isinstance(k, list):
        return [_mo_ref(d, x, sau, da) for x in k]
    if not isinstance(k, dict):
        return k
    if isinstance(r := k.get("$ref"), str):
        if r in da or sau > 5 or not r.startswith("#/"):
            return {"type": "object"}
        den = d
        for p in r[2:].split("/"):
            den = den.get(p.replace("~1", "/").replace("~0", "~"), {}) if isinstance(den, dict) else {}
        return _mo_ref(d, den, sau + 1, (*da, r))
    return {
        a: _mo_ref(d, b, sau + (a in ("properties", "items")), da)
        for a, b in k.items()
        if a not in ("example", "examples", "xml", "externalDocs", "discriminator") and not str(a).startswith("x-")
    }


def _khuon(k: dict, mo_ta: str = "") -> dict:
    ra = {
        a: b
        for a, b in k.items()
        if a
        in (
            "type",
            "enum",
            "items",
            "properties",
            "required",
            "format",
            "default",
            "oneOf",
            "anyOf",
            "allOf",
            "description",
            "minimum",
            "maximum",
        )
    }
    if isinstance(ra.get("required"), bool):
        ra.pop("required")
    if mo_ta:
        ra["description"] = mo_ta
    if "description" in ra:
        ra["description"] = re.sub(r"\s+", " ", str(ra["description"]))[:300]
    return ra or {"type": "string"}


def _mot_viec(d: dict, duong: str, cach: str, o: dict, chung: list, da_co: set) -> dict:
    vao, kieu_than = {}, ""
    for p in _mo_ref(d, [*chung, *(o.get("parameters") or [])]):
        cho = p.get("in")
        if (
            not p.get("name")
            or cho not in ("path", "query", "header", "body", "formData")
            or cho == "header"
            and (_TEN_KHOA.match(p["name"]) or p["name"].lower() in ("accept", "content-type"))
        ):
            continue
        if cho == "body":
            _them_than(vao, p.get("schema") or {}, bool(p.get("required")))
            kieu_than = "json"
        elif cho == "formData":
            kieu_than = "form"
            vao[p["name"]] = {"ten": p["name"], "o": "body", "khuon": _khuon(p, p.get("description") or ""), "can": bool(p.get("required"))}
        else:
            vao[p["name"]] = {
                "ten": p["name"],
                "o": cho,
                "khuon": _khuon(p.get("schema") or p, p.get("description") or ""),
                "can": cho == "path" or bool(p.get("required")),
            }
    if than := _mo_ref(d, o.get("requestBody")):
        loai = than.get("content") or {}
        kieu = next((t for t in loai if "json" in t), None) or next((t for t in loai if "form" in t), None) or next(iter(loai), "")
        kieu_than = "json" if "json" in kieu else "form" if "form" in kieu else "chu"
        _them_than(vao, (loai.get(kieu) or {}).get("schema") or {}, bool(than.get("required")))
    ten = _ten_viec(o.get("operationId") or "", cach, duong)
    mo_ta = re.sub(r"\s+", " ", f"{o.get('summary') or ''}. {o.get('description') or ''}").strip(" .")[:600]
    ten = _ro_viec(ten, cach, mo_ta)
    return {
        "ten": _khong_trung(ten, da_co),
        "mo_ta": mo_ta or f"{cach.upper()} {duong}",
        "cach": cach.upper(),
        "duong": duong,
        "vao": list(vao.values()),
        "kieu_than": kieu_than,
    }


def _them_than(vao: dict, k: dict, can: bool) -> None:
    phan = [k, *(k.get("allOf") or [])]
    truong = {a: b for p in phan if isinstance(p, dict) for a, b in (p.get("properties") or {}).items()}
    can_co = {t for p in phan if isinstance(p, dict) and isinstance(p.get("required"), list) for t in p["required"]}
    truong = {a: b for a, b in truong.items() if not (isinstance(b, dict) and b.get("readOnly"))}
    if not truong or truong.keys() & vao.keys():
        vao["than"] = {"ten": "than", "o": "than", "khuon": _khuon(k, "Trọn thân lời gọi."), "can": can}
        return
    for a, b in truong.items():
        vao[a] = {"ten": a, "o": "body", "khuon": _khuon(b if isinstance(b, dict) else {}), "can": can and a in can_co}


def _ten_viec(ma: str, cach: str, duong: str) -> str:
    ten = ma or f"{cach}_{re.sub(r'\{[^}]*\}', '', duong)}"
    return re.sub(r"_+", "_", re.sub(r"[^a-zA-Z0-9]+", "_", ten)).strip("_")[:48] or cach


def _ro_viec(ten: str, cach: str, mo_ta: str) -> str:
    """Tên phải cho thấy việc này xem hay làm đổi, vì cách hỏi trước, bước kiểm và lượt chạy thử đều nhìn tên."""
    tu = quyen.tach_tu(ten)
    if cach == "get":
        return ten if quyen.CHI_DOC.match(tu) else f"get_{ten}"
    if cach == "delete":
        return ten if quyen.HOI_TRUOC.search(tu) else f"delete_{ten}"
    return ten if quyen.lam_that(ten) or quyen.CHI_DOC.match(tu) else f"{'create' if cach == 'post' else 'update'}_{ten}"


def _khong_trung(ten: str, da_co: set) -> str:
    so, goc = 2, ten
    while ten.lower() in da_co:
        ten, so = f"{goc}_{so}", so + 1
    da_co.add(ten.lower())
    return ten


def _khoa_can(d: dict) -> list[dict]:
    """Cách đưa khoá mà tài liệu khai. Nhiều cách thay nhau thì lấy bộ đầu tiên Zero làm được."""
    kieu = (d.get("components") or {}).get("securitySchemes") or d.get("securityDefinitions") or {}
    bo = [list(b) for b in d.get("security") or [] if b]
    if not bo:
        bo = [
            list(b)
            for m in d["paths"].values()
            if isinstance(m, dict)
            for o in m.values()
            if isinstance(o, dict)
            for b in o.get("security") or []
            if b
        ][:20] or [[t] for t in kieu]
    for ten in bo:
        ra = [_mot_khoa(_mo_ref(d, kieu.get(t) or {})) for t in ten]
        if ra and all(ra):
            return ra
    return []


def _mot_khoa(k: dict) -> dict | None:
    loai, kieu = k.get("type"), str(k.get("scheme") or "").lower()
    if loai == "apiKey" and k.get("in") in ("header", "query"):
        return {"o": k["in"], "ten": k["name"], "khoa": k["name"]}
    if loai == "basic" or loai == "http" and kieu == "basic":
        return {"o": "basic", "ten": "", "khoa": ""}
    luong = k.get("flows") or {}
    if (
        loai == "oauth2"
        and (cap := luong.get("clientCredentials") or (k if k.get("flow") == "application" else None))
        and cap.get("tokenUrl")
    ):
        return {"o": "cap", "ten": cap["tokenUrl"], "khoa": " ".join(cap.get("scopes") or {})}
    if loai in ("http", "oauth2", "openIdConnect"):
        return {"o": "bearer", "ten": "Authorization", "khoa": "Mã truy cập"}
    return None


def _o_nhap(k: dict) -> tuple:
    return TEN_BASIC if k["o"] == "basic" else ("client_id", "client_secret") if k["o"] == "cap" else (k["khoa"],)


# ---------- lệnh curl mẫu ----------
def tu_curl(chu: str) -> dict:
    chu = re.sub(r"[\\`^][ \t]*\r?\n", " ", chu)
    lenh, ghi = [], ""
    for dong in chu.splitlines():
        if re.match(r"\s*\$?\s*curl(?:\.exe)?\s", dong):
            lenh.append([re.sub(r"^\s*\$?\s*", "", dong), ghi])
            ghi = ""
        elif re.match(r"\s*(?:#|//|--\s)", dong):
            ghi = re.sub(r"^\s*(?:#+|//|--)\s*", "", dong).strip()
        elif lenh and dong.strip() and not re.match(r"\s*```", dong):
            lenh[-1][0] += "\n" + dong  # thân JSON viết nhiều dòng
    muc, da_co, bm, khoa, dau, goc = [], set(), {}, [], {}, ""
    for cau, mo_ta in lenh:
        c = _doc_curl(cau)
        u = urlsplit(c["url"])
        if not goc:
            goc = f"{u.scheme}://{u.netloc}"
        elif goc != f"{u.scheme}://{u.netloc}":
            raise Loi(
                f"Các lệnh mẫu gọi tới hai nơi khác nhau: {goc} và {u.scheme}://{u.netloc}.",
                "Dán riêng lệnh của từng nơi, mỗi nơi là một ứng dụng.",
            )
        for k in c["khoa"]:
            bm |= {t: v for t, v in k.pop("gia").items() if v or t not in bm}
            if k not in khoa:
                khoa.append(k)
        dau |= c["dau"]
        duong, vao = _tham_so_duong(u.path or "/")
        doc = c["cach"] == "GET"
        vao += [
            {"ten": a, "o": "query", "khuon": _doan_kieu(b, co_kieu=False), "can": False, "san": b if doc else None} for a, b in c["hoi"]
        ]
        if isinstance(c["than"], dict) and not {v["ten"] for v in vao} & c["than"].keys():
            vao += [{"ten": a, "o": "body", "khuon": _doan_kieu(b), "can": True} for a, b in c["than"].items()]
        elif c["than"] is not None:
            vao.append(
                {
                    "ten": "than",
                    "o": "than",
                    "khuon": {"description": f"Trọn thân lời gọi, ví dụ: {json.dumps(c['than'], ensure_ascii=False)[:800]}"},
                    "can": True,
                }
            )
        ten = _ro_viec(_ten_viec("", c["cach"].lower(), duong), c["cach"].lower(), mo_ta)
        muc.append(
            {
                "ten": _khong_trung(ten, da_co),
                "mo_ta": mo_ta or f"{c['cach']} {duong}",
                "cach": c["cach"],
                "duong": duong,
                "vao": vao,
                "kieu_than": c["kieu_than"],
            }
        )
    return {"ten": ket_noi.ten_tu_url(goc), "truyen": "api", "goc": goc, "nguon": "", "viec": muc, "khoa": khoa, "dau": dau, "bi_mat": bm}


def _doc_curl(cau: str) -> dict:
    try:
        tu = shlex.split(cau)[1:]
    except ValueError:
        raise Loi("Lệnh curl thiếu dấu nháy đóng.", "Chép lại trọn lệnh mẫu.") from None
    cach, url, dau, du_lieu, form, khoa, lay = "", "", {}, [], [], [], False
    while tu:
        t = tu.pop(0)
        co, _, gan = t.partition("=") if t.startswith("--") else (t[:2], "", t[2:]) if re.match(r"-[XHdFu].", t) else (t, "", "")

        def gia() -> str:
            return gan or (tu.pop(0) if tu else "")

        if co in ("-X", "--request"):
            cach = gia().upper()
        elif co in ("-H", "--header"):
            a, _, b = gia().partition(":")
            dau[a.strip()] = b.strip()
        elif co in ("-d", "--data", "--data-raw", "--data-binary", "--data-ascii", "--json", "--data-urlencode"):
            du_lieu.append(gia())
            if co == "--json":
                dau["Content-Type"] = "application/json"
        elif co in ("-F", "--form"):
            form.append(gia())
        elif co in ("-u", "--user"):
            ten, _, mk = gia().partition(":")
            khoa.append({"o": "basic", "ten": "", "khoa": "", "gia": dict(zip(TEN_BASIC, (_that(ten), _that(mk))))})
        elif co in ("-G", "--get"):
            lay = True
        elif co == "--url":
            url = gia()
        elif co in (
            "-o",
            "--output",
            "-A",
            "--user-agent",
            "-m",
            "--max-time",
            "--connect-timeout",
            "-b",
            "--cookie",
            "-e",
            "--referer",
            "--retry",
            "-x",
            "--proxy",
        ):
            gia()
        elif not t.startswith("-") and not url:
            url = t
    if not re.match(r"https?://", url):
        if not re.match(r"[\w-]+(\.[\w-]+)+(?:[:/]|$)", url):
            raise Loi("Lệnh curl không có địa chỉ.", "Lệnh mẫu phải có địa chỉ bắt đầu bằng https://.")
        url = "https://" + url
    u = urlsplit(url)
    hoi, than = parse_qsl(u.query, keep_blank_values=True), None
    kieu, chu = next((v for k, v in dau.items() if k.lower() == "content-type"), ""), "&".join(du_lieu)
    if lay:
        hoi, du_lieu = [*hoi, *parse_qsl(chu, keep_blank_values=True)], []
    if form:
        than, kieu_than = dict(f.partition("=")[::2] for f in form), "form"
    elif du_lieu:
        try:
            than, kieu_than = json.loads(chu), "json"
        except ValueError:
            than, kieu_than = (dict(parse_qsl(chu, keep_blank_values=True)), "form") if "=" in chu and "json" not in kieu else (chu, "chu")
    else:
        kieu_than = ""
    for a in [a for a in dau if _TEN_KHOA.match(a)]:
        gia_tri = dau.pop(a)
        if a.lower() == "authorization" and gia_tri.lower().startswith("basic "):
            try:
                ten, _, mk = base64.b64decode(gia_tri[6:]).decode().partition(":")
            except ValueError:
                ten = mk = ""
            khoa.append({"o": "basic", "ten": "", "khoa": "", "gia": dict(zip(TEN_BASIC, (ten, mk)))})
        elif a.lower() == "authorization" and gia_tri.lower().startswith("bearer"):
            khoa.append({"o": "bearer", "ten": a, "khoa": "Mã truy cập", "gia": {"Mã truy cập": _that(gia_tri[6:].strip())}})
        else:
            khoa.append({"o": "header", "ten": a, "khoa": a, "gia": {a: _that(gia_tri)}})
    for a, b in [h for h in hoi if _TEN_KHOA.match(h[0])]:
        khoa.append({"o": "query", "ten": a, "khoa": a, "gia": {a: _that(b)}})
    return {
        "cach": cach or ("GET" if than is None else "POST"),
        "url": url.split("?")[0],
        "hoi": [h for h in hoi if not _TEN_KHOA.match(h[0])],
        "than": than,
        "kieu_than": kieu_than,
        "khoa": khoa,
        "dau": {a: b for a, b in dau.items() if a.lower() not in ("content-type", "accept", "user-agent", "content-length", "host")},
    }


def _that(gia: str) -> str:
    """Chỗ để trống trong lệnh mẫu ($TOKEN, <key>, YOUR_KEY) thì coi như chưa có khoá."""
    return "" if ket_noi.GIU_CHO.search(gia) or re.fullmatch(r"\$\{?\w+\}?|\{+\w+\}+|[A-Z][A-Z_]{4,}", gia.strip()) else gia


def _tham_so_duong(duong: str) -> tuple[str, list[dict]]:
    """Đoạn số, {id}, :id, <id> trong đường dẫn thành tham số."""
    ra, vao, truoc = [], [], "id"
    for p in duong.split("/"):
        ten = re.sub(r"\W+", "_", p.strip("{}<>:$")).strip("_") if re.fullmatch(r"\{.+\}|<.+>|:\w+|\$\{?\w+\}?", p) else ""
        if ten or re.fullmatch(r"\d+|[0-9a-f]{8}-[0-9a-f-]{27}|(?=.*\d)[0-9a-zA-Z]{16,}", p):
            ten = ten or re.sub(r"\W+", "_", truoc) + "_id"
            while any(v["ten"] == ten for v in vao):
                ten += "_"
            vao.append(
                {
                    "ten": ten,
                    "o": "path",
                    "khuon": {"type": "string", **({"description": f"Ví dụ: {p}"} if p[:1] not in "{<:$" else {})},
                    "can": True,
                }
            )
            p = "{" + ten + "}"
        elif p:
            truoc = p
        ra.append(p)
    return "/".join(ra), vao


def _doan_kieu(b, co_kieu: bool = True) -> dict:
    kieu = (
        "boolean"
        if isinstance(b, bool)
        else "integer"
        if isinstance(b, int)
        else "number"
        if isinstance(b, float)
        else "array"
        if isinstance(b, list)
        else "object"
        if isinstance(b, dict)
        else "string"
    )
    return {
        **({"type": kieu} if co_kieu and b is not None else {}),
        "description": f"Ví dụ: {(b if isinstance(b, str) else json.dumps(b, ensure_ascii=False))[:300]}",
    }


# ---------- thành công cụ ----------
def cong_cu(m: dict) -> list[mt.Tool]:
    return [
        mt.Tool(
            name=v["ten"],
            description=v["mo_ta"],
            annotations=mt.ToolAnnotations(
                readOnlyHint=v["cach"] == "GET" or v.get("doc") or None,
                destructiveHint=True if v["cach"] == "DELETE" or v.get("ton_tien") else None,
            ),
            inputSchema={
                "type": "object",
                "properties": {p["ten"]: p["khuon"] for p in v["vao"]},
                "required": [p["ten"] for p in v["vao"] if p["can"]],
            },
        )
        for v in m["viec"]
    ]


# ---------- gọi ----------
async def _chen_khoa(m: dict, bm: dict, yc: dict) -> None:
    da = set()
    for k in m["khoa"]:
        o = _o_nhap(k)
        if thieu := [t for t in o if not bm.get(t)]:
            raise ket_noi.CanKhoa(thieu)
        da |= set(o)
        if k["o"] == "basic":
            yc["headers"]["Authorization"] = "Basic " + base64.b64encode(f"{bm[o[0]]}:{bm[o[1]]}".encode()).decode()
        elif k["o"] == "bearer":
            yc["headers"][k["ten"]] = "Bearer " + re.sub(r"(?i)^bearer\s+", "", bm[o[0]])
        elif k["o"] == "cap":
            yc["headers"]["Authorization"] = "Bearer " + await _lay_token(k, bm)
        elif k["o"] != "goc":
            yc["headers" if k["o"] == "header" else "params"][k["ten"]] = bm[o[0]]
    yc["headers"] |= {k: v for k, v in bm.items() if k not in da and v and k not in kho_ung_dung.CONG_KHAI and re.fullmatch(r"[\w-]+", k)}


def _goc_that(m: dict, bm: dict) -> str:
    """Địa chỉ gốc, tên cửa hàng đã điền. Chặn ở đây nữa vì khoá đi theo địa chỉ này: tên miền lạ là gửi khoá cho người lạ."""
    goc = m["goc"]
    for k in m["khoa"]:
        if k["o"] == "goc":
            may = bm.get(k["khoa"]) or ""
            if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\." + re.escape(k["mien"]), may):
                raise ket_noi.CanKhoa(
                    [k["khoa"]],
                    f"Địa chỉ cửa hàng phải là tên miền của {k['mien']}.",
                    f"Điền phần đứng trước .{k['mien']}, ví dụ tiem-may.",
                )
            goc = goc.replace("{" + k["khoa"] + "}", may)
    return goc


async def _lay_token(k: dict, bm: dict) -> str:
    khoa = (k["ten"], bm["client_id"], bm["client_secret"])
    if (co := _token.get(khoa)) and co[1] > time.time():
        return co[0]
    async with goi_web.khach(timeout=30) as c:
        tra = await c.post(
            k["ten"],
            data={
                "grant_type": "client_credentials",
                "client_id": bm["client_id"],
                "client_secret": bm["client_secret"],
                **({k.get("truong", "scope"): k["khoa"]} if k["khoa"] else {}),
            },
        )
    try:
        j = tra.json()
    except ValueError:
        j = {}
    if not tra.is_success or not j.get("access_token"):
        raise ket_noi.CanKhoa(
            ["client_id", "client_secret"],
            f"Nơi cấp mã không nhận cặp khoá này (mã {tra.status_code}).",
            "Kiểm lại client_id và client_secret rồi dán lại.",
        )
    _token[khoa] = j["access_token"], time.time() + float(j.get("expires_in") or 3600) - 60
    return j["access_token"]


async def _gui(m: dict, bm: dict, v: dict, a: dict) -> httpx.Response:
    yc = {"headers": {"Accept": "application/json", **m["dau"]}, "params": {}}
    duong, than = v["duong"], {}
    for p in v["vao"]:
        gia = a.get(p["ten"], p.get("san"))
        if gia is None:
            if p["can"]:
                raise Loi(
                    f"Thiếu tham số {p['ten']}.",
                    f"Khuôn đúng: {json.dumps({x['ten']: x['khuon'] for x in v['vao']}, ensure_ascii=False)[:1500]}",
                )
            continue
        if p["o"] == "path":
            duong = duong.replace("{" + p["ten"] + "}", quote(_chu(gia), safe=""))
        elif p["o"] == "query":
            yc["params"][p.get("gui", p["ten"])] = [_chu(x) for x in gia] if isinstance(gia, list) else _chu(gia)
        elif p["o"] == "header":
            yc["headers"][p["ten"]] = _chu(gia)
        elif p["o"] == "than":
            than = gia
        else:
            than[p["ten"]] = gia
    if v["kieu_than"] == "json":
        yc["json"] = than
    elif v["kieu_than"] == "form":
        yc["data"] = {k: _chu(x) for k, x in than.items()} if isinstance(than, dict) else than
    elif v["kieu_than"]:
        yc["content"] = than if isinstance(than, str) else json.dumps(than, ensure_ascii=False)
    goc = _goc_that(m, bm)
    await _chen_khoa(m, bm, yc)
    may = urlsplit(goc).netloc
    for lan in (1, 2):
        try:
            async with goi_web.khach(timeout=httpx.Timeout(CHO, connect=15), follow_redirects=v["cach"] == "GET") as k:
                return await k.request(v["cach"], goc + duong, **yc)
        except (httpx.ConnectError, httpx.ConnectTimeout) as e:  # chưa gửi được gì nên thử lại là an toàn
            if lan == 2:
                raise Loi(f"Không nối được tới {may}.", "Kiểm tra mạng, và ứng dụng đó có đang chạy không.", 503, "mang") from e
        except httpx.HTTPError as e:
            raise Loi(
                f"{may} không trả lời trọn vẹn ({type(e).__name__})."
                + ("" if v["cach"] == "GET" else " Chưa chắc việc này đã làm xong hay chưa."),
                "Thử lại." if v["cach"] == "GET" else "Xem lại trong ứng dụng rồi mới làm lại, để không làm hai lần.",
                503,
                "mang",
            ) from e


def _chu(gia) -> str:
    return gia if isinstance(gia, str) else json.dumps(gia, ensure_ascii=False)


def _sai_khoa(m: dict, bm: dict, ma: int, chu: str) -> Loi:
    o = [t for k in m["khoa"] for t in _o_nhap(k)] or list(bm) or ["Authorization"]
    return ket_noi.CanKhoa(
        o,
        f"{urlsplit(_goc_that(m, bm)).netloc} {'không nhận khoá này' if any(bm.values()) else 'đòi khoá'} (mã {ma}). {chu[:200]}".strip(),
        "Kiểm lại khoá còn hạn và đủ quyền, rồi dán lại.",
    )


async def _ma_qr(bm: dict, a: dict, cwd: Path | None) -> str:
    """Mã QR nhận tiền của VietQR. Tài khoản nhận chỉ lấy ở chỗ chủ tiệm đã điền, không phải tham số: tin nhắn của khách không đổi được nơi nhận tiền."""
    if not bm.get("ngan_hang") or not bm.get("so_tai_khoan"):
        raise Loi(
            "Chưa điền tài khoản nhận tiền của tiệm.",
            "Mở trang Ứng dụng, thẻ VietQR, bấm Đổi tên, khoá rồi điền ngân hàng và số tài khoản.",
        )
    tien = str(a.get("amount") or "")
    if not re.fullmatch(r"[1-9]\d{0,12}", tien):
        raise Loi("Số tiền phải là số nguyên lớn hơn 0.", "Gửi số tiền bằng đồng, ví dụ 350000.")
    khong_dau = lambda chu: "".join(
        k for k in unicodedata.normalize("NFD", chu.replace("đ", "d").replace("Đ", "D")) if not unicodedata.combining(k)
    )  # noqa: E731
    noi_dung = re.sub(r"[^A-Za-z0-9]+", " ", khong_dau(str(a.get("content") or ""))).strip()[:50].strip()
    hoi = {
        "amount": tien,
        **({"addInfo": noi_dung} if noi_dung else {}),
        **({"accountName": khong_dau(bm["chu_tai_khoan"])} if bm.get("chu_tai_khoan") else {}),
    }
    url = f"https://img.vietqr.io/image/{quote(re.sub(r'\s+', '', khong_dau(bm['ngan_hang'])), safe='')}-{quote(re.sub(r'\W', '', bm['so_tai_khoan']), safe='')}-compact2.svg?{urlencode(hoi, quote_via=quote)}"
    try:
        async with goi_web.khach(timeout=20) as k:
            tra = await k.get(url)
    except httpx.HTTPError as e:
        raise Loi("Không nối được tới img.vietqr.io.", "Kiểm tra mạng rồi thử lại.", 503, "mang") from e
    if tra.status_code != 200 or not hinh_ung_dung.la_svg(tra.content) or not hinh_ung_dung.svg_sach(tra.content):
        raise Loi(
            f"VietQR không tạo được mã cho ngân hàng {bm['ngan_hang']}.",
            "Xem lại tên ngân hàng ở thẻ VietQR, ví dụ Vietcombank, MB, Techcombank.",
        )
    chu = (
        f"Mã QR nhận {int(tien):,} đồng".replace(",", ".")
        + (f", nội dung {noi_dung}" if noi_dung else "")
        + f", vào {bm['ngan_hang']} {bm['so_tai_khoan']}."
    )
    if cwd:
        tep = Path("ma-qr") / f"{tien}{'-' + noi_dung.replace(' ', '-') if noi_dung else ''}.svg"
        (cwd / tep.parent).mkdir(exist_ok=True)
        (cwd / tep).write_bytes(tra.content)
        chu += f"\nHiện ảnh cho người dùng bằng đúng dòng này: ![Mã QR]({tep.as_posix()})"
    return f"{chu}\nGửi khách thì đưa đường dẫn: {url}"


async def goi(m: dict, bm: dict, ten: str, a: dict, cwd: Path | None = None) -> mt.CallToolResult:
    v = next((v for v in m["viec"] if v["ten"] == ten), None)
    if not v:
        raise Loi(f"Ứng dụng không có việc {ten}.")
    if v.get("rieng"):
        return mt.CallToolResult(content=[mt.TextContent(type="text", text=await _ma_qr(bm, a, cwd))])
    tra = await _gui(m, bm, v, a)
    loai = tra.headers.get("content-type", "")
    if re.search(r"image/(?:png|jpe?g|webp|gif)", loai) and tra.is_success:
        return mt.CallToolResult(
            content=[mt.ImageContent(type="image", data=base64.b64encode(tra.content).decode(), mimeType=loai.split(";")[0])]
        )
    if tra.content and not re.search(r"json|text|xml|javascript|html|yaml|csv", loai or "text"):
        chu = f"(ứng dụng trả về tệp {loai}, {len(tra.content)} byte, không đọc được thành chữ)"
    else:
        try:
            chu = json.dumps(tra.json(), ensure_ascii=False)
        except ValueError:
            chu = tra.text
    chu = khoa_ra(chu, {k: v for k, v in bm.items() if k not in kho_ung_dung.CONG_KHAI})[:TRAN_CHU]
    if tra.status_code == 401:
        raise _sai_khoa(m, bm, 401, chu)
    if not tra.is_success:
        return mt.CallToolResult(
            content=[mt.TextContent(type="text", text=f"Ứng dụng báo lỗi, mã {tra.status_code}: {chu[:4000] or 'không nói lý do'}")],
            isError=True,
        )
    return mt.CallToolResult(content=[mt.TextContent(type="text", text=chu or f"Xong, mã {tra.status_code}.")])


def khoa_ra(chu: str, bm: dict) -> str:
    """Có API trả lại nguyên đầu lời gọi: khoá không được theo đó vào lời của model."""
    for v in sorted((v for v in bm.values() if len(v) >= 8), key=len, reverse=True):
        chu = chu.replace(v, "•••").replace(base64.b64encode(v.encode()).decode(), "•••")
    return chu


async def thu(m: dict, bm: dict) -> None:
    """Gọi một việc chỉ xem, không cần tham số, để biết khoá đúng hay sai. Không có việc nào như vậy thì chỉ kiểm máy chủ có trả lời."""
    goc = _goc_that(m, bm)
    for t in [t for k in m["khoa"] for t in _o_nhap(k)]:
        if not bm.get(t):
            raise ket_noi.CanKhoa([t for k in m["khoa"] for t in _o_nhap(k)], "Ứng dụng này cần khoá để vào.")
    xem = [v for v in m["viec"] if v["cach"] == "GET" and not any(p["can"] for p in v["vao"])]
    if xem:
        tra = await _gui(m, bm, xem[0], {})
        if tra.status_code in (401, 403):
            raise _sai_khoa(m, bm, tra.status_code, khoa_ra(tra.text, bm))
        return
    try:
        async with goi_web.khach(timeout=15) as k:
            await k.get(goc)
    except httpx.HTTPError as e:
        raise Loi(f"Không nối được tới {urlsplit(goc).netloc}.", "Kiểm tra địa chỉ và mạng rồi bấm Thử lại.") from e
