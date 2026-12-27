"""Đóng gói logo ứng dụng vào zero/logo: uv run python dung/dong_goi_logo.py <thư mục đã giải nén của simple-icons> <số bản> <thư mục các tệp lấy từ trang của hãng>

Tệp tải về để ngoài cây mã, người xem trước rồi mới chạy lệnh này. Ở đây chỉ đọc phần nét của từng hình, không chạy gì trong gói tải về. Chạy lại với cùng đầu vào thì ra đúng cùng tệp.
`HANG` là các ứng dụng lấy từ trang của chính hãng, còn lại trong kho dùng hình cùng tên trong bộ Simple Icons (`BO` khi mã khác tên)."""
import io
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zero import luot  # noqa: E402, F401  nạp trước, các mô-đun của Zero gọi vòng nhau
from zero import hinh_ung_dung as hinh, kho_ung_dung  # noqa: E402

RA = Path(__file__).resolve().parents[1] / "zero" / "logo"
NGAY = "2026-12-26"
BO = {"meta-ads": "meta", "tiktok-ads": "tiktok", "tiktok-shop": "tiktok", "shopeefood": "shopee", "google-lich": "googlecalendar", "google-trang-tinh": "googlesheets", "google-drive": "googledrive", "google-maps": "googlemaps"}
_G = "https://www.gstatic.com/images/branding/productlogos/"
_GOOGLE = "Nhãn hiệu của Google. Dùng để chỉ phần nối với đúng sản phẩm đó, không sửa hình: https://developers.google.com/workspace/drive/api/guides/branding"
# mã trong kho: (tệp tải về, địa chỉ tải, trang của hãng có hình đó, ghi chú riêng)
HANG = {
    "gmail": ("gmail.svg", _G + "gmail_2026/v2/web/192px.svg", "https://workspace.google.com/", _GOOGLE),
    "google-lich": ("google-lich.svg", _G + "calendar_2026/v2/web/192px.svg", "https://workspace.google.com/", _GOOGLE),
    "google-drive": ("google-drive.svg", _G + "drive_2026/v2/web/192px.svg", "https://workspace.google.com/", _GOOGLE),
    "google-trang-tinh": ("google-trang-tinh.svg", _G + "sheets_2026q3/v1/web/192px.svg", "https://workspace.google.com/", _GOOGLE),
    "google-tai-lieu": ("google-tai-lieu.svg", _G + "docs_2026/v2/web/192px.svg", "https://workspace.google.com/products/docs/", _GOOGLE),
    "google-trang-chieu": ("google-trang-chieu.svg", _G + "slides_2026/v2/web/192px.svg", "https://workspace.google.com/products/slides/", _GOOGLE),
    "google-viec": ("google-viec.svg", _G + "tasks_2026/v2/web/192px.svg", "https://workspace.google.com/products/tasks/", _GOOGLE),
    "google-maps": ("google-maps.png", "https://mapsplatform.google.com/static/images/logo_maps_2025_color_1x_web_512dp.png", "https://mapsplatform.google.com/", _GOOGLE),
    "kiotviet": ("kiotviet-64.png", "https://cdn-kvweb.kiotviet.vn/kiotviet-website/wp-content/uploads/2023/10/31095822/64x64.png", "https://www.kiotviet.vn", ""),
    "pancake-pos": ("pancake-pos.svg", "https://pancake.vn/static/images/landing-v2/new_pos_logo.svg", "https://pancake.vn", ""),
    "sepay": ("sepay.png", "https://sepay.vn/assets/img/logo/favicon.png", "https://sepay.vn", ""),
    "pancake": ("pancake.svg", "https://pancake.vn/static/images/landing-v2/pancake_logo_bold.svg", "https://pancake.vn", ""),
    "pancake-crm": ("pancake-crm.svg", "https://crm.pancake.vn/images/logo.svg", "https://crm.pancake.vn", ""),
    "haravan": ("haravan-fav.png", "https://docs.haravan.com/img/favicon-haravan.png", "https://docs.haravan.com", ""),
    "ghn": ("ghn-icon.svg", "https://developer.ghn.vn/ghn-icon.svg", "https://developer.ghn.vn", ""),
    "ghtk": ("ghtk.ico", "https://ghtk.vn/assets/favicon.ico", "https://ghtk.vn", ""),
    "sapo": ("sapo.ico", "https://www.sapo.vn/favicon.ico?v3", "https://www.sapo.vn", ""),
    "vietqr": ("vietqr.png", "https://www.vietqr.io/favicon.png", "https://www.vietqr.io", ""),
    "casso": ("casso.png", "https://casso.vn/apple-icon.png", "https://casso.vn", ""),
    "getfly": ("getfly.ico", "https://getfly.vn/site/images/favicon.ico", "https://getfly.vn", ""),
    "base-vn": ("base.png", "https://base.vn/apps-base/logo-base.png", "https://base.vn", ""),
    "trello": ("trello.ico", "https://www.trello.com/favicon.ico", "https://trello.com", "Cách dùng nhãn: https://atlassian.design/foundations/logos"),
    "metricool": ("metricool.png", "https://metricool.com/wp-content/uploads/cropped-web-app-manifest-512x512-1-192x192.png", "https://metricool.com", ""),
    "jotform": ("jotform.svg", "https://cdn.jotfor.ms/assets/img/favicons/favicon-2021.svg", "https://www.jotform.com", ""),
    "zalo": ("zalo.ico", "https://h5.zdn.vn/static/zalo-site/favicon.ico", "https://zalo.me", ""),
    "zalo_bot": ("zalo.ico", "https://h5.zdn.vn/static/zalo-site/favicon.ico", "https://zalo.me", "Zalo Bot chỉ có hình chữ ngang, ở cỡ 16 tới 40px không đọc được, nên dùng hình của Zalo."),
    "zalo_oa": ("zalo_oa.ico", "https://stc-oa.zdn.vn/resources/zoa-landing/favicon.ico", "https://oa.zalo.me/home", ""),
    "lazada": ("lazada.ico", "https://www.lazada.vn/favicon.ico", "https://www.lazada.vn", ""),
    "momo": ("momo.png", "https://homepage.momocdn.net/img/momo-amazone-s3-api-241023152559-638652939595693626.png", "https://www.momo.vn", ""),
    "zalopay": ("zalopay.ico", "https://zalopay.vn/new-zalopay.ico", "https://zalopay.vn", ""),
    "vnpay": ("vnpay.png", "https://vnpay.vn/apple-touch-icon.png", "https://vnpay.vn", ""),
    "payos": ("payos.svg", "https://payos.vn/branding/logo.svg", "https://payos.vn", ""),
    "misa": ("misa.ico", "https://www.misa.vn/wp-content/uploads/2026/11/favicon.ico", "https://www.misa.vn", ""),
    "cukcuk": ("cukcuk.ico", "https://www.cukcuk.vn/favicon.ico", "https://www.cukcuk.vn", ""),
    "nhanh-vn": ("nhanh.svg", "https://pos.static.nvncdn.com/img/logo/favicon.svg", "https://nhanh.vn", ""),
    "bigseller": ("bigseller.ico", "https://www.bigseller.com/favicon.ico", "https://www.bigseller.com", ""),
    "viettel-post": ("vtp2.ico", "https://viettelpost.vn/favicon.ico", "https://viettelpost.vn", ""),
    "jt-express": ("jt.png", "https://jtexpress.vn/themes/jtexpress/assets/images/iconjt.png", "https://jtexpress.vn", ""),
    "ahamove": ("ahamove.png", "https://ahamove.com/static/favicons/apple-touch-icon.png", "https://ahamove.com", ""),
    "lalamove": ("lalamove.ico", "https://www.lalamove.com/hubfs/template/favicon.ico", "https://www.lalamove.com", ""),
    "tiki": ("tiki.png", "https://salt.tikicdn.com/ts/upload/29/ca/02/e39713d1b90405fd0d39b8fac676bb0d.png", "https://tiki.vn", ""),
    "canva": ("canva.ico", "https://www.canva.com/favicon.ico", "https://www.canva.com", ""),
    "woocommerce": ("woocommerce.png", "https://woocommerce.com/wp-content/uploads/2024/12/cropped-logo-w-favicon.png?w=192", "https://woocommerce.com", "Bộ Simple Icons có hình này nhưng là dòng chữ ngang, ở cỡ 16 tới 40px không đọc được."),
    "mailerlite": ("mailerlite.png", "https://www.mailerlite.com/site/themes/new/img/favicons/apple-touch-icon.png", "https://www.mailerlite.com", "Bộ nhận diện: https://www.mailerlite.com/brand-assets"),
    "klaviyo": ("klaviyo.png", "https://www.klaviyo.com/icons/icon-192x192.png", "https://www.klaviyo.com", ""),
    "composio": ("composio.svg", "https://composio.dev/favicon.svg", "https://composio.dev", ""),
    "lark": ("lark2.png", "https://p16-hera-overseas.larksuitecdn.com/tos-mya-i-lojyj5t9n9/9b87226605154fb7b8141a9c94de22e9.png~tplv-lojyj5t9n9-origin.image", "https://www.larksuite.com", ""),
    "slack": ("slack-logo.svg", "https://a.slack-edge.com/1f40066/marketing/img/nav/logo.svg", "https://slack.com/media-kit", "Điều khoản dùng nhãn: https://slack.com/terms-of-service/slack-brand"),
    "monday": ("monday.png", "https://cdn.prod.website-files.com/656da6fea306219773d04208/65af6bd6e742d497b5f23f69_645898132bbaac20f1963919_256x256.png", "https://monday.com", ""),
    "fireflies": ("fireflies.png", "https://fireflies.ai/icon.png?icon.3227koqampzl_.png", "https://fireflies.ai", ""),
    "context7": ("context7.ico", "https://context7.com/favicon.ico", "https://context7.com", ""),
    "recraft": ("recraft.png", "https://static.recraft.ai/apps/apple-icon.png", "https://www.recraft.ai", ""),
    "krea": ("krea.png", "https://www.krea.ai/favicon/favicon-192.png", "https://www.krea.ai", ""),
    "fal": ("fal.png", "https://cdn.prod.website-files.com/6a72ef21c470312422dea9b3/6adae13a70a66b6d479f659e_fal-icon-favicon.png", "https://fal.ai", ""),
}
CHUNG = "Nhãn hiệu của hãng, lấy từ trang chính thức, chỉ dùng để chỉ đúng ứng dụng đó. Hãng không ghi giấy phép riêng cho tệp này."


