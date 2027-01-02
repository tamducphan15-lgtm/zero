"""Tên dễ hiểu, dùng khi nào và câu nhờ mẫu cho từng tờ có sẵn của agent-harness (`_skill/mac-dinh/`). Trang Kỹ năng, trang Quy định và dấu / ở ô soạn vẽ từ đây.

Trên trang chỉ hiện tờ có thật trong thư mục trợ lý. Harness thêm tờ mà đây chưa kể thì trang lấy tên và câu đầu của chính tờ đó. bai/test_co_san.py so bảng này với nen/: thêm hay bớt một tờ mà quên sửa đây thì trượt."""

from dataclasses import dataclass
from pathlib import Path

from . import kho

MAC_DINH = "_skill/mac-dinh"
LUAT_CHUNG = "CLAUDE"  # tờ duy nhất nằm ngoài `_skill/mac-dinh/`


@dataclass(frozen=True)
class Nhom:
    trang: str  # "ky-nang" | "bai-hoc": trang bày nhóm này
    ten: str
    goi: bool  # gõ / là thấy. Bước nội bộ và nguyên lý thì chỉ để xem
    to: dict[str, tuple[str, str, str]]  # đường dẫn từ `_skill/mac-dinh/`, bỏ đuôi → (tên, dùng khi, câu nhờ mẫu)


