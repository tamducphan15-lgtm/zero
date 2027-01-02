"""Kho ứng dụng có sẵn. Địa chỉ, câu lệnh, chỗ lấy khoá đều tra từ tài liệu của chính hãng ngày 24/12 và 26/12/2026, nguồn ghi ở `nguon`. Địa chỉ nào cũng đã gõ thử bước dò (không đăng nhập) cùng ngày.

`cach`: dang_nhap (bấm là mở trang của hãng), khoa (dán khoá), lenh (chạy chương trình trên máy, cần khoá), ma_rieng (hãng bắt tạo ứng dụng riêng, dán Client ID rồi mới đăng nhập), khong_khoa (bấm Nối là dùng được).
`khoa`: [(tên header, biến hay ô; nhãn người đọc; khuôn, {} là chỗ khoá)]. Khuôn dạng `{}.hang.vn` là tên cửa hàng: chỉ nhận đúng tên miền con của hãng đó. `lay`: từng bước lấy khoá hay Client ID; `lay_vao`: đó là các bước đăng nhập dù mục cũng nhận khoá.
`quyen`, `quyen_sua`: quyền xin lúc đăng nhập, mặc định chỉ xin `quyen`; `quyen_sua` xin thêm khi người dùng tích. `ban`: vài địa chỉ để người dùng chọn.
`dung`: nối qua mục khác (Gmail qua Composio). `thang`: cách nối thứ hai, tới đúng máy chủ của hãng.

Đã tra mà cố ý không đưa vào, vì người dùng bấm vào sẽ không nối được: Figma, Gamma, Vercel, Square (chỉ nhận ứng dụng hãng đã duyệt), Calendly (địa chỉ quay về phải là HTTPS công khai),
Shopify (chưa có đường cho ứng dụng ngoài tự đăng ký), PayPal (địa chỉ trong tài liệu và máy chủ không khớp nhau), MySpa (không có API công khai). Nhanh.vn, Zalo OA không có MCP. Sapo, Haravan không có MCP nên Zero gọi thẳng API.
Canva, Dropbox nay cho tự tạo ứng dụng ở cổng nhà phát triển rồi dùng Client ID, nhưng chưa thử được bằng tài khoản thật nên nằm ở `CHUA`. Ứng dụng người Việt hay tìm mà chưa nối thẳng được cũng ở đó, chỉ hiện khi gõ tìm.
Đừng chép địa chỉ từ danh mục của Claude: nhiều hãng cho Claude một địa chỉ riêng."""

import re

from . import kho
from .loi import Loi

TIM, LAM = "tim_viec", "lam_viec"  # hai công cụ thay cho cả ứng dụng đã gộp, xem cong_ung_dung

_BEARER = "Bearer {}"


def _m(ma, ten, nhom, mo_ta, cach, url="", khoa=(), lay=(), trang="", luu_y="", nguon="", ten_khac="", **them) -> dict:
    return {
        "ma": ma,
        "ten": ten,
        "nhom": nhom,
        "mo_ta": mo_ta,
        "cach": cach,
        "url": url,
        "khoa": khoa,
        "lay": lay,
        "trang": trang,
        "luu_y": luu_y,
        "nguon": nguon,
        "ten_khac": ten_khac,
        **them,
    }


def _kv(ten: str, mo_ta: str, duong: str, *vao: tuple, cach: str = "GET", **them) -> dict:
    """Một việc của API. Tham số: (tên, kiểu, mô tả, {can, san, o, gui}); `gui` là tên thật trên đường gửi khi hãng dùng dấu ngoặc."""
    kieu = {
        "i": {"type": "integer"},
        "b": {"type": "boolean"},
        "s": {"type": "string"},
        "ds": {"type": "array", "items": {"type": "integer"}},
        "dc": {"type": "array", "items": {"type": "string"}},
        "dv": {"type": "array", "items": {"type": "object"}},
    }
    return {
        "ten": ten,
        "mo_ta": mo_ta,
        "cach": cach,
        "duong": duong,
        "kieu_than": "json" if cach != "GET" else "",
        **them,
        "vao": [
            {
                "ten": t,
                "o": "path" if "{" + t + "}" in duong else "query" if cach == "GET" else "body",
                "khuon": {**kieu[k], "description": m},
                "can": "{" + t + "}" in duong,
                **(ro[0] if ro else {}),
            }
            for t, k, m, *ro in vao
        ],
    }


