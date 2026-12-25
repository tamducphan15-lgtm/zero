"""Kho ứng dụng có sẵn. Địa chỉ, câu lệnh, chỗ lấy khoá đều tra từ tài liệu của chính hãng ngày 24/12/2026, nguồn ghi ở `nguon`. Địa chỉ MCP nào cũng đã gõ thử bước dò (không đăng nhập) cùng ngày.

`cach`: dang_nhap (bấm là mở trang của hãng), khoa (dán khoá), lenh (chạy chương trình trên máy, cần khoá), ma_rieng (hãng bắt tạo ứng dụng riêng, dán Client ID rồi mới đăng nhập).
`khoa`: [(tên header, biến hay ô; nhãn người đọc; khuôn, {} là chỗ khoá)]. `lay`: từng bước lấy khoá hay Client ID.

Đã tra mà cố ý không đưa vào, vì người dùng bấm vào sẽ không nối được: Figma, Gamma, Vercel, Canva, Dropbox, Square (chỉ nhận ứng dụng hãng đã duyệt), Calendly (địa chỉ quay về phải là HTTPS công khai),
Shopify (không có địa chỉ cho ứng dụng ngoài), PayPal (địa chỉ trong tài liệu và máy chủ không khớp nhau), MySpa (không có API công khai). Sapo, Haravan, Nhanh.vn, Zalo OA không có MCP: nối bằng lệnh mẫu của hãng."""
import re

from . import kho

_BEARER = "Bearer {}"


def _m(ma, ten, nhom, mo_ta, cach, url="", khoa=(), lay=(), trang="", luu_y="", nguon="", ten_khac="", **them) -> dict:
    return {"ma": ma, "ten": ten, "nhom": nhom, "mo_ta": mo_ta, "cach": cach, "url": url, "khoa": khoa, "lay": lay, "trang": trang, "luu_y": luu_y, "nguon": nguon, "ten_khac": ten_khac, **them}


def _kv(ten: str, mo_ta: str, duong: str, *vao: tuple) -> dict:
    kieu = {"i": {"type": "integer"}, "b": {"type": "boolean"}, "s": {"type": "string"}, "ds": {"type": "array", "items": {"type": "integer"}}}
    return {"ten": ten, "mo_ta": mo_ta, "cach": "GET", "duong": duong, "kieu_than": "", "vao": [{"ten": t, "o": "path" if "{" + t + "}" in duong else "query", "khuon": {**kieu[k], "description": m},
                                                                                                "can": "{" + t + "}" in duong} for t, k, m in vao]}


_TRANG = (("pageSize", "i", "Số dòng mỗi trang, mặc định 20, tối đa 100."), ("currentItem", "i", "Bắt đầu từ dòng này, trang sau thì cộng pageSize."), ("orderBy", "s", "Tên trường để sắp xếp."),
          ("orderDirection", "s", "Asc hoặc Desc."), ("lastModifiedFrom", "s", "Chỉ lấy thứ thay đổi từ lúc này, dạng 2026-12-01T00:00:00."))
_BAN = (("branchIds", "ds", "Mã chi nhánh."), ("customerIds", "ds", "Mã khách."), ("customerCode", "s", "Mã khách dạng chữ."), ("status", "ds", "Tình trạng."), ("includePayment", "b", "Kèm thông tin thanh toán."),
        ("toDate", "s", "Thay đổi tới lúc này."))