def net(tho: str, ma: str) -> str:
    """Phần nét của một hình trong bộ. Tệp có gì khác ngoài một nét và tên thì dừng."""
    m = re.fullmatch(r'<svg [^<>]*viewBox="0 0 24 24"[^<>]*><title>[^<>]*</title><path d="([MmLlHhVvCcSsQqTtAaZz0-9eE+\-., ]+)"/></svg>\s*', tho)
    if not m:
        raise SystemExit(f"{ma}.svg không đúng khuôn một nét, xem lại tệp.")
    return m[1]


def goi_bo(goc: Path, ban: str) -> dict:
    ma_cua: dict[str, list[str]] = {}  # hai hãng trùng tên thì đứng hai dòng, cùng thứ tự với tệp danh sách
    for ten, ma in re.findall(r"^\| `(.+?)` \| `(\w+)` \|$", (goc / "slugs.md").read_text("utf-8"), re.M):
        ma_cua.setdefault(ten, []).append(ma)
    muc = {}
    with zipfile.ZipFile(RA / "bo_san.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        ghi = lambda ten, chu: z.writestr(zipfile.ZipInfo(ten, (2026, 1, 1, 0, 0, 0)), chu, zipfile.ZIP_DEFLATED, 9)  # noqa: E731
        for d in json.loads((goc / "data/simple-icons.json").read_text("utf-8")):
            ma = ma_cua[d["title"]].pop(0)
            goi_khac = d.get("aliases") or {}
            ten = [d["title"], *goi_khac.get("aka", []), *goi_khac.get("loc", {}).values(), *(x["title"] for x in goi_khac.get("dup", []))]
            muc[ma] = {"ten": ten, "mau": d["hex"], "nguon": d["source"], "phep": (d.get("license") or {}).get("type", ""), "luat": d.get("guidelines", "")}
            ghi(ma, net((goc / "icons" / f"{ma}.svg").read_text("utf-8"), ma))
        ghi("muc.json", json.dumps({"ban": ban, "muc": muc}, ensure_ascii=False, separators=(",", ":")))
    for ten in ("LICENSE.md", "DISCLAIMER.md"):
        shutil.copyfile(goc / ten, RA / f"simple-icons-{ten}")
    return muc


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    goc, ban, hang = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    shutil.rmtree(RA / "hang", ignore_errors=True)
    (RA / "hang").mkdir(parents=True)
    bo, ra = goi_bo(goc, ban), {}
    for ma in dict.fromkeys([*(m["ma"] for m in kho_ung_dung.KHO), "telegram", *(k for k in kho_ung_dung.KENH if k != "web"), *(c["ma"] for c in kho_ung_dung.CHUA)]):  # Telegram nối bằng thẻ riêng; kênh nối ở trang Khách, khung chat website là của chính Zero nên không có logo hãng; ứng dụng chưa nối được chỉ hiện khi tìm
        cung = BO.get(ma, ma)
        if ma in HANG:
            ten, url, trang, chu = HANG[ma]
            tho = (hang / ten).read_bytes()
            loai = "svg" if hinh.la_svg(tho) else "png"
            if loai == "svg":
                if not hinh.svg_sach(tho):
                    raise SystemExit(f"{ten} có mã hay liên kết ngoài, không nhận.")
            else:  # thu nhỏ cho nhẹ, không đổi hình dạng
                anh = Image.open(io.BytesIO(tho)).convert("RGBA")
                anh.thumbnail((192, 192), Image.LANCZOS)
                dem = io.BytesIO()
                anh.save(dem, "PNG", optimize=True)
                tho = dem.getvalue()
            (RA / "hang" / f"{ma}.{loai}").write_bytes(tho)
            ra[ma] = {"tep": f"{ma}.{loai}", **({"bo": cung} if cung in bo else {}), "lay_o": url, "trang": trang, "ngay": NGAY, "ghi_chu": f"{CHUNG} {chu}".strip()}
        else:
            b = bo[cung]
            ra[ma] = {"bo": cung, "lay_o": f"https://github.com/simple-icons/simple-icons/blob/{ban}/icons/{cung}.svg", "trang": b["nguon"], "ngay": NGAY,
                      "ghi_chu": f"Bộ Simple Icons bản {ban}, CC0 1.0. Nhãn hiệu vẫn thuộc hãng." + (f" Hãng ghi giấy phép {b['phep']}." if b["phep"] else "") + (f" Cách dùng nhãn: {b['luat']}" if b["luat"] else "")}
    (RA / "nguon.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
    print(len(ra), "ứng dụng,", len(bo), "hình trong bộ,", sum(t.stat().st_size for t in RA.rglob("*") if t.is_file()) // 1024, "KB")


if __name__ == "__main__":
    main()