_CAN = {"can": True}
_TRANG = (
    ("pageSize", "i", "Số dòng mỗi trang, mặc định 20, tối đa 100."),
    ("currentItem", "i", "Bắt đầu từ dòng này, trang sau thì cộng pageSize."),
    ("orderBy", "s", "Tên trường để sắp xếp."),
    ("orderDirection", "s", "Asc hoặc Desc."),
    ("lastModifiedFrom", "s", "Chỉ lấy thứ thay đổi từ lúc này, dạng 2026-12-01T00:00:00."),
)
_BAN = (
    ("branchIds", "ds", "Mã chi nhánh."),
    ("customerIds", "ds", "Mã khách."),
    ("customerCode", "s", "Mã khách dạng chữ."),
    ("status", "ds", "Tình trạng."),
    ("includePayment", "b", "Kèm thông tin thanh toán."),
    ("toDate", "s", "Thay đổi tới lúc này."),
)
KIOTVIET = {
    "truyen": "api",
    "goc": "https://public.kiotapi.com",
    "nguon": "",
    "dau": {},
    "khoa": [
        {"o": "cap", "ten": "https://id.kiotviet.vn/connect/token", "khoa": "PublicApi.Access", "truong": "scopes"},
        {"o": "header", "ten": "Retailer", "khoa": "Retailer"},
    ],
    "viec": [
        _kv(
            "list_invoices",
            "Danh sách hoá đơn bán hàng, có tổng tiền, khách, chi nhánh. Doanh thu tính từ đây.",
            "/invoices",
            ("fromPurchaseDate", "s", "Từ ngày bán, dạng 2026-12-01T00:00:00."),
            ("toPurchaseDate", "s", "Đến ngày bán."),
            *_BAN,
            *_TRANG,
        ),
        _kv("get_invoice", "Một hoá đơn theo mã số.", "/invoices/{id}", ("id", "s", "Mã số hoá đơn.")),
        _kv("list_orders", "Danh sách đơn đặt hàng.", "/orders", *_BAN, *_TRANG),
        _kv("get_order", "Một đơn đặt hàng theo mã số.", "/orders/{id}", ("id", "s", "Mã số đơn.")),
        _kv(
            "list_products",
            "Danh sách hàng hoá, giá, tồn kho.",
            "/products",
            ("name", "s", "Tìm theo tên."),
            ("includeInventory", "b", "Kèm tồn kho."),
            ("categoryId", "i", "Nhóm hàng."),
            ("isActive", "b", "Chỉ hàng đang bán."),
            *_TRANG,
        ),
        _kv("get_product", "Một mặt hàng theo mã số.", "/products/{id}", ("id", "s", "Mã số hàng.")),
        _kv(
            "list_customers",
            "Danh sách khách hàng, tìm theo tên, số điện thoại.",
            "/customers",
            ("name", "s", "Tên khách."),
            ("contactNumber", "s", "Số điện thoại."),
            ("code", "s", "Mã khách."),
            ("includeTotal", "b", "Kèm tổng mua, điểm."),
            *_TRANG,
        ),
        _kv("list_branches", "Danh sách chi nhánh.", "/branches", *_TRANG[:2]),
        _kv(
            "list_cashflow",
            "Sổ quỹ: phiếu thu, phiếu chi.",
            "/cashflow",
            ("startDate", "s", "Từ ngày."),
            ("endDate", "s", "Đến ngày."),
            ("isReceipt", "b", "true là phiếu thu, false là phiếu chi."),
            ("branchIds", "ds", "Mã chi nhánh."),
            *_TRANG[:2],
        ),
    ],
}
_HR = (
    ("limit", "i", "Số dòng, tối đa 50."),
    ("page", "i", "Trang thứ mấy."),
    ("created_at_min", "s", "Tạo từ lúc này, dạng 2026-12-01T00:00:00Z."),
    ("created_at_max", "s", "Tạo tới lúc này."),
)
HARAVAN = {
    "truyen": "api",
    "goc": "https://apis.haravan.com/com",
    "nguon": "",
    "dau": {},
    "khoa": [{"o": "bearer", "ten": "Authorization", "khoa": "Authorization"}],
    "viec": [
        _kv("count_orders", "Đếm đơn hàng.", "/orders/count.json", _HR[2], _HR[3]),
        _kv(
            "list_orders",
            "Danh sách đơn hàng, có tổng tiền, khách, tình trạng thanh toán. Doanh thu tính từ đây.",
            "/orders.json",
            *_HR,
            ("updated_at_min", "s", "Sửa từ lúc này."),
            ("financial_status", "s", "Tình trạng thanh toán, ví dụ paid, pending."),
            ("since_id", "s", "Chỉ lấy đơn sau mã này."),
        ),
        _kv("get_order", "Một đơn hàng theo mã số.", "/orders/{order_id}.json", ("order_id", "s", "Mã số đơn.")),
        _kv(
            "list_products",
            "Danh sách sản phẩm và các phiên bản, có giá.",
            "/products.json",
            *_HR,
            ("sku", "s", "Tìm theo mã SKU."),
            ("product_type", "s", "Loại sản phẩm."),
        ),
        _kv("list_customers", "Danh sách khách hàng.", "/customers.json", *_HR),
        _kv(
            "search_customers",
            "Tìm khách theo tên, email hay số điện thoại.",
            "/customers/search.json",
            ("query", "s", "Chữ cần tìm.", _CAN),
            *_HR[:2],
        ),
        _kv("list_locations", "Các kho và chi nhánh, có mã để xem tồn.", "/locations.json"),
        _kv(
            "get_inventory",
            "Tồn kho của từng phiên bản ở từng kho.",
            "/inventory_locations.json",
            ("location_ids", "s", "Mã kho, nhiều mã thì cách nhau dấu phẩy.", _CAN),
            ("variant_ids", "s", "Mã phiên bản sản phẩm, cách nhau dấu phẩy.", _CAN),
        ),
    ],
}
SAPO = {
    "truyen": "api",
    "goc": "https://{cua_hang}/admin",
    "nguon": "",
    "dau": {},
    "khoa": [{"o": "goc", "ten": "cua_hang", "khoa": "cua_hang", "mien": "mysapo.net"}, {"o": "basic", "ten": "", "khoa": ""}],
    "viec": [
        _kv("count_orders", "Đếm đơn hàng.", "/orders/count.json"),
        _kv(
            "list_orders",
            "Danh sách đơn hàng.",
            "/orders.json",
            ("fields", "s", "Các trường cần lấy, cách nhau dấu phẩy."),
            ("customer_id", "s", "Chỉ đơn của khách này."),
        ),
        _kv("get_order", "Một đơn hàng theo mã số.", "/orders/{id}.json", ("id", "s", "Mã số đơn.")),
        _kv("list_products", "Danh sách sản phẩm, giá, tồn kho.", "/products.json"),
        _kv("get_product", "Một sản phẩm theo mã số.", "/products/{id}.json", ("id", "s", "Mã số sản phẩm.")),
        _kv(
            "list_customers",
            "Danh sách khách hàng.",
            "/customers.json",
            ("limit", "i", "Số dòng, mặc định 50, tối đa 250."),
            ("page", "i", "Trang thứ mấy."),
            ("created_on_min", "s", "Tạo từ lúc này, dạng 2026-12-01 00:00."),
            ("modified_on_min", "s", "Sửa từ lúc này."),
            ("since_id", "s", "Chỉ lấy khách sau mã này."),
        ),
    ],
}
_SHOP = ("ShopId", "i", "Mã cửa hàng, lấy ở list_shops (trường _id).", {"can": True, "o": "header"})
_DIA_CHI_MOI = ("is_new_to_address", "b", "true: địa chỉ hai cấp dùng từ 01/07/2025 (tỉnh, phường xã).", {"san": True})
GHN = {
    "truyen": "api",
    "goc": "https://online-gateway.ghn.vn/shiip/public-api",
    "nguon": "",
    "dau": {},
    "khoa": [{"o": "header", "ten": "Token", "khoa": "Token"}],
    "viec": [
        _kv(
            "list_shops",
            "Các cửa hàng của tài khoản GHN. Gọi trước để lấy ShopId cho các việc khác.",
            "/v2/shop/all",
            ("offset", "i", "Bắt đầu từ dòng này.", {"san": 0}),
            ("limit", "i", "Số dòng.", {"san": 50}),
        ),
        _kv(
            "get_order",
            "Một vận đơn theo mã GHN: đang ở đâu, tiền thu hộ, ngày giao dự kiến.",
            "/v2/shipping-order/detail",
            ("order_code", "s", "Mã vận đơn GHN.", _CAN),
            _SHOP,
        ),
        _kv(
            "get_order_by_shop_code",
            "Tìm vận đơn theo mã đơn riêng của tiệm.",
            "/v2/shipping-order/detail-by-client-code",
            ("client_order_code", "s", "Mã đơn của tiệm.", _CAN),
            _SHOP,
        ),
        _kv("get_order_fee", "Phí của một vận đơn đã có.", "/v2/shipping-order/soc", ("order_code", "s", "Mã vận đơn GHN.", _CAN), _SHOP),
        _kv(
            "get_shipping_fee",
            "Hỏi giá giao hàng, chưa tạo đơn. Mã phường xã lấy ở list_wards.",
            "/v2/shipping-order/fee",
            _SHOP,
            ("weight", "i", "Cân nặng, gram.", _CAN),
            ("service_type_id", "i", "2: dưới 20 kg. 5: từ 20 kg.", {"san": 2}),
            ("to_ward_id_v2", "i", "Mã phường xã nơi nhận.", _CAN),
            ("to_address_v2", "s", "Địa chỉ nhận đầy đủ: số nhà, đường, phường xã, tỉnh.", _CAN),
            _DIA_CHI_MOI,
            ("length", "i", "Dài, cm."),
            ("width", "i", "Rộng, cm."),
            ("height", "i", "Cao, cm."),
            ("cod_value", "i", "Tiền thu hộ, đồng."),
            ("insurance_value", "i", "Giá trị khai để bồi thường, đồng."),
            cach="POST",
            doc=True,
        ),
        _kv("list_provinces", "Các tỉnh theo địa giới mới, có mã.", "/v3/master-data/province/all", _SHOP),
        _kv(
            "list_wards",
            "Các phường xã của một tỉnh theo địa giới mới, có mã.",
            "/v3/master-data/ward/all-by-province-id",
            ("province_id", "i", "Mã tỉnh, lấy ở list_provinces.", _CAN),
            ("limit", "i", "Số dòng.", {"san": 200}),
            _SHOP,
        ),
        _kv(
            "create_order",
            "Tạo một vận đơn thật, GHN sẽ tới lấy hàng và tính phí. Hỏi giá bằng get_shipping_fee trước.",
            "/v2/shipping-order/create",
            _SHOP,
            ("client_order_code", "s", "Mã đơn của tiệm, mỗi đơn một mã: gửi lại cùng mã thì GHN không tạo trùng.", _CAN),
            ("to_name", "s", "Tên người nhận.", _CAN),
            ("to_phone", "s", "Số điện thoại người nhận.", _CAN),
            ("to_address", "s", "Địa chỉ nhận đầy đủ.", _CAN),
            ("to_ward_name", "s", "Tên phường xã, đúng như list_wards.", _CAN),
            ("to_province_name", "s", "Tên tỉnh, đúng như list_provinces.", _CAN),
            _DIA_CHI_MOI,
            ("weight", "i", "Cân nặng, gram.", _CAN),
            ("length", "i", "Dài, cm.", _CAN),
            ("width", "i", "Rộng, cm.", _CAN),
            ("height", "i", "Cao, cm.", _CAN),
            ("service_type_id", "i", "2: dưới 20 kg. 5: từ 20 kg.", {"san": 2}),
            ("payment_type_id", "i", "Ai trả phí giao: 1 là tiệm, 2 là người nhận.", _CAN),
            ("required_note", "s", "KHONGCHOXEMHANG, CHOXEMHANGKHONGTHU hoặc CHOTHUHANG.", _CAN),
            ("cod_amount", "i", "Tiền thu hộ, đồng."),
            ("insurance_value", "i", "Giá trị khai, đồng."),
            ("content", "s", "Hàng gì bên trong.", _CAN),
            ("note", "s", "Dặn người giao."),
            ("items", "dv", "Từng món: name, quantity, price, weight."),
            cach="POST",
            ton_tien=True,
        ),
        _kv(
            "cancel_order",
            "Huỷ vận đơn chưa lấy hàng.",
            "/v2/switch-status/cancel",
            _SHOP,
            ("order_codes", "dc", "Các mã vận đơn cần huỷ. Sai một mã thì không đơn nào bị huỷ.", _CAN),
            ("reason", "s", "Lý do."),
            cach="POST",
            ton_tien=True,
        ),
    ],
}
GHTK = {
    "truyen": "api",
    "goc": "https://services.giaohangtietkiem.vn",
    "nguon": "",
    "dau": {},
    "khoa": [{"o": "header", "ten": "Token", "khoa": "Token"}, {"o": "header", "ten": "X-Client-Source", "khoa": "X-Client-Source"}],
    "viec": [
        _kv("get_connection", "Kiểm token còn dùng được không.", "/services/authenticated"),
        _kv(
            "get_order_status",
            "Đơn đang ở đâu, tiền thu hộ, ngày giao, phí.",
            "/services/shipment/v2/{tracking_order}",
            ("tracking_order", "s", "Mã đơn GHTK, hoặc mã đơn của tiệm."),
        ),
        _kv(
            "get_shipping_fee",
            "Hỏi giá giao hàng, chưa tạo đơn.",
            "/services/shipment/fee",
            *(
                (t, "s", m, _CAN)
                for t, m in (
                    ("pick_province", "Tỉnh nơi lấy hàng."),
                    ("pick_ward", "Phường xã nơi lấy hàng."),
                    ("province", "Tỉnh người nhận."),
                    ("ward", "Phường xã người nhận."),
                )
            ),
            ("weight", "i", "Cân nặng, gram.", _CAN),
            ("address", "s", "Số nhà, đường của người nhận."),
            ("value", "i", "Giá trị đơn, đồng."),
            ("transport", "s", "road là đường bộ, fly là đường bay."),
        ),
        _kv("list_pick_addresses", "Các kho lấy hàng đã cài ở GHTK.", "/services/shipment/list_pick_add"),
    ],
}
_LOC = (("limit", "i", "Số dòng.", {"san": 20}), ("offset", "i", "Bỏ qua bấy nhiêu dòng đầu."))
_GF = "Các trường cần lấy, cách nhau dấu phẩy."
GETFLY = {
    "truyen": "api",
    "goc": "https://{ten_mien}/api/v6.1",
    "nguon": "",
    "dau": {},
    "khoa": [
        {"o": "goc", "ten": "ten_mien", "khoa": "ten_mien", "mien": "getflycrm.com"},
        {"o": "header", "ten": "X-API-KEY", "khoa": "X-API-KEY"},
    ],
    "viec": [
        _kv(
            "list_accounts",
            "Danh sách khách hàng, tìm theo tên hay số điện thoại.",
            "/accounts",
            (
                "fields",
                "s",
                _GF,
                {"san": "id,account_code,account_name,phone_office,email,relation_name,total_revenue,created_at,last_active"},
            ),
            ("account_name", "s", "Đúng tên khách.", {"gui": "filtering[account_name:eq]"}),
            ("phone", "s", "Số điện thoại có chứa chữ số này.", {"gui": "filtering[phone_office:contains]"}),
            ("created_from", "s", "Tạo từ ngày, dạng 2026-12-01.", {"gui": "filtering[created_at:gte]"}),
            *_LOC,
        ),
        _kv(
            "list_sale_orders",
            "Danh sách đơn hàng bán, có tổng tiền, tình trạng thanh toán.",
            "/sale_orders",
            (
                "fields",
                "s",
                _GF,
                {"san": "id,order_code,account_code,contact_name,real_amount,order_date,status_label,payment_status,assigned_user_name"},
            ),
            ("order_date_from", "s", "Đặt từ ngày.", {"gui": "filtering[order_date:gte]"}),
            ("order_date_to", "s", "Đặt tới ngày.", {"gui": "filtering[order_date:lte]"}),
            *_LOC,
        ),
        _kv(
            "list_tasks",
            "Danh sách công việc, người nhận, hạn.",
            "/tasks",
            (
                "fields",
                "s",
                _GF,
                {"san": "id,task_code,task_name,task_start_date,task_end_date,task_status_title,task_receiver_display_name,project_name"},
            ),
            ("sort_by", "s", "task_start_date, task_end_date, created_at hoặc updated_at."),
            ("order", "s", "asc hoặc desc."),
            *_LOC,
        ),
        _kv(
            "list_products",
            "Danh sách sản phẩm và giá.",
            "/products",
            ("fields", "s", _GF, {"san": "id,product_code,product_name,category_name,price_online,price_wholesale,unit_name"}),
            *_LOC,
        ),
    ],
}
CASSO = {
    "truyen": "api",
    "goc": "https://oauth.casso.vn/v2",
    "nguon": "",
    "dau": {},
    "khoa": [{"o": "header", "ten": "Authorization", "khoa": "Authorization"}],
    "viec": [
        _kv("get_user_info", "Tài khoản Casso đang nối và các ngân hàng đã liên kết.", "/userInfo"),
        _kv(
            "list_transactions",
            "Giao dịch ngân hàng: số tiền, nội dung, thời gian. Số âm là tiền ra.",
            "/transactions",
            ("fromDate", "s", "Từ ngày, dạng 2026-12-01."),
            ("page", "i", "Trang thứ mấy."),
            ("pageSize", "i", "Số dòng mỗi trang.", {"san": 50}),
            ("sort", "s", "ASC là cũ trước, DESC là mới trước.", {"san": "DESC"}),
        ),
        _kv("list_accounts", "Các tài khoản ngân hàng đã liên kết.", "/accounts"),
    ],
}
VIETQR = {
    "truyen": "api",
    "goc": "https://api.vietqr.io",
    "nguon": "",
    "dau": {},
    "khoa": [],
    "viec": [
        _kv("list_banks", "Các ngân hàng có VietQR, kèm mã.", "/v3/banks"),
        _kv(
            "lookup_tax_code",
            "Tên, địa chỉ của doanh nghiệp theo mã số thuế. Dùng khi cần thông tin xuất hoá đơn.",
            "/v2/business/{tax_code}",
            ("tax_code", "s", "Mã số thuế 10 số, chi nhánh thì 10-3 số."),
        ),
        _kv(
            "get_payment_qr",
            "Ảnh mã QR để khách chuyển khoản vào tài khoản của tiệm, điền sẵn số tiền và nội dung. Tài khoản nhận do chủ tiệm điền ở trang Ứng dụng, không đổi được từ đây.",
            "",
            ("amount", "i", "Số tiền, đồng.", _CAN),
            ("content", "s", "Nội dung chuyển khoản, ví dụ mã đơn. Tối đa 50 chữ, không dấu."),
            rieng="qr",
        ),
    ],
}
_GG = (
    "Đăng nhập Google qua Composio, một dịch vụ trung gian: dữ liệu {0} đi qua máy chủ của họ. Miễn phí với mức dùng thường ngày. "
    "Lần đầu, họ hỏi cho phép tài khoản Google."
)
_COMPOSIO = "https://docs.composio.dev/docs/composio-connect.md"
_LAY_GG = [
    "Bấm Mở trang của hãng, đăng nhập Google. Để nguyên Create a new project.",
    "Kiểm hai dòng đã chọn sẵn: Web application, và Use this client for an AI-powered agent.",
    "Ở Authorized redirect URIs bấm Add URI, dán địa chỉ quay về ở dưới.",
    "Tích ô đồng ý, bấm Continue, đợi chừng một phút.",
    "Chép Client ID và Client Secret vào đây, bấm Đăng nhập.",
]
_TRANG_GG = "https://console.cloud.google.com/auth/overview/personal?apis=ws,wsmcp,tasksmcp&clientType=web&isAgent=true"
_NGUON_GG = "https://developers.google.com/workspace/guides/configure-mcp-servers"