CAC_NHOM = [
    Nhom(
        "ky-nang",
        "Hỏi và soi lại",
        True,
        {
            "ky-nang/soi-lai": (
                "Soi lại",
                "cần chắc một thứ không sai trước khi gửi đi",
                "Soi lại tệp mới nhất tôi vừa làm, chỉ ra chỗ sai kèm bằng chứng.",
            ),
            "ky-nang/tinh-hinh": (
                "Tình hình",
                "muốn biết việc tới đâu, việc nào đang chờ mình",
                "Tình hình các việc sao rồi, việc nào đang chờ tôi?",
            ),
            "ky-nang/soi-con-so": (
                "Soi con số",
                "sắp báo một con số lạ, hay so sánh tăng giảm",
                "Soi các con số trong báo cáo mới nhất, số nào đáng ngờ thì nói vì sao.",
            ),
            "ky-nang/noi-de-hieu": ("Nói dễ hiểu", "câu vừa đọc khó hiểu", "Nói dễ hiểu giúp tôi: bất khả kháng trong hợp đồng là gì?"),
            "ky-nang/giang-giai": (
                "Giảng cho hiểu",
                "muốn hiểu hẳn một chuyện, không chỉ nghe tóm tắt",
                "Giảng cho tôi hiểu lãi gộp khác lãi ròng chỗ nào.",
            ),
            "ky-nang/nho-lai": (
                "Nhớ lại chuyện cũ",
                "cần dựng lại chuyện đã qua với một khách, một việc",
                "Nhớ lại bảy ngày qua tôi đã làm những gì.",
            ),
            "ky-nang/vi-sao": (
                "Vì sao hồi đó làm vậy",
                "cần lý do của một quyết định cũ",
                "Tìm quyết định gần đây nhất của tôi, kể vì sao lúc đó chọn vậy.",
            ),
            "ky-nang/hieu-viec": (
                "Giải thích một việc",
                "muốn biết một việc chạy từ đầu tới cuối ra sao",
                "Giải thích việc tôi làm gần đây nhất, cho người mới vào cũng hiểu.",
            ),
            "ky-nang/anh-huong": (
                "Xem ảnh hưởng",
                "sắp đổi giá, đổi mẫu và muốn biết chỗ nào phải sửa theo",
                "Nếu tôi đổi bảng giá thì những tệp nào phải sửa theo?",
            ),
            "ky-nang/goi-dung-ten": (
                "Gọi đúng tên",
                "tả được mà không biết thứ đó gọi là gì",
                "Ô Excel bấm vào thì xổ ra danh sách để chọn, cái đó gọi là gì?",
            ),
            "ky-nang/hoi-ky": (
                "Hỏi kỹ trước khi làm",
                "mới có ý, chưa chốt được mình muốn gì",
                "Tôi định mở thêm một cửa hàng. Hỏi kỹ tôi trước, chưa làm gì vội.",
            ),
            "ky-nang/tro-giup": ("Hướng dẫn dùng Zero", "chưa biết nhờ gì, nhờ thế nào", "Tôi mới dùng, chỉ tôi vài việc nên thử trước."),
        },
    ),
    Nhom(
        "ky-nang",
        "Soạn và làm",
        True,
        {
            "ky-nang/viet": ("Viết thư, bài đăng", "soạn chữ cho người khác đọc", "Viết một tin nhắn ngắn cảm ơn khách đã mua hàng."),
            "ky-nang/hoi-nguoi-khac": (
                "Soạn câu hỏi cho người khác",
                "điều cần biết nằm ở kế toán, nhà cung cấp, chủ nhà",
                "Soạn giúp bộ câu hỏi gửi kế toán để biết thuế quý này phải nộp bao nhiêu.",
            ),
            "ky-nang/viet-tai-lieu": (
                "Viết tài liệu dài",
                "làm hướng dẫn, quy định, báo cáo, đề án",
                "Viết một trang hướng dẫn cho nhân viên mới, ngày đầu đi làm.",
            ),
            "quy-trinh/dung-mau": (
                "Làm theo mẫu có sẵn",
                "muốn bản mới y như một mẫu đang dùng",
                "Tìm báo giá gần nhất của tôi, làm một bản mới giống vậy, chỗ chưa biết thì để trống.",
            ),
            "quy-trinh/lam-nhap": (
                "Xem thử vài mẫu",
                "chưa biết mình muốn kiểu nào",
                "Cho tôi xem ba kiểu thiệp mời khai trương khác hẳn nhau.",
            ),
            "ky-nang/nhieu-ban": (
                "Làm nhiều bản rồi chọn",
                "việc quan trọng, sợ kẹt ở ý đầu tiên",
                "Viết ba lời giới thiệu cửa hàng khác nhau, chọn bản hay nhất và nói vì sao.",
            ),
            "ky-nang/phac-truoc": (
                "Phác trước khi làm",
                "sắp làm một bảng hay tài liệu nhiều phần",
                "Phác hai kiểu bảng theo dõi công nợ cho tôi chọn, chưa làm vội.",
            ),
            "quy-trinh/hang-loat": (
                "Làm cho cả danh sách",
                "phải làm cùng một thứ cho nhiều người",
                "Soạn thư nhắc nợ cho từng khách đang quá hạn, chưa gửi ai.",
            ),
            "quy-trinh/do-thu": (
                "So hai cách",
                "phân vân hai cách, muốn thử thật rồi mới chọn",
                "Thử hai cách viết tin nhắc nợ, so xem cách nào hơn.",
            ),
            "quy-trinh/chay-toi-xong": (
                "Cứ làm tới xong",
                "sắp đi vắng, không muốn bị hỏi giữa chừng",
                "Gom mọi bảng giá đang có thành một bảng mới, cứ làm tới xong.",
            ),
            "ky-nang/viec-lon": (
                "Việc lớn",
                "một việc dính nhiều mảng, chưa biết bắt đầu từ đâu",
                "Tôi muốn sắp lại toàn bộ sổ sách của cửa hàng, chia việc giúp tôi trước.",
            ),
        },
    ),
    Nhom(
        "ky-nang",
        "Theo dõi, sửa và dọn",
        True,
        {
            "quy-trinh/theo-doi": ("Xem ai chưa trả lời", "đã gửi mà chưa biết ai phản hồi", "Thư tôi gửi tuần này, ai chưa trả lời?"),
            "quy-trinh/lam-tiep": (
                "Làm tiếp việc dở",
                "quay lại một việc còn dang dở",
                "Lần trước đang dở việc gì, kể tôi nghe rồi làm tiếp.",
            ),
            "quy-trinh/tam-dung": ("Tạm dừng, mai làm tiếp", "phải nghỉ giữa chừng", "Ghi lại việc đang làm tới đâu để mai làm tiếp."),
            "quy-trinh/sua-sai": (
                "Tìm và sửa chỗ sai",
                "số không khớp hay kết quả lạ",
                "Tìm xem các bảng của tôi có số nào không khớp nhau.",
            ),
            "quy-trinh/xep-tai-lieu": ("Xếp tài liệu mới", "vừa thả tệp mới vào", "Xếp giúp những tệp tôi vừa thả vào."),
            "quy-trinh/sap-xep-lai": (
                "Sắp xếp lại",
                "muốn gộp, tách, đổi tên mà giữ nguyên nội dung",
                "Đề nghị cách sắp lại tài liệu cho dễ tìm, chưa đổi gì.",
            ),
            "quy-trinh/don-dep": ("Dọn bớt", "có nhiều thứ thừa", "Xem trong tài liệu có gì thừa, liệt kê cho tôi chọn rồi mới dọn."),
        },
    ),
    Nhom(
        "ky-nang",
        "Dạy Zero theo ý mình",
        True,
        {
            "ky-nang/nho-quy-dinh": (
                "Nhớ quy định",
                "có điều muốn Zero theo từ nay về sau",
                "Hỏi tôi ba câu để ghi thành quy định cho công việc của tôi.",
            ),
            "quy-trinh/viet-cach-lam": (
                "Ghi lại một cách làm",
                "có việc lặp lại, muốn lần sau làm y vậy",
                "Tôi muốn ghi lại một cách làm, hỏi tôi từng bước.",
            ),
            "ky-nang/viec-lap": (
                "Giao việc lặp lại",
                "có việc ngày nào, tháng nào cũng phải làm",
                "Xem tôi hay làm đi làm lại việc gì, việc nào bạn làm thay được?",
            ),
            "ky-nang/hoc-cach-lam": (
                "Học cách tôi làm",
                "muốn Zero rút thói quen từ việc đã làm",
                "Xem những việc đã làm, rút ra cách tôi hay làm, đưa tôi duyệt trước.",
            ),
            "ky-nang/nhin-lai": ("Rút kinh nghiệm", "vừa xong một việc dài", "Nhìn lại các việc tuần này, có điều gì nên nhớ cho lần sau?"),
            "ky-nang/mai-cau-nho": (
                "Mài câu nhờ",
                "muốn lời nhờ rõ hơn trước khi giao",
                "Mài giúp câu này, chưa làm vội: làm báo cáo doanh thu tháng này.",
            ),
            "ky-nang/bo-chu-thua": (
                "Rút gọn quy định",
                "quy định nhiều quá hay trùng nhau",
                "Xem quy định của tôi có điều nào trùng hay thừa, hỏi tôi rồi mới bỏ.",
            ),
            "quy-trinh/bao-tri": ("Bảo trì", "lâu chưa dọn quy định và cách làm", "Bảo trì giúp tôi, rà xong thì trình tôi chọn."),
            "quy-trinh/cai-ky-nang": (
                "Tìm và cài kỹ năng",
                "muốn Zero làm được thứ chưa biết",
                "Tìm một kỹ năng làm lịch đăng bài, cho tôi xem trước khi cài.",
            ),
        },
    ),
    Nhom(
        "ky-nang",
        "Zero tự dùng trong lúc làm",
        False,
        {
            "quy-trinh/tra-loi": ("Trả lời câu hỏi", "được hỏi số liệu, lý do hay ý kiến", "Tháng này tôi có những việc nào sắp tới hạn?"),
            "quy-trinh/lam-moi": (
                "Làm một thứ mới",
                "được nhờ soạn thư, làm bảng, làm tệp",
                "Làm một bảng chấm công tháng này cho năm người.",
            ),
            "quy-trinh/ke-hoach": (
                "Lập kế hoạch nhiều chặng",
                "cần bản kế hoạch cho việc dài ngày",
                "Lập kế hoạch mở thêm một cửa hàng trong ba tháng.",
            ),
            "quy-trinh/trinh-ban-cuoi": (
                "Kiểm trước khi giao",
                "sắp đưa kết quả cho người nhờ",
                "Kiểm lần cuối tệp mới nhất rồi trình tôi.",
            ),
            "quy-trinh/gui-di": (
                "Gửi đi cho đúng",
                "gửi thư, đặt lịch, ghi vào ứng dụng ngoài",
                "Soạn thư hẹn gặp khách tuần này, hỏi tôi gửi cho ai và mấy giờ.",
            ),
            "ky-nang/noi-lai-y": ("Nói lại ý", "lời nhờ dài hay lộn xộn", "Đọc thư mới nhất tôi nhận, nói lại họ muốn gì trong hai câu."),
            "ky-nang/chia-viec": ("Chia việc", "phải đọc nhiều tệp cho một báo cáo", "Đọc mọi tài liệu của tôi, tóm mỗi tệp một dòng."),
            "ky-nang/so-quyet-dinh": (
                "Ghi sổ quyết định",
                "việc dài, hay làm lúc không có ai trông",
                "Mở sổ ghi các quyết định cho việc tôi đang làm.",
            ),
            "ky-nang/tao-cach-kiem": (
                "Tạo cách kiểm",
                "một việc làm đi làm lại, cần kiểm giống nhau mỗi lần",
                "Tạo tờ kiểm báo giá dựa trên các báo giá cũ của tôi.",
            ),
            "ky-nang/giu-cach-kiem": (
                "Giữ cách kiểm còn đúng",
                "bảng giá, mẫu hay quy định vừa đổi",
                "Xem các tờ kiểm của tôi còn đúng với bảng giá mới không.",
            ),
        },
    ),
    Nhom(
        "bai-hoc",
        "Luật chung",
        False,
        {
            LUAT_CHUNG: (
                "Luật chung cho mọi việc",
                "làm bất cứ việc gì. Mọi luật và kỹ năng khác bắt đầu từ đây",
                "Kể ngắn gọn các luật chung bạn đang theo.",
            ),
            "agent-phu": (
                "Luật cho người làm phụ",
                "Zero chia việc cho nhiều phiên cùng làm. Phiên phụ không được gửi gì ra ngoài",
                "Nhờ một phiên phụ đọc tài liệu của tôi, tóm mỗi tệp một dòng.",
            ),
        },
    ),
    Nhom(
        "bai-hoc",
        "Làm bao nhiêu là vừa",
        False,
        {
            "nguyen-ly/lam-it-nhat-ma-du": (
                "Làm ít nhất mà đủ",
                "sắp sửa nhiều chỗ. Nhờ sửa một giá thì chỉ sửa một giá",
                "Xem tệp mới nhất của tôi có phần nào thừa, bỏ đi vẫn đủ dùng không?",
            ),
            "nguyen-ly/bot-truoc-khi-them": (
                "Bớt trước khi thêm",
                "nhận một thứ đang rối mà phải làm thêm vào",
                "Bảng mới nhất của tôi có cột nào không ai dùng?",
            ),
            "nguyen-ly/chot-dang-du-lieu-truoc": (
                "Chốt các cột trước khi điền số",
                "sắp làm một bảng hay danh sách dùng lâu",
                "Bảng theo dõi đơn hàng nên có những cột nào? Chưa làm vội.",
            ),
            "nguyen-ly/thiet-ke-lai-tu-goc": (
                "Làm lại từ gốc, không vá",
                "yêu cầu mới không hợp cách sắp đang có",
                "Nếu làm lại bảng công nợ từ đầu thì nên làm thế nào?",
            ),
            "nguyen-ly/nghi-lai-tien-de": (
                "Nghi lại điều đang tin",
                "sửa hai lần kiểu giống nhau mà vẫn hỏng",
                "Doanh thu giảm dù đã khuyến mãi hai lần, tôi đang tin sai điều gì?",
            ),
            "nguyen-ly/giam-cong-nguoi-doc": (
                "Đỡ công người đọc",
                "người đọc phải lần qua nhiều chỗ mới hiểu",
                "Tài liệu mới nhất của tôi có chỗ nào khó theo dõi?",
            ),
            "nguyen-ly/nham-ket-qua-cuoi": (
                "Nhắm kết quả cuối",
                "chuyển đổi lớn, phân vân có giữ bản tạm không",
                "Tôi đang chuyển sổ giấy sang Excel, nên đi thẳng tới đâu?",
            ),
            "nguyen-ly/nguoi-dung-truoc": (
                "Người nhận trước",
                "cách dễ cho Zero khác cách dễ cho người nhận",
                "Xem báo giá mới nhất dưới mắt khách, chỗ nào khó hiểu?",
            ),
            "nguyen-ly/thu-vai-phuong-an": (
                "Thử vài phương án",
                "chưa có tiền lệ, chọn sai thì khó đổi",
                "Đưa ba hướng đặt tên cho sản phẩm mới, khác hẳn nhau.",
            ),
            "nguyen-ly/lam-cong-cu": (
                "Để máy tính, không làm tay",
                "việc nhiều dòng, tính tay dễ sai",
                "Cộng lại mọi bảng tính của tôi bằng máy, chỗ nào lệch thì báo.",
            ),
        },
    ),
    Nhom(
        "bai-hoc",
        "Sắp xếp số liệu",
        False,
        {
            "nguyen-ly/dat-du-lieu-dung-hinh": (
                "Để điều cần nhớ vào bảng",
                "cùng một điều kiện phải nhớ ở nhiều chỗ",
                "Giá riêng của từng khách nên ghi vào đâu để khỏi quên?",
            ),
            "nguyen-ly/kiem-o-cua-vao": (
                "Kiểm ngay lúc nhận",
                "nhận tệp, số liệu từ bên ngoài",
                "Kiểm tệp mới nhất tôi thả vào: thiếu dòng, sai số, trùng tên.",
            ),
            "nguyen-ly/chay-lai-khong-hong-them": (
                "Làm lại không hỏng thêm",
                "việc có thể bị tắt ngang hay làm hai lần",
                "Lần gửi gần nhất có thư nào bị gửi hai lần không?",
            ),
            "nguyen-ly/chuyen-het-roi-bo-cai-cu": (
                "Chuyển hết rồi bỏ cái cũ",
                "thay mẫu, thay bảng, đổi tên",
                "Có tệp nào còn dùng bảng giá cũ không?",
            ),
            "nguyen-ly/tach-truoc-khi-xep-hang": (
                "Mỗi bên ghi một tệp",
                "hai nơi cùng ghi vào một tệp",
                "Ba nhân viên cùng ghi đơn vào một bảng, nên chia thế nào cho khỏi đè nhau?",
            ),
        },
    ),
    Nhom(
        "bai-hoc",
        "Kiểm chứng",
        False,
        {
            "nguyen-ly/chung-minh-bang-vat-that": (
                "Xem tận nơi mới nói là xong",
                "sắp nói đã gửi, đã sửa, đã làm",
                "Mở lại tệp mới nhất, xác nhận nó đúng như tôi nhờ.",
            ),
            "nguyen-ly/sua-tan-goc": ("Sửa tận gốc", "có chỗ sai", "Tìm nơi đầu tiên làm sai số trong báo cáo mới nhất."),
            "nguyen-ly/chia-phan-kiem-duoc": (
                "Xong phần nào kiểm phần đó",
                "việc nhiều bước",
                "Chia việc kiểm kho cuối năm thành từng phần, mỗi phần kiểm thế nào?",
            ),
            "nguyen-ly/kiem-ket-qua": (
                "Kiểm kết quả, không kiểm cách làm",
                "viết hay sửa một phép kiểm",
                "Muốn biết một báo giá đã đúng thì cần nhìn vào những gì?",
            ),
            "nguyen-ly/giai-thich-con-so": (
                "Hiểu con số rồi mới báo",
                "gặp một con số lạ hay đẹp quá",
                "Doanh thu trong báo cáo mới nhất gồm gì, trừ gì, tính tới ngày nào?",
            ),
        },
    ),
    Nhom(
        "bai-hoc",
        "Giao việc và học",
        False,
        {
            "nguyen-ly/giu-dau-oc-gon": (
                "Chỉ đọc phần cần",
                "tệp dài hay phải đọc nhiều",
                "Tìm trong tài liệu dài nhất của tôi ba điều đáng chú ý.",
            ),
            "nguyen-ly/dung-bat-nguoi-cho": (
                "Đừng bắt người chờ",
                "việc làm sai vẫn lấy lại được thì làm luôn, không hỏi",
                "Đổi tên các tệp tôi vừa thả vào cho dễ đọc, không cần hỏi.",
            ),
            "nguyen-ly/dua-bai-hoc-vao-cau-truc": (
                "Đừng để phải dặn hai lần",
                "sắp dặn cùng một điều lần thứ hai",
                "Có điều gì tôi phải nhắc nhiều lần, làm sao để khỏi nhắc nữa?",
            ),
        },
    ),
]


def duong(ma: str) -> str:
    return "CLAUDE.md" if ma == LUAT_CHUNG else f"{MAC_DINH}/{ma}.md"


def ten(d: str) -> str:
    """Tên người dùng thấy của tờ có sẵn ở đường dẫn này, trống là không phải tờ có sẵn."""
    return next((x[0] for n in CAC_NHOM for ma, x in n.to.items() if duong(ma) == d), "")


def tren_dia(viec: Path) -> list[str]:
    """Mã của mọi tờ có sẵn đang nằm trong thư mục trợ lý."""
    goc = viec / MAC_DINH
    return [LUAT_CHUNG] * (viec / "CLAUDE.md").is_file() + sorted(
        ma
        for m in kho.cac_tep(goc)
        if m.name.endswith(".md") and m.name != "_MUC-LUC.md" and (ma := Path(m.path).relative_to(goc).as_posix()[:-3])
    )