KIOTVIET = {"truyen": "api", "goc": "https://public.kiotapi.com", "nguon": "", "dau": {}, "khoa": [{"o": "cap", "ten": "https://id.kiotviet.vn/connect/token", "khoa": "PublicApi.Access", "truong": "scopes"},
                                                                                                 {"o": "header", "ten": "Retailer", "khoa": "Retailer"}], "viec": [
    _kv("list_invoices", "Danh sách hoá đơn bán hàng, có tổng tiền, khách, chi nhánh. Doanh thu tính từ đây.", "/invoices", ("fromPurchaseDate", "s", "Từ ngày bán, dạng 2026-12-01T00:00:00."), ("toPurchaseDate", "s", "Đến ngày bán."), *_BAN, *_TRANG),
    _kv("get_invoice", "Một hoá đơn theo mã số.", "/invoices/{id}", ("id", "s", "Mã số hoá đơn.")),
    _kv("list_orders", "Danh sách đơn đặt hàng.", "/orders", *_BAN, *_TRANG),
    _kv("get_order", "Một đơn đặt hàng theo mã số.", "/orders/{id}", ("id", "s", "Mã số đơn.")),
    _kv("list_products", "Danh sách hàng hoá, giá, tồn kho.", "/products", ("name", "s", "Tìm theo tên."), ("includeInventory", "b", "Kèm tồn kho."), ("categoryId", "i", "Nhóm hàng."), ("isActive", "b", "Chỉ hàng đang bán."), *_TRANG),
    _kv("get_product", "Một mặt hàng theo mã số.", "/products/{id}", ("id", "s", "Mã số hàng.")),
    _kv("list_customers", "Danh sách khách hàng, tìm theo tên, số điện thoại.", "/customers", ("name", "s", "Tên khách."), ("contactNumber", "s", "Số điện thoại."), ("code", "s", "Mã khách."), ("includeTotal", "b", "Kèm tổng mua, điểm."), *_TRANG),
    _kv("list_branches", "Danh sách chi nhánh.", "/branches", *_TRANG[:2]),
    _kv("list_cashflow", "Sổ quỹ: phiếu thu, phiếu chi.", "/cashflow", ("startDate", "s", "Từ ngày."), ("endDate", "s", "Đến ngày."), ("isReceipt", "b", "true là phiếu thu, false là phiếu chi."), ("branchIds", "ds", "Mã chi nhánh."), *_TRANG[:2]),
]}
_GG = ("Zero nối {0} qua Composio, một dịch vụ trung gian. Composio giữ phép đăng nhập Google thay anh chị, và dữ liệu {0} đi qua máy chủ của họ. Gói miễn phí được 10.000 lần gọi mỗi tháng. "
       "Lần này anh chị đăng nhập Composio. Lần đầu dùng {0} thì Composio đưa đường dẫn để cho phép tài khoản Google.")
_COMPOSIO = "https://docs.composio.dev/docs/composio-connect.md"