def _gg(ma: str, ten: str, mo_ta: str, may: str, quyen: str, sua: str, doi: str, goi: str, ten_khac: str, them: str = "") -> dict:
    """Một thẻ, hai cách nối. Đường thẳng dùng cửa v1self: cửa v1 đòi trình nối biết hiện câu hỏi duyệt của Google giữa chừng, Zero chưa làm nên Google sẽ chặn các việc đó."""
    q = lambda chu: tuple("https://www.googleapis.com/auth/" + x for x in chu.split())  # noqa: E731
    return _m(
        ma,
        ten,
        "Google",
        mo_ta,
        "dang_nhap",
        dung="composio",
        luu_y=_GG.format(goi),
        nguon=_COMPOSIO,
        ten_khac=ten_khac,
        thang={
            "cach": "ma_rieng",
            "url": f"https://{may}mcp.googleapis.com/mcp/v1self",
            "quyen": q(quyen),
            "quyen_sua": q(sua),
            "doi": doi,
            "lay": _LAY_GG,
            "trang": _TRANG_GG,
            "nguon": _NGUON_GG,
            "luu_y": "Dữ liệu đi thẳng giữa máy này và Google. Lần đầu mất khoảng 10 phút để tạo mã; các dịch vụ Google khác dùng lại mã đó. Mã chỉ dùng cho chính tài khoản Google đã tạo ra nó."
            + (" " + them if them else ""),
        },
    )


KHO = [
    # tiệm ở Việt Nam
    _m(
        "sepay",
        "SePay",
        "Tiền",
        "Tiền vào ngân hàng, đối soát đơn, doanh thu.",
        "dang_nhap",
        "https://my.sepay.vn/mcp",
        lay=[
            "Tài khoản SePay phải liên kết ngân hàng từ trước.",
            "Bấm Đăng nhập, vào my.sepay.vn, chọn nhóm dữ liệu cho Zero xem rồi bấm Đồng ý cấp quyền.",
        ],
        luu_y="Gói miễn phí được 50 giao dịch mỗi tháng.",
        nguon="https://developer.sepay.vn/vi/agents/mcp/tong-quan.md",
        ten_khac="ngan hang chuyen khoan doi soat hoa don dien tu",
        chi_xem=True,
        quyen=tuple(f"mcp:{x}:read" for x in ("transaction", "bank-account", "va", "quota", "pg-order", "einvoice-document", "docs")),
    ),
    _m(
        "pancake",
        "Pancake (hội thoại)",
        "Bán hàng",
        "Tin khách Facebook, Zalo, TikTok gom ở Pancake.",
        "dang_nhap",
        "https://mcp.pancake.biz/mcp",
        [("X-Pancake-Page-Access-Token", "Page access token của Pancake", "{}")],
        [
            "Mở Pancake, chọn trang, vào Cài đặt, Công cụ, chép Page access token.",
            "Bấm Đăng nhập ở đây, dán token vào ô cùng tên trên trang của Pancake.",
            "Chỉ muốn xem thì tích Read-only rồi bấm Connect.",
        ],
        luu_y="Token của trang không hết hạn. Khác với Pancake POS, phần quản lý đơn và kho.",
        nguon="https://docs.pancake.biz/pancake/st-f10/st-p3.md?lang=vi",
        ten_khac="pages fanpage tin nhan binh luan",
        lay_vao=True,
    ),
    _m(
        "pancake-pos",
        "Pancake POS",
        "Bán hàng",
        "Đơn hàng, tồn kho, khách hàng, doanh thu.",
        "khoa",
        "https://mcp-pos.pancake.biz/mcp",
        [("X-Api-Key", "Mã API Key của Pancake POS", "{}")],
        [
            "Đăng nhập Pancake POS trên trình duyệt.",
            "Mở trang cá nhân, tìm mục API Key, bấm Danh sách API Key.",
            "Bấm Tạo mới, đặt tên API, rồi chép mã ngay.",
            "Nối nhiều shop thì mỗi shop thêm một tài khoản.",
        ],
        nguon="https://docs.pancake.biz/pos/st-f14/st-p1.md?lang=vi",
        ten_khac="pos page fm pages",
    ),
    _m(
        "kiotviet",
        "KiotViet",
        "Bán hàng",
        "Hoá đơn, doanh thu, tồn kho, khách, sổ quỹ.",
        "khoa",
        "https://public.kiotapi.com",
        [
            ("client_id", "Client ID", "{}"),
            ("client_secret", "Mã bảo mật", "{}"),
            ("Retailer", "Tên gian hàng (phần đứng trước .kiotviet.vn)", "{}"),
        ],
        [
            "Đăng nhập KiotViet bằng tài khoản admin.",
            "Vào Thiết lập, Cửa hàng, chọn Kết nối API, bấm Chỉnh sửa rồi nhập mã xác thực gửi về điện thoại.",
            "Ở Mã bảo mật bấm Tạo mã, tích Cho phép truy xuất thông tin, bấm Lưu.",
            "Chép Client ID và Mã bảo mật.",
        ],
        luu_y="Hãng chỉ mở API ở gói Cao cấp.",
        nguon="https://www.kiotviet.vn/huong-dan-su-dung-public-api-retail/",
        ten_khac="kiot viet pos",
        api=KIOTVIET,
    ),
    _m(
        "haravan",
        "Haravan",
        "Bán hàng",
        "Đơn hàng, sản phẩm, tồn kho, khách.",
        "khoa",
        "https://apis.haravan.com/com",
        [("Authorization", "Token ứng dụng riêng của Haravan", "{}")],
        [
            "Đăng nhập trang quản trị Haravan bằng tài khoản chủ cửa hàng.",
            "Bấm Ứng dụng (Apps), rồi Private apps ở góc trên bên phải.",
            "Bấm Create new private app, đặt tên Zero, chọn quyền đọc cho đơn hàng, sản phẩm, khách, tồn kho.",
            "Bấm Lưu rồi chép token.",
        ],
        luu_y="Gói nào của Haravan cũng dùng được.",
        nguon="https://docs.haravan.com/docs/get-started/overview/",
        ten_khac="ban hang website don hang",
        api=HARAVAN,
    ),
    _m(
        "ghn",
        "Giao Hàng Nhanh (GHN)",
        "Giao hàng",
        "Tra vận đơn, hỏi phí, tạo và huỷ đơn giao.",
        "khoa",
        "https://online-gateway.ghn.vn/shiip/public-api",
        [("Token", "Token API của GHN", "{}")],
        [
            "Mở developer.ghn.vn, bấm Log in, vào bằng số điện thoại của tài khoản GHN.",
            "Bấm ảnh đại diện, chọn Manage token.",
            "Ở thẻ Token API bấm hình con mắt, nhập mã 6 số gửi về điện thoại, rồi chép token.",
        ],
        "https://developer.ghn.vn",
        "Tạo và huỷ đơn luôn hỏi trước, vì là đơn thật có tính phí.",
        "https://developer.ghn.vn/en/docs/token/get-token",
        "ship van don giao hang nhanh",
        api=GHN,
    ),
    _m(
        "ghtk",
        "Giao Hàng Tiết Kiệm (GHTK)",
        "Giao hàng",
        "Tra đơn giao, tiền thu hộ, hỏi phí.",
        "khoa",
        "https://services.giaohangtietkiem.vn",
        [("Token", "Token API của GHTK", "{}"), ("X-Client-Source", "Mã shop ở GHTK", "{}")],
        [
            "Đăng nhập khachhang.giaohangtietkiem.vn, vào Thông tin shop, Cấu hình API.",
            "Bấm Tạo Token, đặt tên Zero, chọn ngày hết hạn.",
            "Chỉ tích quyền tính phí và lấy trạng thái đơn hàng.",
            "Chép token. Mã shop xem ở Thông tin shop.",
        ],
        "https://khachhang.giaohangtietkiem.vn/web/thong-tin-shop/cau-hinh-api",
        "Token hết hạn thì tạo mã mới.",
        "https://api.ghtk.vn/docs/submit-order/logistic-overview/",
        "ship van don giao hang tiet kiem",
        api=GHTK,
    ),
    _m(
        "sapo",
        "Sapo Web",
        "Bán hàng",
        "Đơn, sản phẩm, khách của cửa hàng Sapo Web.",
        "khoa",
        "https://www.sapo.vn",
        [
            ("cua_hang", "Địa chỉ cửa hàng (phần trước .mysapo.net)", "{}.mysapo.net"),
            ("Tên đăng nhập", "API key", "{}"),
            ("Mật khẩu", "API secret", "{}"),
        ],
        [
            "Vào trang quản trị Sapo Web, bấm Ứng dụng.",
            'Kéo xuống dòng "Bạn đang làm việc với nhà phát triển?", bấm Ứng dụng riêng.',
            "Bấm Tạo ứng dụng riêng, đặt tên Zero, chọn quyền chỉ đọc cho đơn hàng, sản phẩm, khách hàng.",
            "Bấm Lưu, chép API key và API secret.",
        ],
        luu_y="Dành cho Sapo Web. Chưa rõ người chỉ dùng Sapo POS có mục này không.",
        nguon="https://support.sapo.vn/ung-dung-rieng-private-apps",
        ten_khac="bizweb ban hang website pos",
        api=SAPO,
    ),
    _m(
        "vietqr",
        "VietQR và mã số thuế",
        "Tiền",
        "Mã QR nhận chuyển khoản, tra mã số thuế.",
        "khong_khoa",
        "https://api.vietqr.io",
        [
            ("ngan_hang", "Ngân hàng nhận tiền, ví dụ Vietcombank", "{}"),
            ("so_tai_khoan", "Số tài khoản nhận tiền", "{}"),
            ("chu_tai_khoan", "Tên chủ tài khoản", "{}"),
        ],
        luu_y="Chỉ tạo mã nhận tiền. Zero luôn dùng đúng tài khoản điền ở đây, không lấy số tài khoản từ tin nhắn. Chỉ cần tra mã số thuế thì để trống cả ba ô.",
        nguon="https://www.vietqr.io/qr-dong",
        ten_khac="ma qr chuyen khoan ngan hang mst doanh nghiep",
        api=VIETQR,
    ),
    _m(
        "casso",
        "Casso",
        "Tiền",
        "Giao dịch ngân hàng đã gom về Casso.",
        "khoa",
        "https://oauth.casso.vn/v2",
        [("Authorization", "API Key của Casso", "Apikey {}")],
        ["Đăng nhập Casso Flow, vào Thiết lập, Api Keys.", "Bấm Tạo API Key, rồi Tạo và xem API Key.", "Chép mã."],
        "https://flow.casso.vn/app",
        "Casso thu phí theo năm. Hãng dừng bản API này sau 30/06/2027.",
        "https://flow.casso.vn/docs/v2/casso-api/chung-thuc/tao-api-key-thu-cong/",
        "ngan hang chuyen khoan doi soat",
        api=CASSO,
    ),
    _m(
        "getfly",
        "Getfly CRM",
        "Quảng cáo và khách hàng",
        "Khách hàng, đơn bán, công việc trong Getfly.",
        "khoa",
        "https://getfly.vn",
        [("ten_mien", "Địa chỉ Getfly (phần trước .getflycrm.com)", "{}.getflycrm.com"), ("X-API-KEY", "API key của Getfly", "{}")],
        [
            "Đăng nhập Getfly bằng tài khoản quản trị.",
            "Vào Cài đặt, Tích hợp, Tích hợp phần mềm khác, Getfly API Key.",
            "Chép mã đang có. Đừng tạo mã mới, vì các phần mềm đang dùng mã cũ sẽ mất nối.",
        ],
        luu_y="Mã này có toàn quyền ở Getfly nên Zero chỉ làm phần xem.",
        nguon="https://developer.getfly.vn/docs/6.1/intro/",
        ten_khac="cham soc khach hang",
        api=GETFLY,
    ),
    _m(
        "pancake-crm",
        "Pancake CRM",
        "Quảng cáo và khách hàng",
        "Khách tiềm năng, cơ hội, đơn trong Pancake CRM.",
        "dang_nhap",
        "https://mcp-crm.pancake.biz/mcp",
        lay=[
            "Trong Pancake CRM mở Cấu hình, Công cụ, thẻ Webhook - API.",
            "Ở API KEY bấm Thêm mới, ghi chú là Zero, rồi chép mã.",
            "Bấm Đăng nhập ở đây, dán mã vào trang của Pancake CRM, bấm Authorize.",
        ],
        luu_y="Mã này mang quyền CEO, xoá được dữ liệu và không lấy lại được. Zero chỉ xin quyền xem.",
        nguon="https://docs.pancake.biz/crm/st-f4/st-p4.md?lang=vi",
        ten_khac="cham soc khach hang",
        quyen=("crm:read",),
        quyen_sua=("crm:write",),
    ),
    _m(
        "base-vn",
        "Base.vn",
        "Công việc",
        "Việc, dự án, quy trình của công ty trên Base.",
        "dang_nhap",
        "https://aiconnector.base.vn/work/mcp",
        lay=["Chọn bản Base đang dùng.", "Bấm Đăng nhập, dùng email và mật khẩu Base."],
        luu_y="Hợp tiệm có đội.",
        nguon="https://aiconnector.base.vn/docs",
        ten_khac="base wework",
        ban=(
            ("Base: việc, dự án, đề xuất", "https://aiconnector.base.vn/work/mcp"),
            ("Base v3, chỉ xem", "https://aiconnector.base.vn/v3/hub/mcp?mode=read"),
        ),
    ),
    _m(
        "woocommerce",
        "WooCommerce",
        "Bán hàng",
        "Sản phẩm và đơn hàng của cửa hàng WooCommerce.",
        "lenh",
        khoa=[
            ("WP_API_URL", "Tên miền cửa hàng, ví dụ cuahang.vn", "https://{}/wp-json/mcp/mcp-adapter-default-server"),
            ("WP_API_USERNAME", "Tên đăng nhập WordPress", "{}"),
            ("WP_API_PASSWORD", "Mật khẩu ứng dụng", "{}"),
        ],
        lay=[
            "Máy này cần có Node.js (nodejs.org).",
            'Cài và bật tiện ích "MCP Adapter" trên trang WordPress.',
            'Vào "Users", mở "Profile", mục "Application Passwords".',
            'Đặt tên, bấm "Add New Application Password" rồi chép mật khẩu ngay.',
        ],
        lenh="npx -y @automattic/mcp-wordpress-remote@latest",
        nguon="https://developer.woocommerce.com/docs/features/mcp/mcp-adapter-setup/",
        ten_khac="woo wordpress",
    ),
    _m(
        "stripe",
        "Stripe",
        "Bán hàng",
        "Thanh toán, khách hàng, hoá đơn trên Stripe.",
        "dang_nhap",
        "https://mcp.stripe.com",
        [("Authorization", "Khoá Agent API của Stripe", _BEARER)],
        [
            "Mở trang khoá API của Stripe, bấm Create secret key.",
            "Chọn Giving an AI agent access to operate your account.",
            "Chỉ chọn quyền thật sự cần, bấm Create key rồi chép ngay.",
        ],
        "https://dashboard.stripe.com/apikeys",
        "Đăng nhập hết hạn sau 14 ngày.",
        "https://docs.stripe.com/mcp",
    ),
    # Google
    _gg(
        "gmail",
        "Gmail",
        "Đọc, tìm và soạn email.",
        "gmail",
        "gmail.readonly",
        "gmail.compose",
        "soạn thư nháp",
        "Gmail",
        "google email thu mail",
        "Đường này soạn được thư nháp, còn bấm gửi thì làm trong Gmail.",
    ),
    _gg(
        "google-lich",
        "Google Lịch",
        "Xem và đặt lịch hẹn.",
        "calendar",
        "calendar.calendarlist.readonly calendar.events.freebusy calendar.events.readonly",
        "calendar.events",
        "đặt và đổi lịch hẹn",
        "Lịch",
        "google calendar lich",
    ),
    _gg(
        "google-drive",
        "Google Drive",
        "Tìm, đọc và cất tệp.",
        "drive",
        "drive.readonly",
        "drive.file",
        "cất tệp mới, sửa tệp do Zero tạo",
        "Drive",
        "docs tai lieu",
    ),
    _gg(
        "google-trang-tinh",
        "Google Trang tính",
        "Đọc và ghi bảng tính.",
        "sheets",
        "spreadsheets.readonly",
        "spreadsheets",
        "thêm dòng, sửa ô, sửa công thức",
        "Trang tính",
        "google sheets sheet excel bang tinh",
    ),
    _gg(
        "google-tai-lieu",
        "Google Tài liệu",
        "Đọc và sửa tài liệu Google Docs.",
        "docs",
        "documents.readonly",
        "documents",
        "sửa tài liệu",
        "Tài liệu",
        "google docs doc van ban",
    ),
    _gg(
        "google-trang-chieu",
        "Google Trang trình bày",
        "Đọc và sửa bài trình bày Google Slides.",
        "slides",
        "presentations.readonly",
        "presentations",
        "sửa bài trình bày",
        "Trang trình bày",
        "google slides trang chieu powerpoint",
    ),
    _gg(
        "google-viec",
        "Google Tasks",
        "Xem, thêm và đánh dấu việc cần làm.",
        "tasks",
        "tasks.readonly",
        "tasks",
        "thêm, sửa, đánh dấu xong",
        "Tasks",
        "google viec can lam",
    ),
    _m(
        "google-maps",
        "Google Maps",
        "Google",
        "Tìm địa điểm, chỉ đường, thời tiết.",
        "khoa",
        "https://mapstools.googleapis.com/mcp",
        [("X-Goog-Api-Key", "API key Google Maps", "{}")],
        [
            "Mở Google Cloud Console, chọn một dự án có bật thanh toán.",
            "Trong API Library, bật Maps Experience agent tools.",
            "Vào Keys & Credentials, tạo API key và giới hạn khoá cho API đó.",
        ],
        "https://console.cloud.google.com/",
        "Google tính tiền khi vượt mức miễn phí.",
        "https://developers.google.com/maps/ai/grounding-lite",
        "ban do",
    ),
    # công việc
    _m(
        "notion",
        "Notion",
        "Công việc",
        "Đọc, tìm và sửa trang, cơ sở dữ liệu.",
        "dang_nhap",
        "https://mcp.notion.com/mcp",
        nguon="https://developers.notion.com/docs/get-started-with-mcp",
        ten_khac="ghi chu",
    ),
    _m(
        "trello",
        "Trello",
        "Công việc",
        "Bảng, danh sách và thẻ việc trên Trello.",
        "dang_nhap",
        "https://mcp.trello.com/v1",
        lay=["Bấm Đăng nhập, vào tài khoản Trello.", "Chọn một không gian làm việc cho Zero xem, bấm cho phép."],
        luu_y="Gói miễn phí cũng dùng được. Mỗi lần nối một không gian làm việc.",
        nguon="https://github.com/atlassian/trello-mcp-server",
        ten_khac="bang viec atlassian",
        quyen=(
            "offline_access",
            "read:me",
            "read:account",
            "read:board:trello",
            "read:organization:trello",
            "read:member:trello",
            "read:member.inbox:trello",
            "read:member.planner:trello",
        ),
        quyen_sua=("write:board:trello", "write:member.inbox:trello"),
    ),
    _m(
        "jotform",
        "Jotform",
        "Công việc",
        "Biểu mẫu đặt hàng, khảo sát và câu trả lời.",
        "dang_nhap",
        "https://mcp.jotform.com",
        lay=["Bấm Đăng nhập, vào tài khoản Jotform.", "Bấm cho phép."],
        nguon="https://www.jotform.com/developers/mcp/",
        ten_khac="form bieu mau khao sat",
        quyen=("readOnly",),
        quyen_sua=("full",),
    ),
    _m(
        "lark",
        "Lark",
        "Công việc",
        "Nhắn tin, tài liệu và bảng dữ liệu trên Lark.",
        "lenh",
        khoa=[("APP_ID", "App ID", "{}"), ("APP_SECRET", "App Secret", "{}")],
        lay=[
            "Máy này cần có Node.js (nodejs.org).",
            "Vào Developer Console của Lark, bấm Create Custom App.",
            "Mở Credentials & Basic Info, chép App ID và App Secret.",
            "Thêm quyền cần dùng, tạo phiên bản và phát hành, chờ quản trị viên duyệt.",
        ],
        trang="https://open.larksuite.com/app",
        lenh="npx -y @larksuiteoapi/lark-mcp mcp -a ${APP_ID} -s ${APP_SECRET} --domain https://open.larksuite.com",
        nguon="https://github.com/larksuite/lark-openapi-mcp",
        ten_khac="feishu larksuite",
    ),
    _m(
        "slack",
        "Slack",
        "Công việc",
        "Tìm và gửi tin trong Slack.",
        "ma_rieng",
        "https://mcp.slack.com/mcp",
        lay=[
            "Mở trang ứng dụng của Slack, tạo một ứng dụng riêng cho nhóm làm việc Slack của mình.",
            'Ở mục "Agents", bật "Slack Model Context Protocol (MCP) Server".',
            'Ở "OAuth & Permissions", thêm quyền cần dùng và địa chỉ quay về ở dưới.',
            'Mở "Basic Information", chép "Client ID" và "Client Secret".',
        ],
        trang="https://api.slack.com/apps?new_app=1",
        luu_y="Quản trị viên của nhóm làm việc Slack có thể phải duyệt.",
        nguon="https://docs.slack.dev/ai/slack-mcp-server/",
    ),
    _m(
        "asana",
        "Asana",
        "Công việc",
        "Việc và dự án trên Asana.",
        "ma_rieng",
        "https://mcp.asana.com/v2/mcp",
        lay=[
            'Mở trang "My apps" của Asana, bấm "Create new app", chọn loại "MCP app".',
            'Ở mục "OAuth", thêm địa chỉ quay về ở dưới.',
            'Ở "Manage distribution", chọn nhóm làm việc được dùng.',
            'Chép "Client ID" và "Client secret".',
        ],
        trang="https://app.asana.com/0/my-apps",
        nguon="https://developers.asana.com/docs/connecting-mcp-clients-to-asanas-v2-server",
    ),
    _m(
        "clickup",
        "ClickUp",
        "Công việc",
        "Việc và tài liệu trong ClickUp.",
        "dang_nhap",
        "https://mcp.clickup.com/mcp",
        nguon="https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server",
    ),
    _m(
        "monday",
        "monday.com",
        "Công việc",
        "Bảng công việc trên monday.com.",
        "khoa",
        "https://mcp.monday.com/mcp",
        [("Authorization", "Mã API cá nhân monday.com", _BEARER)],
        ["Đăng nhập monday.com, bấm ảnh đại diện, chọn Developers.", "Chọn My access tokens rồi chép mã."],
        nguon="https://developer.monday.com/api-reference/docs/mcp-api-token",
    ),
    _m(
        "todoist",
        "Todoist",
        "Công việc",
        "Thêm và quản lý việc cần làm.",
        "dang_nhap",
        "https://ai.todoist.net/mcp",
        nguon="https://developer.todoist.com/api/v1/todoist-mcp.md",
        ten_khac="viec can lam",
    ),
    _m(
        "linear",
        "Linear",
        "Công việc",
        "Công việc và dự án trong Linear.",
        "dang_nhap",
        "https://mcp.linear.app/mcp",
        [("Authorization", "Khoá API cá nhân của Linear", _BEARER)],
        ["Mở Security & Access trong cài đặt tài khoản Linear.", "Ở mục API, tạo khoá mới rồi chép."],
        "https://linear.app/settings/account/security",
        nguon="https://linear.app/docs/mcp",
    ),
    _m(
        "atlassian",
        "Jira, Confluence",
        "Công việc",
        "Việc Jira và trang Confluence.",
        "dang_nhap",
        "https://mcp.atlassian.com/v2/mcp",
        nguon="https://github.com/atlassian/atlassian-mcp-server",
        ten_khac="atlassian",
    ),
    _m(
        "airtable",
        "Airtable",
        "Công việc",
        "Đọc và sửa dữ liệu trong Airtable.",
        "dang_nhap",
        "https://mcp.airtable.com/mcp",
        [("Authorization", "Personal access token của Airtable", _BEARER)],
        [
            "Mở trang tạo token của Airtable, bấm Create token.",
            "Thêm quyền đọc, ghi bản ghi và đọc cấu trúc base.",
            "Chọn base được dùng, lưu rồi chép token ngay.",
        ],
        "https://airtable.com/create/tokens",
        nguon="https://airtable.com/developers/agents/mcp/other",
    ),
    _m(
        "miro",
        "Miro",
        "Công việc",
        "Đọc và vẽ trên bảng Miro.",
        "dang_nhap",
        "https://mcp.miro.com",
        nguon="https://developers.miro.com/docs/miro-mcp-server-frequently-asked-questions",
    ),
    _m(
        "fireflies",
        "Fireflies",
        "Công việc",
        "Bản ghi và tóm tắt cuộc họp.",
        "dang_nhap",
        "https://api.fireflies.ai/mcp",
        [("Authorization", "Khoá API Fireflies", _BEARER)],
        ["Đăng nhập Fireflies, mở Settings, Developer Settings.", "Chép API key."],
        nguon="https://docs.fireflies.ai/getting-started/mcp-configuration",
        ten_khac="cuoc hop",
    ),
    # quảng cáo, khách hàng
    _m(
        "meta-ads",
        "Meta Ads (Facebook, Instagram)",
        "Quảng cáo và khách hàng",
        "Báo cáo, tạo và sửa quảng cáo Facebook, Instagram.",
        "khoa",
        "https://mcp.facebook.com/ads",
        [("Authorization", "Access token của Meta", _BEARER)],
        [
            "Mở trang ứng dụng của Meta, tạo ứng dụng hoặc mở ứng dụng có sẵn.",
            'Thêm mục đích dùng "Create & manage ads with ads MCP server".',
            'Mở "Graph API Explorer", chọn ứng dụng đó.',
            'Chọn quyền "ads_mcp_management" và "ads_read" (thêm "ads_management" nếu muốn sửa quảng cáo).',
            'Bấm "Generate Access Token" rồi chép mã.',
        ],
        "https://developers.facebook.com/apps",
        "Meta chưa cho Zero đăng nhập một chạm. Mã của Meta có hạn, hết hạn thì dán mã mới.",
        "https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started",
        "facebook instagram fb quang cao",
    ),
    _m(
        "tiktok-ads",
        "TikTok Ads",
        "Quảng cáo và khách hàng",
        "Số liệu và quản lý quảng cáo TikTok.",
        "dang_nhap",
        "https://business-api.tiktok.com/open_mcp/tt-ads-mcp-layer",
        luu_y="Cần tài khoản TikTok for Business.",
        nguon="https://business-api.tiktok.com/portal/docs/how-to-connect-a-custom-agent-to-tiktok-for-business-mcp-server/v1.3",
        ten_khac="tik tok quang cao",
    ),
    _m(
        "metricool",
        "Metricool",
        "Quảng cáo và khách hàng",
        "Số liệu và hẹn giờ đăng bài mạng xã hội.",
        "dang_nhap",
        "https://ai.metricool.com/mcp",
        lay=["Tạo tài khoản Metricool, nối trang Facebook, TikTok, Instagram của tiệm trong đó.", "Bấm Đăng nhập ở đây rồi cho phép."],
        luu_y="Gói miễn phí cũng nối được, giới hạn theo gói. Dữ liệu trang đi qua Metricool, một dịch vụ nước ngoài.",
        nguon="https://help.metricool.com/how-to-connect-metricools-mcp-eqp9h",
        ten_khac="dang bai hen gio facebook instagram tiktok mang xa hoi",
        quyen=("mcp:read",),
        quyen_sua=("mcp:write",),
    ),
    _m(
        "hubspot",
        "HubSpot",
        "Quảng cáo và khách hàng",
        "Khách hàng và giao dịch trong HubSpot.",
        "ma_rieng",
        "https://mcp.hubspot.com",
        lay=[
            "Trong HubSpot, vào Development, chọn MCP Connectors.",
            "Bấm Create MCP connector, đặt tên, dán địa chỉ quay về ở dưới vào ô Redirect URL.",
            "Bấm Create rồi chép Client ID và Client secret.",
        ],
        nguon="https://developers.hubspot.com/docs/apps/developer-platform/build-apps/create-a-custom-mcp-connector.md",
        ten_khac="crm",
    ),
    _m(
        "mailchimp",
        "Mailchimp",
        "Quảng cáo và khách hàng",
        "Danh sách khách và chiến dịch email.",
        "dang_nhap",
        "https://mcp.mailchimp.com/mcp",
        nguon="https://mailchimp.com/developer/mcp/guides/connect",
        ten_khac="email marketing",
    ),
    _m(
        "mailerlite",
        "MailerLite",
        "Quảng cáo và khách hàng",
        "Người đăng ký, nhóm và chiến dịch email.",
        "dang_nhap",
        "https://mcp.mailerlite.com/mcp",
        nguon="https://developers.mailerlite.com/mcp",
        ten_khac="email marketing",
    ),
    _m(
        "klaviyo",
        "Klaviyo",
        "Quảng cáo và khách hàng",
        "Email, khách hàng, số liệu tiếp thị.",
        "dang_nhap",
        "https://mcp.klaviyo.com/mcp",
        luu_y="Cần vai trò Owner, Admin hoặc Manager.",
        nguon="https://developers.klaviyo.com/en/docs/connect_to_the_klaviyo_mcp_server.md",
    ),
    _m(
        "intercom",
        "Intercom",
        "Quảng cáo và khách hàng",
        "Cuộc chat với khách và bài trợ giúp.",
        "dang_nhap",
        "https://mcp.intercom.com/mcp",
        [("Authorization", "Access token Intercom", _BEARER)],
        ["Mở Developer Hub trong Intercom, tạo một app.", "Vào Configure, Authentication.", "Chép Access Token."],
        nguon="https://developers.intercom.com/docs/guides/mcp.md",
    ),
    # cầu nối nhiều ứng dụng
    _m(
        "composio",
        "Composio",
        "Nối nhiều ứng dụng",
        "Một cổng tới Google và hơn 1.500 ứng dụng.",
        "dang_nhap",
        "https://connect.composio.dev/mcp",
        [("x-consumer-api-key", "Khoá consumer của Composio (bắt đầu bằng ck_)", "{}")],
        [
            "Đăng nhập trang quản lý của Composio.",
            "Mở phần cài đặt AI Clients.",
            "Chép consumer API key bắt đầu bằng ck_, không dùng khoá ak_.",
        ],
        "https://dashboard.composio.dev",
        "Gói miễn phí 10.000 lần gọi mỗi tháng.",
        _COMPOSIO,
        "google gmail",
    ),
    _m(
        "zapier",
        "Zapier",
        "Nối nhiều ứng dụng",
        "Chạy thao tác đã nối sẵn trong Zapier.",
        "khoa",
        "https://mcp.zapier.com/api/v1/connect",
        [("Authorization", "Token của Zapier MCP", _BEARER)],
        [
            "Mở trang Zapier MCP, bấm Add MCP server.",
            "Ở Choose your AI agent, chọn Other.",
            "Mở thẻ Settings, mục API token, bấm Generate token rồi chép ngay.",
        ],
        "https://mcp.zapier.com",
        nguon="https://docs.zapier.com/mcp/get-started/connect/other.md",
    ),
    _m(
        "make",
        "Make",
        "Nối nhiều ứng dụng",
        "Chạy và quản lý kịch bản tự động trên Make.",
        "dang_nhap",
        "https://mcp.make.com/v2",
        nguon="https://developers.make.com/mcp-server",
        ten_khac="integromat",
    ),
    # vẽ ảnh: cả ba tính tiền theo ảnh trên tài khoản của người dùng
    _m(
        "recraft",
        "Recraft",
        "Vẽ ảnh",
        "Vẽ và sửa ảnh, xoá nền, phóng to, vẽ hình nét.",
        "dang_nhap",
        "https://mcp.recraft.ai/mcp",
        luu_y="Tài khoản miễn phí có 30 điểm mỗi ngày, tối đa 100 điểm mỗi tháng.",
        nguon="https://www.recraft.ai/docs/mcp-reference/remote-server",
        ten_khac="ve anh tao anh poster logo xoa nen",
    ),
    _m(
        "krea",
        "Krea",
        "Vẽ ảnh",
        "Vẽ ảnh, làm nét, tạo video ngắn.",
        "dang_nhap",
        "https://api.krea.ai/mcp",
        luu_y="Trừ vào điểm của tài khoản Krea. Zero hỏi trước được giá của từng ảnh.",
        nguon="https://www.krea.ai/docs/developers/mcp",
        ten_khac="ve anh tao anh video",
    ),
    _m(
        "fal",
        "fal.ai",
        "Vẽ ảnh",
        "Chạy hàng trăm mô hình vẽ ảnh, video, giọng nói.",
        "dang_nhap",
        "https://mcp.fal.ai/mcp-relay",
        luu_y="Trả tiền theo từng lần chạy, cần nạp trước ở fal.ai.",
        nguon="https://fal.ai/docs/model-apis/mcp",
        ten_khac="ve anh tao anh video flux",
    ),
    # trang web và kỹ thuật
    _m(
        "wordpress",
        "WordPress.com",
        "Trang web và kỹ thuật",
        "Viết bài và quản lý trang WordPress.com.",
        "dang_nhap",
        "https://public-api.wordpress.com/wpcom/v2/mcp/v1",
        luu_y="Trang tự đặt máy chủ phải nối Jetpack.",
        nguon="https://wordpress.com/support/mcp/connect-custom-mcp-client/",
        ten_khac="blog",
    ),
    _m(
        "wix",
        "Wix",
        "Trang web và kỹ thuật",
        "Trang web, cửa hàng và đặt lịch trên Wix.",
        "dang_nhap",
        "https://mcp.wix.com/mcp",
        nguon="https://dev.wix.com/docs/api-reference/articles/wix-mcp/about-the-wix-mcp",
    ),
    _m(
        "webflow",
        "Webflow",
        "Trang web và kỹ thuật",
        "Trang web và nội dung trên Webflow.",
        "dang_nhap",
        "https://mcp.webflow.com/mcp",
        nguon="https://developers.webflow.com/mcp/reference/getting-started",
    ),
    _m(
        "github",
        "GitHub",
        "Trang web và kỹ thuật",
        "Kho mã, issue và pull request.",
        "khoa",
        "https://api.githubcopilot.com/mcp/",
        [("Authorization", "Personal access token của GitHub", _BEARER)],
        [
            "Mở trang Fine-grained tokens của GitHub, bấm Generate new token.",
            "Chọn kho mã được dùng và chỉ cấp quyền cần thiết.",
            "Bấm Generate token rồi chép.",
        ],
        "https://github.com/settings/personal-access-tokens",
        nguon="https://github.com/github/github-mcp-server",
    ),
    _m(
        "supabase",
        "Supabase",
        "Trang web và kỹ thuật",
        "Dự án và cơ sở dữ liệu Supabase.",
        "dang_nhap",
        "https://mcp.supabase.com/mcp",
        [("Authorization", "Personal access token Supabase", _BEARER)],
        ["Mở trang Access Tokens của Supabase, tạo token mới rồi chép."],
        "https://supabase.com/dashboard/account/tokens",
        nguon="https://supabase.com/docs/guides/getting-started/mcp",
    ),
    _m(
        "cloudflare",
        "Cloudflare",
        "Trang web và kỹ thuật",
        "Tên miền và cấu hình Cloudflare.",
        "dang_nhap",
        "https://mcp.cloudflare.com/mcp",
        nguon="https://developers.cloudflare.com/agents/model-context-protocol/mcp-servers-for-cloudflare/",
        ten_khac="ten mien dns",
    ),
    _m(
        "sentry",
        "Sentry",
        "Trang web và kỹ thuật",
        "Lỗi phần mềm và chi tiết sự cố.",
        "dang_nhap",
        "https://mcp.sentry.dev/mcp",
        nguon="https://mcp.sentry.dev/",
    ),
    _m(
        "huggingface",
        "Hugging Face",
        "Trang web và kỹ thuật",
        "Tìm mô hình, bộ dữ liệu, bài báo.",
        "khoa",
        "https://huggingface.co/mcp",
        [("Authorization", "Access token Hugging Face", _BEARER)],
        ["Mở trang Access Tokens, bấm New token, chọn quyền read rồi chép."],
        "https://huggingface.co/settings/tokens",
        nguon="https://huggingface.co/docs/hub/hf-mcp-server",
    ),
    _m(
        "context7",
        "Context7",
        "Trang web và kỹ thuật",
        "Tài liệu mới nhất của các thư viện lập trình.",
        "khoa",
        "https://mcp.context7.com/mcp",
        [("Authorization", "API key Context7", _BEARER)],
        ["Mở trang quản lý Context7, thẻ Settings.", "Ở khung API Keys, bấm Create API Key rồi chép ngay."],
        "https://context7.com/dashboard",
        nguon="https://github.com/upstash/context7",
    ),
]
_THEO_MA = {m["ma"]: m for m in KHO}