KHO = [
    # bán hàng
    _m("pancake-pos", "Pancake POS", "Bán hàng", "Đơn hàng, tồn kho, khách hàng, doanh thu.", "khoa", "https://mcp-pos.pancake.biz/mcp", [("X-Api-Key", "Mã API Key của Pancake POS", "{}")],
       ["Đăng nhập Pancake POS trên trình duyệt.", "Mở trang cá nhân, tìm mục API Key, bấm Danh sách API Key.", "Bấm Tạo mới, đặt tên API, rồi chép mã ngay.", "Nối nhiều shop thì mỗi shop thêm một tài khoản."],
       nguon="https://docs.pancake.biz/pos/st-f14/st-p1.md?lang=vi", ten_khac="pos page fm pages"),
    _m("kiotviet", "KiotViet", "Bán hàng", "Xem hoá đơn, doanh thu, hàng hoá, tồn kho, khách, sổ quỹ.", "khoa", "https://public.kiotapi.com",
       [("client_id", "Client ID", "{}"), ("client_secret", "Mã bảo mật", "{}"), ("Retailer", "Tên gian hàng (phần đứng trước .kiotviet.vn)", "{}")],
       ["Đăng nhập KiotViet bằng tài khoản admin.", "Vào Thiết lập, Cửa hàng, chọn Kết nối API, bấm Chỉnh sửa rồi nhập mã xác thực gửi về điện thoại.", "Ở Mã bảo mật bấm Tạo mã, tích Cho phép truy xuất thông tin, bấm Lưu.", "Chép Client ID và Mã bảo mật."], luu_y="Hãng chỉ mở API ở gói Cao cấp. Zero chỉ xem, không sửa.",
       nguon="https://www.kiotviet.vn/huong-dan-su-dung-public-api-retail/", ten_khac="kiot viet pos", api=KIOTVIET),
    _m("woocommerce", "WooCommerce", "Bán hàng", "Sản phẩm và đơn hàng của cửa hàng WooCommerce.", "lenh", khoa=[("WP_API_URL", "Tên miền cửa hàng, ví dụ cuahang.vn", "https://{}/wp-json/mcp/mcp-adapter-default-server"), ("WP_API_USERNAME", "Tên đăng nhập WordPress", "{}"), ("WP_API_PASSWORD", "Mật khẩu ứng dụng", "{}")],
       lay=["Máy này cần có Node.js (nodejs.org).", "Cài và bật tiện ích \"MCP Adapter\" trên trang WordPress.", "Vào \"Users\", mở \"Profile\", mục \"Application Passwords\".", "Đặt tên, bấm \"Add New Application Password\" rồi chép mật khẩu ngay."],
       lenh="npx -y @automattic/mcp-wordpress-remote@latest", nguon="https://developer.woocommerce.com/docs/features/mcp/mcp-adapter-setup/", ten_khac="woo wordpress"),
    _m("stripe", "Stripe", "Bán hàng", "Thanh toán, khách hàng, hoá đơn trên Stripe.", "dang_nhap", "https://mcp.stripe.com", [("Authorization", "Khoá Agent API của Stripe", _BEARER)],
       ["Mở trang khoá API của Stripe, bấm Create secret key.", "Chọn Giving an AI agent access to operate your account.", "Chỉ chọn quyền thật sự cần, bấm Create key rồi chép ngay."], "https://dashboard.stripe.com/apikeys",
       "Đăng nhập hết hạn sau 14 ngày.", "https://docs.stripe.com/mcp"),
    # quảng cáo, khách hàng
    _m("meta-ads", "Meta Ads (Facebook, Instagram)", "Quảng cáo và khách hàng", "Báo cáo, tạo và sửa quảng cáo Facebook, Instagram.", "khoa", "https://mcp.facebook.com/ads", [("Authorization", "Access token của Meta", _BEARER)],
       ["Mở trang ứng dụng của Meta, tạo ứng dụng hoặc mở ứng dụng có sẵn.", "Thêm mục đích dùng \"Create & manage ads with ads MCP server\".", "Mở \"Graph API Explorer\", chọn ứng dụng đó.", "Chọn quyền \"ads_mcp_management\" và \"ads_read\" (thêm \"ads_management\" nếu muốn sửa quảng cáo).", "Bấm \"Generate Access Token\" rồi chép mã."],
       "https://developers.facebook.com/apps", "Meta chưa cho Zero đăng nhập một chạm. Mã của Meta có hạn, hết hạn thì dán mã mới.",
       "https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started", "facebook instagram fb quang cao"),
    _m("tiktok-ads", "TikTok Ads", "Quảng cáo và khách hàng", "Số liệu và quản lý quảng cáo TikTok.", "dang_nhap", "https://business-api.tiktok.com/open_mcp/tt-ads-mcp-layer", luu_y="Cần tài khoản TikTok for Business.",
       nguon="https://business-api.tiktok.com/portal/docs/how-to-connect-a-custom-agent-to-tiktok-for-business-mcp-server/v1.3", ten_khac="tik tok quang cao"),
    _m("hubspot", "HubSpot", "Quảng cáo và khách hàng", "Khách hàng và giao dịch trong HubSpot.", "ma_rieng", "https://mcp.hubspot.com", lay=["Trong HubSpot, vào Development, chọn MCP Connectors.", "Bấm Create MCP connector, đặt tên, dán địa chỉ quay về ở dưới vào ô Redirect URL.", "Bấm Create rồi chép Client ID và Client secret."],
       nguon="https://developers.hubspot.com/docs/apps/developer-platform/build-apps/create-a-custom-mcp-connector.md", ten_khac="crm"),
    _m("mailchimp", "Mailchimp", "Quảng cáo và khách hàng", "Danh sách khách và chiến dịch email.", "dang_nhap", "https://mcp.mailchimp.com/mcp", nguon="https://mailchimp.com/developer/mcp/guides/connect", ten_khac="email marketing"),
    _m("mailerlite", "MailerLite", "Quảng cáo và khách hàng", "Người đăng ký, nhóm và chiến dịch email.", "dang_nhap", "https://mcp.mailerlite.com/mcp", nguon="https://developers.mailerlite.com/mcp", ten_khac="email marketing"),
    _m("klaviyo", "Klaviyo", "Quảng cáo và khách hàng", "Email, khách hàng, số liệu tiếp thị.", "dang_nhap", "https://mcp.klaviyo.com/mcp", luu_y="Cần vai trò Owner, Admin hoặc Manager.", nguon="https://developers.klaviyo.com/en/docs/connect_to_the_klaviyo_mcp_server.md"),
    _m("intercom", "Intercom", "Quảng cáo và khách hàng", "Cuộc chat với khách và bài trợ giúp.", "dang_nhap", "https://mcp.intercom.com/mcp", [("Authorization", "Access token Intercom", _BEARER)],
       ["Mở Developer Hub trong Intercom, tạo một app.", "Vào Configure, Authentication.", "Chép Access Token."], nguon="https://developers.intercom.com/docs/guides/mcp.md"),
    # Google
    _m("gmail", "Gmail", "Google", "Đọc, tìm, soạn và gửi email.", "dang_nhap", dung="composio", luu_y=_GG.format("Gmail"), nguon=_COMPOSIO, ten_khac="google email thu mail"),
    _m("google-lich", "Google Lịch", "Google", "Xem và đặt lịch hẹn.", "dang_nhap", dung="composio", luu_y=_GG.format("Lịch"), nguon=_COMPOSIO, ten_khac="google calendar lich"),
    _m("google-drive", "Google Drive", "Google", "Tìm, đọc và cất tệp.", "dang_nhap", dung="composio", luu_y=_GG.format("Drive"), nguon=_COMPOSIO, ten_khac="docs tai lieu"),
    _m("google-trang-tinh", "Google Trang tính", "Google", "Đọc và ghi bảng tính.", "dang_nhap", dung="composio", luu_y=_GG.format("Trang tính"), nguon=_COMPOSIO, ten_khac="google sheets sheet excel bang tinh"),
    _m("google-maps", "Google Maps", "Google", "Tìm địa điểm, chỉ đường, thời tiết.", "khoa", "https://mapstools.googleapis.com/mcp", [("X-Goog-Api-Key", "API key Google Maps", "{}")],
       ["Mở Google Cloud Console, chọn một dự án có bật thanh toán.", "Trong API Library, bật Maps Experience agent tools.", "Vào Keys & Credentials, tạo API key và giới hạn khoá cho API đó."], "https://console.cloud.google.com/", "Google tính tiền khi vượt mức miễn phí.",
       "https://developers.google.com/maps/ai/grounding-lite", "ban do"),
    # cầu nối nhiều ứng dụng
    _m("composio", "Composio", "Nối nhiều ứng dụng", "Một cổng tới Gmail, Drive, Lịch, Trang tính và hơn 1.500 ứng dụng.", "dang_nhap", "https://connect.composio.dev/mcp", [("x-consumer-api-key", "Khoá consumer của Composio (bắt đầu bằng ck_)", "{}")],
       ["Đăng nhập trang quản lý của Composio.", "Mở phần cài đặt AI Clients.", "Chép consumer API key bắt đầu bằng ck_, không dùng khoá ak_."], "https://dashboard.composio.dev", "Gói miễn phí 10.000 lần gọi mỗi tháng.", _COMPOSIO, "google gmail"),
    _m("zapier", "Zapier", "Nối nhiều ứng dụng", "Chạy thao tác trên hàng nghìn ứng dụng đã nối trong Zapier.", "khoa", "https://mcp.zapier.com/api/v1/connect", [("Authorization", "Token của Zapier MCP", _BEARER)],
       ["Mở trang Zapier MCP, bấm Add MCP server.", "Ở Choose your AI agent, chọn Other.", "Mở thẻ Settings, mục API token, bấm Generate token rồi chép ngay."], "https://mcp.zapier.com", nguon="https://docs.zapier.com/mcp/get-started/connect/other.md"),
    _m("make", "Make", "Nối nhiều ứng dụng", "Chạy và quản lý kịch bản tự động trên Make.", "dang_nhap", "https://mcp.make.com/v2", nguon="https://developers.make.com/mcp-server", ten_khac="integromat"),
    # công việc
    _m("notion", "Notion", "Công việc", "Đọc, tìm và sửa trang, cơ sở dữ liệu.", "dang_nhap", "https://mcp.notion.com/mcp", nguon="https://developers.notion.com/docs/get-started-with-mcp", ten_khac="ghi chu"),
    _m("lark", "Lark", "Công việc", "Nhắn tin, tài liệu và bảng dữ liệu trên Lark.", "lenh", khoa=[("APP_ID", "App ID", "{}"), ("APP_SECRET", "App Secret", "{}")],
       lay=["Máy này cần có Node.js (nodejs.org).", "Vào Developer Console của Lark, bấm Create Custom App.", "Mở Credentials & Basic Info, chép App ID và App Secret.", "Thêm quyền cần dùng, tạo phiên bản và phát hành, chờ quản trị viên duyệt."], trang="https://open.larksuite.com/app",
       lenh="npx -y @larksuiteoapi/lark-mcp mcp -a ${APP_ID} -s ${APP_SECRET} --domain https://open.larksuite.com", nguon="https://github.com/larksuite/lark-openapi-mcp", ten_khac="feishu larksuite"),
    _m("slack", "Slack", "Công việc", "Tìm và gửi tin trong Slack.", "ma_rieng", "https://mcp.slack.com/mcp", lay=["Mở trang ứng dụng của Slack, tạo một ứng dụng riêng cho nhóm làm việc Slack của mình.", "Ở mục \"Agents\", bật \"Slack Model Context Protocol (MCP) Server\".", "Ở \"OAuth & Permissions\", thêm quyền cần dùng và địa chỉ quay về ở dưới.", "Mở \"Basic Information\", chép \"Client ID\" và \"Client Secret\"."], trang="https://api.slack.com/apps?new_app=1",
       luu_y="Quản trị viên của nhóm làm việc Slack có thể phải duyệt.", nguon="https://docs.slack.dev/ai/slack-mcp-server/"),
    _m("asana", "Asana", "Công việc", "Việc và dự án trên Asana.", "ma_rieng", "https://mcp.asana.com/v2/mcp", lay=["Mở trang \"My apps\" của Asana, bấm \"Create new app\", chọn loại \"MCP app\".", "Ở mục \"OAuth\", thêm địa chỉ quay về ở dưới.", "Ở \"Manage distribution\", chọn nhóm làm việc được dùng.", "Chép \"Client ID\" và \"Client secret\"."],
       trang="https://app.asana.com/0/my-apps", nguon="https://developers.asana.com/docs/connecting-mcp-clients-to-asanas-v2-server"),
    _m("clickup", "ClickUp", "Công việc", "Việc và tài liệu trong ClickUp.", "dang_nhap", "https://mcp.clickup.com/mcp", nguon="https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server"),
    _m("monday", "monday.com", "Công việc", "Bảng công việc trên monday.com.", "khoa", "https://mcp.monday.com/mcp", [("Authorization", "Mã API cá nhân monday.com", _BEARER)],
       ["Đăng nhập monday.com, bấm ảnh đại diện, chọn Developers.", "Chọn My access tokens rồi chép mã."], nguon="https://developer.monday.com/api-reference/docs/mcp-api-token"),
    _m("todoist", "Todoist", "Công việc", "Thêm và quản lý việc cần làm.", "dang_nhap", "https://ai.todoist.net/mcp", nguon="https://developer.todoist.com/api/v1/todoist-mcp.md", ten_khac="viec can lam"),
    _m("linear", "Linear", "Công việc", "Công việc và dự án trong Linear.", "dang_nhap", "https://mcp.linear.app/mcp", [("Authorization", "Khoá API cá nhân của Linear", _BEARER)], ["Mở Security & Access trong cài đặt tài khoản Linear.", "Ở mục API, tạo khoá mới rồi chép."],
       "https://linear.app/settings/account/security", nguon="https://linear.app/docs/mcp"),
    _m("atlassian", "Jira, Confluence", "Công việc", "Việc Jira và trang Confluence.", "dang_nhap", "https://mcp.atlassian.com/v2/mcp", nguon="https://github.com/atlassian/atlassian-mcp-server", ten_khac="atlassian trello"),
    _m("airtable", "Airtable", "Công việc", "Đọc và sửa dữ liệu trong Airtable.", "dang_nhap", "https://mcp.airtable.com/mcp", [("Authorization", "Personal access token của Airtable", _BEARER)],
       ["Mở trang tạo token của Airtable, bấm Create token.", "Thêm quyền đọc, ghi bản ghi và đọc cấu trúc base.", "Chọn base được dùng, lưu rồi chép token ngay."], "https://airtable.com/create/tokens", nguon="https://airtable.com/developers/agents/mcp/other"),
    _m("miro", "Miro", "Công việc", "Đọc và vẽ trên bảng Miro.", "dang_nhap", "https://mcp.miro.com", nguon="https://developers.miro.com/docs/miro-mcp-server-frequently-asked-questions"),
    _m("fireflies", "Fireflies", "Công việc", "Bản ghi và tóm tắt cuộc họp.", "dang_nhap", "https://api.fireflies.ai/mcp", [("Authorization", "Khoá API Fireflies", _BEARER)], ["Đăng nhập Fireflies, mở Settings, Developer Settings.", "Chép API key."],
       nguon="https://docs.fireflies.ai/getting-started/mcp-configuration", ten_khac="cuoc hop"),
    # trang web và kỹ thuật
    _m("wordpress", "WordPress.com", "Trang web và kỹ thuật", "Viết bài và quản lý trang WordPress.com.", "dang_nhap", "https://public-api.wordpress.com/wpcom/v2/mcp/v1", luu_y="Trang tự đặt máy chủ phải nối Jetpack.", nguon="https://wordpress.com/support/mcp/connect-custom-mcp-client/", ten_khac="blog"),
    _m("wix", "Wix", "Trang web và kỹ thuật", "Trang web, cửa hàng và đặt lịch trên Wix.", "dang_nhap", "https://mcp.wix.com/mcp", nguon="https://dev.wix.com/docs/api-reference/articles/wix-mcp/about-the-wix-mcp"),
    _m("webflow", "Webflow", "Trang web và kỹ thuật", "Trang web và nội dung trên Webflow.", "dang_nhap", "https://mcp.webflow.com/mcp", nguon="https://developers.webflow.com/mcp/reference/getting-started"),
    _m("github", "GitHub", "Trang web và kỹ thuật", "Kho mã, issue và pull request.", "khoa", "https://api.githubcopilot.com/mcp/", [("Authorization", "Personal access token của GitHub", _BEARER)],
       ["Mở trang Fine-grained tokens của GitHub, bấm Generate new token.", "Chọn kho mã được dùng và chỉ cấp quyền cần thiết.", "Bấm Generate token rồi chép."], "https://github.com/settings/personal-access-tokens", nguon="https://github.com/github/github-mcp-server"),
    _m("supabase", "Supabase", "Trang web và kỹ thuật", "Dự án và cơ sở dữ liệu Supabase.", "dang_nhap", "https://mcp.supabase.com/mcp", [("Authorization", "Personal access token Supabase", _BEARER)], ["Mở trang Access Tokens của Supabase, tạo token mới rồi chép."],
       "https://supabase.com/dashboard/account/tokens", nguon="https://supabase.com/docs/guides/getting-started/mcp"),
    _m("cloudflare", "Cloudflare", "Trang web và kỹ thuật", "Tên miền và cấu hình Cloudflare.", "dang_nhap", "https://mcp.cloudflare.com/mcp", nguon="https://developers.cloudflare.com/agents/model-context-protocol/mcp-servers-for-cloudflare/", ten_khac="ten mien dns"),
    _m("sentry", "Sentry", "Trang web và kỹ thuật", "Lỗi phần mềm và chi tiết sự cố.", "dang_nhap", "https://mcp.sentry.dev/mcp", nguon="https://mcp.sentry.dev/"),
    _m("huggingface", "Hugging Face", "Trang web và kỹ thuật", "Tìm mô hình, bộ dữ liệu, bài báo.", "khoa", "https://huggingface.co/mcp", [("Authorization", "Access token Hugging Face", _BEARER)], ["Mở trang Access Tokens, bấm New token, chọn quyền read rồi chép."], "https://huggingface.co/settings/tokens",
       nguon="https://huggingface.co/docs/hub/hf-mcp-server"),
    _m("context7", "Context7", "Trang web và kỹ thuật", "Tài liệu mới nhất của các thư viện lập trình.", "khoa", "https://mcp.context7.com/mcp", [("Authorization", "API key Context7", _BEARER)], ["Mở trang quản lý Context7, thẻ Settings.", "Ở khung API Keys, bấm Create API Key rồi chép ngay."], "https://context7.com/dashboard",
       nguon="https://github.com/upstash/context7"),
    # vẽ ảnh: cả ba tính tiền theo ảnh trên tài khoản của người dùng
    _m("recraft", "Recraft", "Vẽ ảnh", "Vẽ và sửa ảnh, xoá nền, phóng to, vẽ hình nét.", "dang_nhap", "https://mcp.recraft.ai/mcp", luu_y="Tài khoản miễn phí có 30 điểm mỗi ngày, tối đa 100 điểm mỗi tháng.",
       nguon="https://www.recraft.ai/docs/mcp-reference/remote-server", ten_khac="ve anh tao anh poster logo xoa nen"),
    _m("krea", "Krea", "Vẽ ảnh", "Vẽ ảnh, làm nét, tạo video ngắn bằng nhiều mô hình khác nhau.", "dang_nhap", "https://api.krea.ai/mcp", luu_y="Trừ vào điểm của tài khoản Krea. Zero hỏi trước được giá của từng ảnh.",
       nguon="https://www.krea.ai/docs/developers/mcp", ten_khac="ve anh tao anh video"),
    _m("fal", "fal.ai", "Vẽ ảnh", "Chạy hàng trăm mô hình vẽ ảnh, video, giọng nói.", "dang_nhap", "https://mcp.fal.ai/mcp-relay", luu_y="Trả tiền theo từng lần chạy, cần nạp trước ở fal.ai.",
       nguon="https://fal.ai/docs/model-apis/mcp", ten_khac="ve anh tao anh video flux"),
]
_THEO_MA = {m["ma"]: m for m in KHO}