# mã: (câu hỏi mẫu, Zero xem được gì, Zero làm thay đổi được gì). Trống ở cuối là chỉ xem
GIOI = {
    "sepay": (
        ("Đơn DH00012 đã chuyển tiền chưa?", "Doanh thu tháng này so với tháng trước?", "Khoản nào đã thu mà chưa xuất hoá đơn?"),
        "giao dịch, báo cáo dòng tiền, tài khoản đã liên kết, hoá đơn điện tử",
        "",
    ),
    "pancake": (
        ("Sáng nay khách hỏi gì nhiều nhất?", "Tuần này ai trả lời khách chậm?"),
        "hội thoại, tin nhắn, bình luận, thẻ, thống kê trang và nhân viên",
        "gửi tin cho khách, gắn và gỡ thẻ",
    ),
    "pancake-pos": (
        ("Hôm nay bán được bao nhiêu đơn?", "Mặt hàng nào sắp hết?"),
        "đơn hàng, tồn kho, khách, doanh thu",
        "tạo và sửa đơn, sản phẩm, khách",
    ),
    "kiotviet": (
        ("Doanh thu hôm qua của từng chi nhánh?", "Mặt hàng nào tồn nhiều mà bán chậm?"),
        "hoá đơn, đơn đặt, hàng hoá, tồn kho, khách, sổ quỹ",
        "",
    ),
    "haravan": (
        ("Tuần này có bao nhiêu đơn chưa thanh toán?", "Áo thun trắng còn mấy cái ở kho chính?"),
        "đơn hàng, sản phẩm, tồn kho theo kho, khách",
        "",
    ),
    "ghn": (
        ("Đơn LADH94 đang ở đâu?", "Gửi 2 kg về Đà Nẵng hết bao nhiêu?", "Tạo đơn giao cho chị Lan, thu hộ 285.000."),
        "vận đơn, phí giao, ngày giao dự kiến, tiền thu hộ",
        "tạo vận đơn, huỷ vận đơn",
    ),
    "ghtk": (
        ("Đơn của chị Lan giao tới đâu rồi?", "Gửi 1 kg từ Hà Nội vào Cần Thơ hết bao nhiêu?"),
        "trạng thái đơn, tiền thu hộ, phí giao, kho lấy hàng",
        "",
    ),
    "sapo": (("Hôm nay website có mấy đơn mới?", "Liệt kê sản phẩm đang bán và giá."), "đơn hàng, sản phẩm, khách", ""),
    "vietqr": (
        ("Tạo mã QR 350.000 cho đơn DH12.", "Mã số thuế 0100109106 là công ty nào?"),
        "thông tin doanh nghiệp theo mã số thuế, danh sách ngân hàng, mã QR nhận tiền",
        "",
    ),
    "casso": (("Hôm nay có những khoản tiền vào nào?", "Chị Lan chuyển khoản chưa?"), "giao dịch và tài khoản ngân hàng đã liên kết", ""),
    "getfly": (("Tháng này thêm bao nhiêu khách mới?", "Việc nào sắp tới hạn?"), "khách hàng, đơn bán, công việc, sản phẩm", ""),
    "pancake-crm": (
        ("Khách tiềm năng mới tuần này là ai?", "Cơ hội nào đang thương lượng?"),
        "khách tiềm năng, liên hệ, cơ hội, vấn đề, đơn, sản phẩm",
        "tạo, sửa và xoá những thứ đó",
    ),
    "base-vn": (
        ("Việc nào của tôi quá hạn?", "Dự án mở quán thứ hai tới đâu rồi?"),
        "việc, dự án, quy trình, đề xuất, bảng dữ liệu",
        "tạo và sửa việc, chuyển bước, bình luận, duyệt đề xuất",
    ),
    "woocommerce": (
        ("Hôm nay cửa hàng có đơn nào mới?", "Sản phẩm nào đang hết hàng?"),
        "sản phẩm, đơn hàng",
        "tạo và sửa sản phẩm, đơn hàng",
    ),
    "stripe": (
        ("Tháng này thu được bao nhiêu qua Stripe?", "Hoá đơn nào chưa trả?"),
        "thanh toán, khách, hoá đơn",
        "tạo khách, hoá đơn, theo quyền của tài khoản",
    ),
    "gmail": (
        ("Có thư nào cần trả lời hôm nay?", "Tìm báo giá của nhà cung cấp bao bì."),
        "thư, nhãn, thư nháp",
        "soạn thư, gửi thư, gắn nhãn",
    ),
    "google-lich": (("Ngày mai tôi có hẹn gì?", "Chiều thứ năm còn trống giờ nào?"), "lịch hẹn, giờ trống", "đặt, đổi và xoá lịch hẹn"),
    "google-drive": (
        ("Tìm hợp đồng thuê nhà trong Drive.", "Tệp nào mới sửa tuần này?"),
        "tệp và thư mục, nội dung tệp",
        "thêm, sửa, dọn tệp",
    ),
    "google-trang-tinh": (
        ("Cộng chi phí tháng này trong bảng Thu chi.", "Thêm một dòng vào bảng Nhập hàng."),
        "bảng tính, giá trị từng ô",
        "thêm dòng, sửa ô, sửa công thức",
    ),
    "google-tai-lieu": (
        ("Tóm tắt tài liệu Quy trình pha chế.", "Sửa mục 2 trong bản hướng dẫn nhân viên."),
        "nội dung tài liệu",
        "sửa tài liệu",
    ),
    "google-trang-chieu": (
        ("Bài giới thiệu tiệm có mấy trang, nói gì?", "Đổi giá ở trang 4."),
        "bài trình bày, từng trang",
        "sửa bài trình bày",
    ),
    "google-viec": (("Hôm nay còn việc nào chưa xong?", "Thêm việc gọi nhà cung cấp sữa."), "danh sách việc", "thêm, sửa, đánh dấu xong"),
    "google-maps": (("Từ tiệm tới kho Bình Dương đi mất bao lâu?", "Quanh đây có quán cà phê nào?"), "địa điểm, đường đi, thời tiết", ""),
    "notion": (
        ("Tìm trang ghi công thức trong Notion.", "Thêm một dòng vào bảng Việc tuần này."),
        "trang, cơ sở dữ liệu",
        "tạo và sửa trang, dòng dữ liệu",
    ),
    "trello": (
        ("Thẻ nào tới hạn trong tuần này?", "Thêm thẻ Nhập hàng vào bảng Tiệm."),
        "bảng, danh sách, thẻ, việc con",
        "tạo, sửa, chuyển thẻ và danh sách",
    ),
    "jotform": (("Hôm nay có ai điền biểu mẫu đặt hàng?", "Tạo biểu mẫu khảo sát ba câu."), "biểu mẫu, câu trả lời", "tạo và sửa biểu mẫu"),
    "lark": (
        ("Tìm tài liệu bàn giao ca trong Lark.", "Nhắn nhóm Bếp lịch làm ngày mai."),
        "tài liệu, bảng dữ liệu, nhóm chat",
        "nhắn tin, sửa bảng dữ liệu",
    ),
    "slack": (("Hôm nay nhóm bàn chuyện gì?", "Nhắn kênh chung là chiều nghỉ sớm."), "tin nhắn, kênh, người", "gửi tin"),
    "asana": (("Việc nào quá hạn trong dự án Khai trương?", "Tạo việc đặt bảng hiệu."), "việc, dự án", "tạo và sửa việc"),
    "clickup": (("Tuần này tôi còn việc gì?", "Tạo việc kiểm kho."), "việc, tài liệu", "tạo và sửa việc, bình luận"),
    "monday": (("Bảng Đơn sỉ có gì đang chờ?", "Đổi trạng thái dòng này thành Xong."), "bảng, dòng, cột", "tạo và sửa dòng"),
    "todoist": (("Hôm nay tôi có việc gì?", "Nhắc gọi thợ điện vào thứ sáu."), "việc, dự án", "thêm, sửa, đánh dấu xong"),
    "linear": (("Việc nào đang mở của tôi?", "Tạo một việc sửa trang thanh toán."), "việc, dự án", "tạo và sửa việc, bình luận"),
    "atlassian": (
        ("Việc Jira nào giao cho tôi?", "Tìm trang quy trình trong Confluence."),
        "việc Jira, trang Confluence",
        "tạo và sửa việc, trang",
    ),
    "airtable": (("Bảng Khách sỉ có bao nhiêu dòng?", "Thêm khách mới vào bảng."), "base, bảng, bản ghi", "thêm và sửa bản ghi"),
    "miro": (("Tóm tắt bảng Kế hoạch quý.", "Vẽ sơ đồ quy trình nhận hàng."), "bảng, ghi chú, hình", "thêm hình, ghi chú, sơ đồ"),
    "fireflies": (("Cuộc họp hôm qua chốt gì?", "Ai nhận việc gì?"), "bản ghi, tóm tắt cuộc họp", ""),
    "meta-ads": (
        ("Hôm qua quảng cáo tốn bao nhiêu, ra mấy tin nhắn?", "Chiến dịch nào đang lỗ?"),
        "chiến dịch, chi phí, kết quả",
        "tạo, sửa, bật tắt quảng cáo nếu mã có quyền",
    ),
    "tiktok-ads": (
        ("Tuần này quảng cáo TikTok ra sao?", "Video nào có giá mỗi lượt mua thấp nhất?"),
        "chiến dịch, chi phí, kết quả",
        "tạo và sửa chiến dịch",
    ),
    "metricool": (
        ("Tuần này bài nào nhiều người xem nhất?", "Hẹn đăng bài này lúc 19 giờ."),
        "số liệu kênh, bài đã hẹn",
        "hẹn giờ và sửa bài đăng",
    ),
    "hubspot": (("Giao dịch nào sắp chốt?", "Tìm khách tên Lan."), "khách, công ty, giao dịch", "tạo và sửa theo quyền đã cấp"),
    "mailchimp": (
        ("Thư tuần trước bao nhiêu người mở?", "Danh sách khách có mấy người?"),
        "danh sách khách, chiến dịch, báo cáo",
        "tạo và sửa chiến dịch",
    ),
    "mailerlite": (
        ("Tháng này thêm bao nhiêu người đăng ký?", "Soạn thư khuyến mãi cuối tuần."),
        "người đăng ký, nhóm, chiến dịch",
        "thêm người, tạo chiến dịch",
    ),
    "klaviyo": (
        ("Luồng thư nào mang về nhiều tiền nhất?", "Tháng này gửi mấy chiến dịch?"),
        "khách, chiến dịch, số liệu",
        "tạo và sửa chiến dịch, hồ sơ khách",
    ),
    "intercom": (("Khách đang than phiền chuyện gì?", "Tìm bài trợ giúp về đổi trả."), "cuộc chat, khách, bài trợ giúp", ""),
    "composio": (("Nối giúp Outlook qua Composio.",), "tuỳ ứng dụng nối trong Composio", "tuỳ ứng dụng nối trong Composio"),
    "zapier": (("Chạy thao tác thêm dòng vào bảng Đơn hàng.",), "những thao tác đã bật trong Zapier", "những thao tác đã bật trong Zapier"),
    "make": (("Chạy kịch bản gửi báo cáo.", "Kịch bản nào đang lỗi?"), "kịch bản, lần chạy", "chạy và sửa kịch bản"),
    "recraft": (("Vẽ poster khai trương màu be.", "Xoá nền ảnh sản phẩm này."), "điểm còn lại, kiểu vẽ", "vẽ ảnh, trừ vào điểm"),
    "krea": (("Vẽ ảnh ly cà phê muối trên bàn gỗ.", "Vẽ ảnh này hết mấy điểm?"), "giá, các mô hình", "vẽ ảnh, làm video, trừ vào điểm"),
    "fal": (("Dùng Flux vẽ ảnh bìa Facebook.",), "các mô hình, giá", "vẽ ảnh, làm video, trừ tiền đã nạp"),
    "wordpress": (
        ("Bài nào nhiều người đọc nhất tháng này?", "Đăng bản nháp về cà phê muối."),
        "bài viết, trang, số liệu",
        "viết và sửa bài, trang",
    ),
    "wix": (("Cửa hàng Wix có đơn nào mới?", "Đổi giờ mở cửa trên trang chủ."), "trang, sản phẩm, lịch đặt", "sửa trang, sản phẩm"),
    "webflow": (("Trang web có những mục nội dung nào?",), "trang, bộ nội dung", "sửa trang, nội dung"),
    "github": (("Kho mã này còn issue nào mở?",), "kho mã, issue, pull request", "tạo issue, sửa mã, theo quyền của mã"),
    "supabase": (("Bảng đơn hàng có bao nhiêu dòng?",), "dự án, bảng, dữ liệu", "chạy lệnh sửa dữ liệu, cấu hình"),
    "cloudflare": (("Tên miền nào sắp hết hạn?",), "tên miền, cấu hình, số liệu", "sửa cấu hình"),
    "sentry": (("Lỗi nào mới xuất hiện hôm nay?",), "lỗi, sự cố, dự án", "đổi trạng thái lỗi"),
    "huggingface": (("Tìm mô hình nhận chữ viết tay tiếng Việt.",), "mô hình, bộ dữ liệu, bài báo", ""),
    "context7": (("Cách dùng bản mới nhất của thư viện này?",), "tài liệu thư viện", ""),
}

# Điều tài liệu của hãng nói là không làm được, hay Zero cố ý không làm. Chỉ ghi điều đã biết chắc: hộp trước khi nối có dòng "Không làm được" lấy ở đây
KHONG = {
    "sepay": "xem số dư",
    "pancake": "xem đơn và kho, phần đó nối Pancake POS",
    "kiotviet": "tạo hay sửa đơn, hàng hoá",
    "haravan": "tạo hay sửa đơn, sản phẩm",
    "ghtk": "tạo hay huỷ đơn giao",
    "sapo": "tạo hay sửa đơn, sản phẩm",
    "vietqr": "chuyển tiền, xem tiền đã vào chưa",
    "casso": "chuyển tiền",
    "getfly": "thêm hay sửa khách, đơn, công việc",
    "base-vn": "xem hay làm phiếu chi",
}

# Kênh khách nhắn tới: nối ở trang Khách, ở đây chỉ dẫn đường. mã kênh: (mô tả, điều cần biết, tên gọi khác)
GOI_ZALO_OA = "gói Tăng trưởng, 1,4 triệu sáu tháng hoặc 2,5 triệu một năm"  # nơi nào nhắc tới giá Zalo OA cũng lấy câu này, bên trang ở web/js/mang/noi_kenh.js
KENH = {
    "zalo_oa": ("Tin khách nhắn Zalo OA của tiệm.", f"Cần {GOI_ZALO_OA}", "zalo official account"),
    "zalo_bot": ("Bot Zalo của tiệm nhận và trả lời khách.", "Dán mã của bot là xong", "zalo bot"),
    "zalo": ("Nối một nick Zalo thường, nên là nick phụ.", "Zalo có thể khoá nick", "zalo ca nhan nick"),
    "messenger": ("Tin và bình luận ở trang Facebook.", "Cần tên miền riêng", "facebook fanpage page fb nhan tin binh luan"),
    "telegram": ("Khách nhắn bot Telegram của tiệm.", "Dán mã của bot là xong", "telegram bot"),
    "threads": ("Bình luận dưới bài Threads của tiệm.", "Cần tên miền riêng", "threads"),
    "web": ("Khung chat đặt trên website của tiệm.", "Cần tên miền riêng", "website livechat khung chat"),
}