def lay(ma: str) -> dict | None:
    return _THEO_MA.get(ma)


def that(ma: str) -> dict:
    """Mục thật sự được nối: Gmail thì là Composio."""
    m = _THEO_MA[ma]
    return _THEO_MA[m["dung"]] if m.get("dung") else m


def boc(dich_vu: str, ten: str, gia: str) -> str:
    """Người dùng dán khoá trần, hãng cần khoá ở trong khuôn."""
    m = _THEO_MA.get(dich_vu)
    khuon = next((k for t, _, k in m["khoa"] if t == ten), "{}") if m else "{}"
    dau = khuon.split("{}")[0]
    if dau.startswith("https://"):  # ô tên miền: người ta hay dán cả địa chỉ trang
        return khuon.replace("{}", re.sub(r"^https?://|/.*$", "", gia))
    return gia if dau and gia.lower().startswith(dau.lower()) else khuon.replace("{}", gia)


def nhan(dich_vu: str, ten: str) -> str:
    """Tên ô khoá cho người đọc."""
    return next((n for t, n, _ in _THEO_MA.get(dich_vu, {}).get("khoa", ()) if t == ten), "Mã truy cập (API key, token)" if ten.lower() == "authorization" else ten)


def ra(ma: str) -> dict:
    m, t = _THEO_MA[ma], that(ma)
    return {**{k: m[k] for k in ("ma", "ten", "nhom", "mo_ta", "cach", "luu_y", "nguon", "ten_khac")}, "dich_vu": t["ma"], "qua": t["ten"] if t is not m else "", "lay": list(t["lay"]), "trang": t["trang"],
            "khoa": [{"ten": a, "nhan": b, "an": not (a in ("Retailer", "client_id", "WP_API_URL", "WP_API_USERNAME", "APP_ID"))} for a, b, _ in t["khoa"]]}


def tim(tu: str) -> list[dict]:
    """Mục khớp tên người dùng nói, khớp nhất đứng đầu."""
    can = kho.bo_dau(tu).lower().split()
    diem = []
    for i, m in enumerate(KHO):
        ten, phu = f"{kho.bo_dau(m['ten']).lower()} {m['ma']}".replace(",", " ").replace("(", " ").replace(")", " "), kho.bo_dau(m["ten_khac"]).lower().split()
        d = sum(3 if c in ten.replace("-", " ").split() else 2 if len(c) > 3 and c in ten else 1 if c in phu else 0 for c in can)
        if d:
            diem.append((-d, i, m))
    return [m for _, _, m in sorted(diem, key=lambda x: x[:2])]