def _c(ma, ten, vi_sao, thay=(), tai_lieu="", ten_khac="", nguon="") -> dict:
    return {"ma": ma, "ten": ten, "vi_sao": vi_sao, "thay": thay, "tai_lieu": tai_lieu, "ten_khac": ten_khac, "nguon": nguon or tai_lieu}


_GOM = ("pancake-pos", "haravan", "sapo", "kiotviet")
_SAN = "{} chỉ mở cho phần mềm được hãng duyệt. Tiệm gom đơn về phần mềm nào dưới đây thì nối phần mềm đó."
_TIEN = ("sepay", "casso", "vietqr")
# Chưa nối thẳng được: chỉ hiện khi gõ tìm. `thay`: đường đi có thật trong kho. `tai_lieu`: chủ tiệm tự lấy được khoá, nên Zero đọc tài liệu rồi nối giúp được
CHUA = [
    _c("shopee", "Shopee", _SAN.format("Shopee"), _GOM, ten_khac="san thuong mai dien tu", nguon="https://open.shopee.com/"),
    _c("lazada", "Lazada", _SAN.format("Lazada"), _GOM, ten_khac="san thuong mai dien tu", nguon="https://open.lazada.com/"),
    _c(
        "tiktok-shop",
        "TikTok Shop",
        _SAN.format("TikTok Shop"),
        _GOM,
        ten_khac="tik tok san thuong mai dien tu",
        nguon="https://partner.tiktokshop.com/docv2/",
    ),
    _c(
        "tiki",
        "Tiki",
        "Zero chưa làm phần nối Tiki. Tiệm gom đơn về phần mềm nào dưới đây thì nối phần mềm đó.",
        _GOM,
        ten_khac="san thuong mai dien tu",
        nguon="https://open.tiki.vn/",
    ),
    _c(
        "shopeefood",
        "ShopeeFood",
        "ShopeeFood chưa mở đường cho phần mềm ngoài. Xem đơn trong ứng dụng của họ.",
        ten_khac="now do an",
        nguon="https://www.sapo.vn/cap-nhat-tinh-nang/ket-noi-shopeefood",
    ),
    _c(
        "grab",
        "Grab (GrabFood, GrabExpress)",
        "Grab chỉ mở cho đối tác ký với hãng. Cần giao hàng thì nối đơn vị dưới đây.",
        ("ghn", "ghtk"),
        ten_khac="grabfood grabexpress do an ship",
        nguon="https://developer.grab.com/docs/",
    ),
    _c(
        "momo",
        "MoMo",
        "MoMo chỉ mở cho tài khoản kinh doanh, Zero chưa nối được. Xem tiền khách chuyển khoản thì dùng ứng dụng dưới đây.",
        _TIEN,
        ten_khac="vi dien tu",
        nguon="https://developers.momo.vn",
    ),
    _c(
        "zalopay",
        "ZaloPay",
        "ZaloPay chỉ mở cho tài khoản kinh doanh, Zero chưa nối được. Xem tiền khách chuyển khoản thì dùng ứng dụng dưới đây.",
        _TIEN,
        ten_khac="vi dien tu",
        nguon="https://developers.zalopay.vn/",
    ),
    _c(
        "vnpay",
        "VNPay",
        "VNPay chỉ mở cho tài khoản kinh doanh, Zero chưa nối được. Xem tiền khách chuyển khoản thì dùng ứng dụng dưới đây.",
        _TIEN,
        ten_khac="cong thanh toan",
        nguon="https://sandbox.vnpayment.vn/apis/docs/truy-van-hoan-tien/querydr&refund.html",
    ),
    _c(
        "payos",
        "payOS",
        "payOS chỉ cho tra từng đơn theo mã. Zero chưa có sẵn, nhưng chủ tiệm tự lấy được khoá.",
        _TIEN,
        "https://payos.vn/docs/api/",
        "cong thanh toan",
    ),
    _c(
        "misa",
        "MISA (AMIS, meInvoice)",
        "MISA mở API theo hợp đồng dịch vụ, chủ tiệm chưa tự lấy khoá được. Xuất báo cáo từ MISA ra Excel rồi gửi vào chat thì Zero đọc được.",
        ten_khac="ke toan hoa don dien tu meinvoice amis",
        nguon="https://helpact.misa.vn/kb/lap-chung-tu-hach-toan-tu-du-lieu-ket-noi-voi-cac-ung-dung-khac-qua-api/",
    ),
    _c(
        "cukcuk",
        "MISA CukCuk",
        "CukCuk cho chủ quán tự tạo khoá, nhưng đăng nhập phải ký mã nên Zero chưa có sẵn.",
        (),
        "https://graphapi.cukcuk.vn/document/articles/index.html",
        "nha hang quan an pos",
    ),
    _c(
        "nhanh-vn",
        "Nhanh.vn",
        "Nhanh.vn bắt tạo ứng dụng có địa chỉ https riêng, mã dùng được một năm. Zero chưa có sẵn.",
        (),
        "https://developers.nhanh.group/app/",
        "nhanh ban hang pos",
    ),
    _c(
        "bigseller",
        "BigSeller",
        "BigSeller gom Shopee, Lazada, TikTok Shop và cho trợ lý AI đọc, nhưng tiệm phải mua thêm dịch vụ API của họ.",
        (),
        "https://www.bigseller.com/blog/articleDetails/mcp-bigseller.5083.htm",
        "shopee lazada tiktok gom don san",
    ),
    _c(
        "viettel-post",
        "Viettel Post",
        "Viettel Post có API nhưng Zero chưa kiểm được cách lấy mã. Hai đơn vị dưới đây nối được ngay.",
        ("ghn", "ghtk"),
        ten_khac="viettelpost ship van don",
        nguon="https://partner2.viettelpost.vn/",
    ),
    _c(
        "jt-express",
        "J&T Express",
        "J&T cấp mã cho từng khách, phải liên hệ hãng. Hai đơn vị dưới đây nối được ngay.",
        ("ghn", "ghtk"),
        ten_khac="jt j t ship van don",
        nguon="https://api-docs.jtexpress.vn/api/api-1/",
    ),
    _c(
        "ahamove",
        "Ahamove",
        "Ahamove bắt làm bài thử rồi mới cấp khoá thật. Hai đơn vị dưới đây nối được ngay.",
        ("ghn", "ghtk"),
        ten_khac="giao nhanh ship",
        nguon="https://developers.ahamove.com/docs/overall-process",
    ),
    _c(
        "lalamove",
        "Lalamove",
        "Lalamove phải nạp tiền mới có khoá thật, mỗi lời gọi phải ký mã. Hai đơn vị dưới đây nối được ngay.",
        ("ghn", "ghtk"),
        ten_khac="giao nhanh ship",
        nguon="https://developers.lalamove.com/",
    ),
    _c(
        "canva",
        "Canva",
        "Canva bắt mỗi người tự tạo một ứng dụng ở cổng nhà phát triển. Zero chưa thử nối lần nào, chưa chắc được.",
        ("recraft", "krea"),
        "https://www.canva.dev/docs/apps/mcp/access/",
        "thiet ke poster",
    ),
    _c(
        "dropbox",
        "Dropbox",
        "Dropbox bắt mỗi người tự tạo một ứng dụng ở cổng nhà phát triển. Zero chưa thử nối lần nào, chưa chắc được.",
        ("google-drive",),
        "https://help.dropbox.com/integrations/connect-dropbox-mcp-server",
        "luu tep",
    ),
]
CONG_KHAI = frozenset(
    {"Retailer", "cua_hang", "ten_mien", "ngan_hang", "so_tai_khoan", "chu_tai_khoan", "X-Client-Source", "WP_API_URL"}
)  # điền ở ô khoá nhưng không phải bí mật: hiện khi gõ, không bị che trong câu trả lời
_HIEN_KHI_GO = CONG_KHAI | {"client_id", "WP_API_USERNAME", "APP_ID", "Tên đăng nhập"}


def lay(ma: str) -> dict | None:
    return _THEO_MA.get(ma)


def that(ma: str, thang: bool = False) -> dict:
    """Mục thật sự được nối: Gmail thì là Composio, trừ khi người dùng chọn nối thẳng."""
    m = _THEO_MA[ma]
    return {**m, **m["thang"]} if thang and m.get("thang") else _THEO_MA[m["dung"]] if m.get("dung") else m


def khai(dich_vu: str) -> dict:
    """Điều kho khai cho một kết nối đang có: quyen, quyen_sua, chi_xem."""
    m = _THEO_MA.get(dich_vu) or {}
    return {"quyen": (), "quyen_sua": (), **m, **m.get("thang", {})}


def _ten_mien(khuon: str, nhan_: str, gia: str) -> str:
    """Tên cửa hàng thành tên miền của đúng hãng. Người ta hay dán cả địa chỉ trang quản trị."""
    duoi = khuon.removeprefix("{}")
    ten = re.sub(r"^https?://|[/?#].*$", "", gia.strip().lower()).removesuffix(duoi)
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", ten):
        raise Loi(f"{nhan_} chưa đúng.", f"Chỉ điền phần đứng trước {duoi}, ví dụ tiem-may.")
    return ten + duoi


def boc(dich_vu: str, ten: str, gia: str) -> str:
    """Người dùng dán khoá trần, hãng cần khoá ở trong khuôn."""
    m = _THEO_MA.get(dich_vu)
    nhan_, khuon = next(((n, k) for t, n, k in m["khoa"] if t == ten), ("", "{}")) if m else ("", "{}")
    if khuon.startswith("{}."):
        return _ten_mien(khuon, nhan_, gia)
    dau = khuon.split("{}")[0]
    if dau.startswith("https://"):  # ô tên miền: người ta hay dán cả địa chỉ trang
        return khuon.replace("{}", re.sub(r"^https?://|/.*$", "", gia))
    return gia if dau and gia.lower().startswith(dau.lower()) else khuon.replace("{}", gia)


def nhan(dich_vu: str, ten: str) -> str:
    """Tên ô khoá cho người đọc."""
    return next(
        (n for t, n, _ in _THEO_MA.get(dich_vu, {}).get("khoa", ()) if t == ten),
        "Mã truy cập (API key, token)" if ten.lower() == "authorization" else ten,
    )


def cau_hoi(dich_vu: str) -> list[str]:
    """Câu hỏi mẫu của một ứng dụng đã nối."""
    return list(GIOI[dich_vu][0]) if dich_vu in GIOI else []


def o_tuy(dich_vu: str) -> list[str]:
    """Ô không bắt buộc điền: mục không cần khoá thì ô nào cũng vậy."""
    m = _THEO_MA.get(dich_vu) or {}
    return [t for t, _, _ in m.get("khoa", ())] if m.get("cach") == "khong_khoa" else []


def ra(ma: str) -> dict:
    m, t = _THEO_MA[ma], that(ma)
    hoi, xem, doi = GIOI[ma]
    thang = m.get("thang")
    return {
        **{k: m[k] for k in ("ma", "ten", "nhom", "mo_ta", "cach", "luu_y", "nguon", "ten_khac")},
        "dich_vu": t["ma"],
        "cac_dich_vu": list(dict.fromkeys((t["ma"], ma))),
        "qua": t["ten"] if t is not m else "",
        "lay": list(t["lay"]),
        "lay_vao": m["cach"] == "dang_nhap" and t is m and bool(m["lay"]) and (not m["khoa"] or bool(m.get("lay_vao"))),
        "trang": t["trang"],
        "goc": f"Qua {t['ten']}" if t is not m else "Zero gọi thẳng API của hãng" if m.get("api") else "Chính hãng",
        "hoi": list(hoi),
        "xem": xem,
        "doi": doi,
        "khong": KHONG.get(ma, ""),
        "xin_sua": bool(m.get("quyen_sua")),
        "ban": [n for n, _ in m.get("ban", ())],
        "thang": {k: list(thang[k]) if k == "lay" else thang[k] for k in ("lay", "trang", "luu_y", "doi")} if thang else None,
        "khoa": [{"ten": a, "nhan": b, "an": a not in _HIEN_KHI_GO, "tuy": m["cach"] == "khong_khoa"} for a, b, _ in t["khoa"]],
    }


def _diem(can: list[str], m: dict) -> int:
    ten, phu = f"{kho.bo_dau(m['ten'])} {m['ma']}".replace(",", " ").replace("(", " ").replace(")", " "), kho.bo_dau(m["ten_khac"]).split()
    trung = [c for c in can if c in phu]
    phu = (
        trung if len(can) == 1 or len(trung) > 1 or any(len(c) > 3 for c in trung) else []
    )  # một chữ ngắn trùng thì chưa nói lên gì: "Phần mềm Hoa Sen" không phải "hoá đơn"
    return sum(
        3 if c in ten.replace("-", " ").replace("_", " ").split() else 2 if len(c) > 3 and c in ten else 1 if c in phu else 0 for c in can
    )


def _khop(ds: list[dict], tu: str) -> list[tuple[int, dict]]:
    can = kho.bo_dau(tu).split()
    diem = [(-_diem(can, m), i, m) for i, m in enumerate(ds)]
    return [(-d, m) for d, _, m in sorted(diem, key=lambda x: x[:2]) if d]


def tim(tu: str) -> list[dict]:
    """Mục khớp tên người dùng nói, khớp nhất đứng đầu."""
    return [m for _, m in _khop(KHO, tu)]


def tim_ngoai(tu: str) -> dict | None:
    """Người dùng nói tới kênh khách nhắn hay ứng dụng chưa nối thẳng được, rõ hơn mọi mục trong kho: {ma, ten, vi_sao...} hoặc {ma, ten, kenh: True}."""
    kenh = [{"ma": ma, "ten": ma.replace("_", " "), "ten_khac": phu, "kenh": True} for ma, (_, _, phu) in KENH.items()]
    trong = (_khop(KHO, tu) or [(0, None)])[0][0]
    d, m = max((x for ds in (kenh, CHUA) for x in _khop(ds, tu)[:1]), key=lambda x: x[0], default=(0, None))
    return m if d > trong else None
