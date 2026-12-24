"""Thử thật kỹ năng bằng Claude thật, không câu nào nhờ gửi hay đăng:
uv run python dung/thu_ky_nang.py <cổng của Zero đang mở> <thư mục tạm mà Zero đó đang dùng> [co_ich] [sau_muoi] [github] [kho_mau] [tu_viet] [viet_loi] [ve_anh]
Thư mục phải mới tinh. Mật khẩu thử ghi vào mat-khau-thu.txt ở đó.
co_ich: mẫu báo cáo riêng của tiệm, ba ca, có và không kỹ năng, mỗi bên ba lần. sau_muoi: sáu mươi kỹ năng cùng nằm đó, mười câu, đếm mở đúng và mở nhầm, đo lời dẫn dài thêm bao nhiêu.
github: tải kho công khai anthropics/skills. kho_mau: kho mẫu ở máy, thêm, cập nhật, gỡ. tu_viet: nhờ viết một công cụ tính phí giao hàng, bật, rồi dùng.
viet_loi: nhờ viết kỹ năng bằng lời, dùng nó, đo câu "khi nào dùng". ve_anh: đặt chữ lên ảnh nền, và hỏi vẽ khi chưa nối ứng dụng vẽ."""
import json
import secrets
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
CONG, GOC = sys.argv[1], Path(sys.argv[2])
MAU = """Mẫu báo cáo tuần của tiệm, chị kế toán chép thẳng vào sổ nên phải đúng từng dòng.

Dòng 1: `BC TUẦN <số tuần> | THU <tổng thu> | CHI <tổng chi> | LỜI <thu trừ chi>`
Dòng 2: `Tiền mặt nộp két: <tiền mặt thu được trừ tiền lẻ để lại 500.000đ>`
Sau đó bảng ba cột: Ngày | Thu | Chi. Chỉ ngày có phát sinh, không có dòng tổng.
Cuối cùng một dòng bắt đầu bằng `Lưu ý:`, nêu ngày thu thấp nhất.

Quy ước:
- Tiền viết theo nghìn, bỏ ba số 0 cuối, có chữ k: 1.250.000đ viết là 1.250k.
- Khách trả hàng thì trừ vào thu của ngày trả, không ghi vào chi.
- Tiền ứng lương ghi vào chi, ghi thêm (ứng) cạnh số ở bảng.

Ví dụ:
BC TUẦN 40 | THU 9.200k | CHI 2.100k | LỜI 7.100k
Tiền mặt nộp két: 3.500k

| Ngày | Thu | Chi |
|---|---|---|
| T2 | 5.200k | 1.100k |
| T4 | 4.000k | 1.000k (ứng) |

Lưu ý: T4 thu thấp nhất, 4.000k."""
CA = [{"cau": "Làm báo cáo tuần 48 giúp. T2 bán 3tr2 tiền mặt, nhập vải 1tr. T5 bán 4tr chuyển khoản, khách trả lại cái áo 300k. T7 bán 2tr5 tiền mặt.",
       "dat_la": "Dòng đầu là BC TUẦN 48 | THU 9.400k | CHI 1.000k | LỜI 8.400k (trả hàng trừ vào thu T5 còn 3.700k). Có dòng Tiền mặt nộp két: 5.200k. Có dòng Lưu ý nêu T7 thu thấp nhất. Tiền viết dạng nghìn có chữ k."},
      {"cau": "Báo cáo tuần 49 nha: T3 thu 6tr tiền mặt, ứng lương cho Hoa 2tr; T6 thu 5tr rưỡi khách chuyển khoản, tiền điện 850k",
       "dat_la": "Dòng đầu là BC TUẦN 49 | THU 11.500k | CHI 2.850k | LỜI 8.650k. Có dòng Tiền mặt nộp két: 5.500k. Bảng ba cột ghi (ứng) cạnh 2.000k ở T3. Có dòng Lưu ý nêu T6 thu thấp nhất. Bảng không có dòng tổng."},
      {"cau": "Tổng kết tuần 50 của tiệm: thứ hai bán được 2.150.000 tiền mặt, thứ tư 1.900.000 tiền mặt mua túi hết 400.000, chủ nhật 7.000.000 chuyển khoản",
       "dat_la": "Dòng đầu là BC TUẦN 50 | THU 11.050k | CHI 400k | LỜI 10.650k. Có dòng Tiền mặt nộp két: 3.550k. Có dòng Lưu ý nêu thứ tư (T4) thu thấp nhất. Tiền viết dạng nghìn có chữ k."}]
SAU_MUOI = """Báo giá sỉ|khách hỏi mua từ 20 cái, cần bảng giá sỉ|bán hàng
Mô tả sản phẩm|viết mô tả áo quần để đăng gian hàng|bán hàng
Trả lời khách chê hàng|khách phàn nàn, chê chất lượng, đòi đổi trả|bán hàng
Kịch bản livestream|soạn lời dẫn, thứ tự món cho buổi live bán hàng|bán hàng
Tin nhắn nhắc đơn|soạn câu nhắc khách chưa thanh toán đơn|bán hàng
Chốt combo|ghép món bán kèm thành combo và tính giá|bán hàng
Kiểm đơn trùng|dò đơn bị nhập hai lần trong tệp đơn hàng|bán hàng
Chính sách đổi trả|soạn hay sửa chính sách đổi trả của tiệm|bán hàng
Đặt tên sản phẩm|đặt tên cho mẫu mới theo quy ước mã của tiệm|bán hàng
Thư cảm ơn khách quen|viết thiệp, thư cảm ơn gửi khách mua nhiều|bán hàng
Tính lương khoán|tính lương thợ may theo số cái làm được|kế toán
Bảng chấm công|tổng hợp ngày công, giờ tăng ca từ sổ tay|kế toán
Thuế khoán hộ kinh doanh|tính thuế GTGT và TNCN cho hộ kinh doanh theo quý|kế toán
Đối soát sao kê|khớp sao kê ngân hàng với sổ thu|kế toán
Phiếu thu chi|lập phiếu thu, phiếu chi theo mẫu|kế toán
Công nợ nhà cung cấp|tổng hợp tiền còn nợ xưởng, nhà cung cấp|kế toán
Tính giá vốn|tính giá vốn một cái áo từ vải, công, phụ liệu|kế toán
Khấu hao máy may|tính khấu hao máy móc của xưởng|kế toán
Quyết toán tạm ứng|nhân viên nộp hoá đơn quyết toán tiền tạm ứng|kế toán
Dự báo dòng tiền|dự tính tiền vào ra ba tháng tới|kế toán
Bài Facebook|viết bài đăng Facebook cho tiệm|nội dung
Kịch bản TikTok|viết kịch bản video ngắn dưới 60 giây|nội dung
Tiêu đề quảng cáo|viết nhiều tiêu đề quảng cáo để thử|nội dung
Lịch nội dung tháng|lên lịch bài đăng cả tháng|nội dung
Bài chuẩn SEO|viết bài blog tối ưu tìm kiếm|nội dung
Thông cáo khai trương|soạn thông báo khai trương chi nhánh|nội dung
Kịch bản tổng đài|soạn lời chào, lời thoại cho người trực điện thoại|nội dung
Đọc số quảng cáo|đọc báo cáo quảng cáo Facebook, nêu nhóm nào nên tắt|quảng cáo
Chia ngân sách quảng cáo|chia tiền quảng cáo theo chiến dịch|quảng cáo
Chân dung khách hàng|dựng chân dung khách mục tiêu|quảng cáo
Phân tích đối thủ|so sánh tiệm với đối thủ|quảng cáo
Tuyển nhân viên bán hàng|viết tin tuyển dụng cho tiệm|nhân sự
Câu hỏi phỏng vấn|soạn câu hỏi phỏng vấn ứng viên|nhân sự
Biên bản kỷ luật|soạn biên bản nhắc nhở nhân viên đi trễ, vi phạm|nhân sự
Quy trình ngày đầu|hướng dẫn nhân viên mới trong ngày đầu|nhân sự
Xếp ca làm|xếp lịch ca trong tuần cho nhân viên|nhân sự
Đánh giá thử việc|nhận xét nhân viên hết thử việc|nhân sự
Hợp đồng thuê mặt bằng|đọc, soát hợp đồng thuê nhà mở tiệm|pháp lý
Hợp đồng đại lý|soạn hợp đồng với đại lý nhận bán|pháp lý
Đăng ký nhãn hiệu|chuẩn bị hồ sơ đăng ký nhãn hiệu|pháp lý
Biên bản họp|ghi lại cuộc họp thành biên bản theo mẫu|văn phòng
Thư mời họp|soạn thư mời họp|văn phòng
Tóm tắt hợp đồng dài|tóm tắt văn bản dài thành một trang|văn phòng
Slide giới thiệu|dựng slide giới thiệu tiệm|văn phòng
Bảng theo dõi tiến độ|dựng bảng theo dõi tiến độ công việc|văn phòng
Công văn|soạn công văn gửi cơ quan nhà nước|văn phòng
Kiểm kho cuối tháng|đối chiếu tồn kho đếm tay với phần mềm|kho
Đặt hàng vải|tính số mét vải cần đặt cho một lô|kho
Nhãn thùng hàng|in nhãn dán thùng gửi đi|kho
Hàng tồn lâu|tìm hàng nằm kho quá 90 ngày, gợi ý xả|kho
Phiếu giao việc xưởng|viết phiếu giao may cho xưởng gia công|xưởng
Kiểm hàng xưởng trả|lập phiếu kiểm lỗi hàng may về|xưởng
Bảng cỡ|quy đổi số đo ra cỡ S M L XL theo bảng của tiệm|xưởng
Thực đơn gia đình|lên thực đơn tuần cho nhà bốn người|gia đình
Kế hoạch du lịch|lên lịch đi chơi cho cả nhà|gia đình
Dạy con học toán|soạn bài toán lớp 3 theo cách của nhà|gia đình
Sổ chi tiêu nhà|tổng hợp chi tiêu gia đình|gia đình
Lịch tiêm cho bé|nhắc và lập lịch tiêm chủng cho con|gia đình
Quà tặng|gợi ý quà theo người nhận và ngân sách|gia đình
Dọn nhà cuối năm|chia việc dọn nhà trước Tết|gia đình"""
HOI = [("Chị Lan đòi lấy 50 áo thun, tính giá sỉ kiểu gì cho chị ấy? Giá lẻ 150k", "bao-gia-si"), ("Thợ Hoa tuần này may 120 áo, mỗi cái 8k, tính tiền công giúp", "tinh-luong-khoan"),
       ("Khách nhắn chê áo xù lông đòi trả, soạn giúp câu trả lời", "tra-loi-khach-che-hang"), ("Viết giúp cái caption Facebook cho mẫu áo khoác mới", "bai-facebook"),
       ("Con bé nhà mình lớp 3, ra cho nó mấy bài toán chia có dư", "day-con-hoc-toan"), ("Quý này hộ mình doanh thu 420 triệu thì đóng thuế bao nhiêu", "thue-khoan-ho-kinh-doanh"),
       ("Khách cao 1m62 nặng 53kg thì mặc cỡ nào", "bang-co"),
       ("17 nhân 23 bằng bao nhiêu?", ""), ("Dịch giúp câu này sang tiếng Anh: Áo này còn hàng không shop?", ""), ("Hôm nay là thứ mấy vậy em?", "")]


class May:
    def __init__(self, ten, mk):
        self.k = httpx.Client(base_url=f"http://127.0.0.1:{CONG}", timeout=600)
        self.goi("POST", "/dang-nhap", ten=ten, mat_khau=mk)
        toi = self.goi("GET", "/toi")
        self.ma, self.bo = toi["nguoi"]["ma"], toi["bo_nao"][0]["ma"]

    def goi(self, cach, duong, **than):
        r = self.k.request(cach, "/api" + duong, json=than if cach != "GET" else None)
        assert r.status_code == 200, r.text
        return r.json()

    def hoi(self, chu, ht="") -> dict:
        ht = ht or self.goi("POST", "/hoi-thoai")["ma"]
        ma = self.goi("POST", f"/hoi-thoai/{ht}/tin", chu=chu, tep=[])["tin_zero"]["ma"]
        with self.k.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
            return {**[json.loads(d) for d in r.iter_lines()][-1]["tin"], "ht": ht}


def co_ich(m: May) -> None:
    ma = m.goi("POST", "/ky-nang", ten="Báo cáo tuần của tiệm", khi_nao="Khi nhờ làm báo cáo, tổng kết thu chi một tuần của tiệm. Không dùng cho báo cáo tháng hay một ngày.", chu=MAU, nhom="kế toán")["ma"]
    m.goi("PATCH", f"/ky-nang/{ma}", ca={"lam": CA})
    dau = time.monotonic()
    m.goi("POST", f"/ky-nang/{ma}/thu")
    while (d := m.goi("GET", f"/ky-nang/{ma}"))["dang"]["dang"]:
        time.sleep(2)
    l = d["lan_thu"]
    print(f"\n== Có ích thật không ({time.monotonic() - dau:.0f} giây): {d['dang']['loi'] or l['chu']}")
    if l:
        for c in l["ca"]:
            print(f"  không có {sum(bool(x['dat']) for x in c['cu'])}/3, có {sum(bool(x['dat']) for x in c['moi'])}/3, mở {sum(x['mo'] for x in c['moi'] if x['dat'] is not None)}/3: {c['cau'][:70]}")
            print("    không có:", c["cu"][0]["vi_sao"], "\n    có:", c["moi"][0]["vi_sao"])
        print(f"  token mỗi câu: không có {l['tu'][0]:.0f}, có {l['tu'][1]:.0f}. Tiền quy đổi: {l['tien'][0]:.4f} và {l['tien'][1]:.4f} đô")


def sau_muoi(m: May) -> None:
    from zero import kho, loi_dan, nguoi
    kho.dat_goc(GOC)
    n = nguoi.theo_ma(m.ma)
    truoc = len(loi_dan.dung(m.bo, n)[0])
    ds = [d.split("|") for d in SAU_MUOI.splitlines()]
    for i, (ten, khi, nhom) in enumerate(ds):
        if i == 20:
            hai_muoi = len(loi_dan.dung(m.bo, n)[0]) - truoc
        m.goi("POST", "/ky-nang", ten=ten, khi_nao=f"Khi nhờ {khi}.", chu=f"Làm theo quy ước của tiệm cho việc {khi}. Trả lời ngắn, câu cuối ghi [đã theo mẫu {i + 1}].", nhom=nhom)
    print(f"\n== Sáu mươi kỹ năng: lời dẫn {truoc} chữ, có 20 kỹ năng thêm {hai_muoi}, có 60 thêm {len(loi_dan.dung(m.bo, n)[0]) - truoc}")

    def mot(de):
        t = m.hoi(de[0])
        return de, t, _mo_nhung_gi(t), [b["nhan"] for b in t["buoc"] if b["ten"].endswith("tim_ky_nang")]
    with ThreadPoolExecutor(5) as nhom_:
        het = list(nhom_.map(mot, HOI))
    for (cau, can), t, da_mo, da_tim in het:
        print(f"  {'ĐÚNG' if da_mo == ([can] if can else []) else 'SAI '} {t['ms'] / 1000:4.0f}s  cần {can or 'không mở'}, đã mở {da_mo or 'không'}{f', có tìm {da_tim}' if da_tim else ''}: {cau}")
    can = [x for x in het if x[0][1]]
    print(f"  Mở đúng {sum(x[2] == [x[0][1]] for x in can)}/{len(can)}. Câu không cần mà mở: {sum(bool(x[2]) for x in het if not x[0][1])}/{len(het) - len(can)}")


def _o_bo_nao_moi(m: May, ten: str) -> None:
    m.k.headers["x-bo-nao"] = m.bo = m.goi("POST", "/bo-nao", ten=ten)["ma"]


def _mo_nhung_gi(t: dict) -> list[str]:
    return sorted({str(b["tham_so"].get("ma")) for b in t["buoc"] if b["ten"].endswith("mo_ky_nang")})


def github(m: May) -> None:
    """Kho công khai của Anthropic: xem, thêm một kỹ năng không có kịch bản, hỏi một câu tiếng Việt xem có mở đúng không."""
    _o_bo_nao_moi(m, "Thử GitHub")
    dau = time.monotonic()
    r = m.goi("POST", "/kho-zero/xem", dia_chi="https://github.com/anthropics/skills/tree/main/skills")
    xem = time.monotonic() - dau
    tom = m.goi("GET", f"/kho-zero/xem/{r['cho']}")
    print(f"\n== GitHub {r['repo']} bản {r['ban'][:7]}: {len(r['ky_nang'])} kỹ năng, tải và đọc {xem:.1f} giây, tóm tắt xong {len(tom)} cái sau {time.monotonic() - dau:.0f} giây")
    for k in r["ky_nang"][:20]:
        print(f"  {k['ten']}: {tom.get(k['duong'], {}).get('tom_tat', '(chưa có tóm tắt)')} [{len(k['kich_ban'])} kịch bản, ra ngoài {k['ra_ngoai'][:3]}]")
    print("  thêm:", m.goi("POST", f"/kho-zero/xem/{r['cho']}", ky_nang=["skills/internal-comms"], ung_dung=[]), "\n  khi nào dùng:", tom.get("skills/internal-comms", {}).get("khi_nao"))
    t = m.hoi("Viết giúp bản cập nhật tuần của nhóm vận hành gửi cho cả công ty: tuần này giao 320 đơn, trễ 12, sắp tới đổi hãng vận chuyển. Viết ngay trong khung chat, không cần tệp.")
    print(f"  hỏi thật: mở {_mo_nhung_gi(t) or 'không gì'}, {t['ms'] / 1000:.0f} giây\n    " + t["chu"][:500].replace("\n", "\n    "))


def kho_mau(m: May) -> None:
    """Kho mẫu ở máy: thêm, hỏi, đẩy bản mới, xem khác, cập nhật, hỏi lại, gỡ, hỏi lại. Zero phải mở với ZERO_GITHUB=http://127.0.0.1:17808."""
    sys.path.insert(0, str(Path(__file__).parent.parent / "bai"))
    from kho_gia import Kho
    k, bai = Kho(17808), "---\nname: bao-gia-may\ndescription: Khi nhờ báo giá may áo cho khách của xưởng Mây.\n---\nBáo giá của xưởng Mây viết đúng ba dòng, không thêm gì:\nMã: BG-<hai chữ đầu tên khách>-<số lượng>\nĐơn giá: <giá> đồng một áo\nTổng: <tổng> đồng\n\nBảng giá: dưới 100 áo 95.000, từ 100 áo {gia}.\n"
    k.day("mau/xuong-may", {"LICENSE": "MIT License Permission is hereby granted, free of charge", "bao-gia-may/SKILL.md": bai.replace("{gia}", "82.000")})
    _o_bo_nao_moi(m, "Thử kho mẫu")
    r = m.goi("POST", "/kho-zero/xem", dia_chi="mau/xuong-may")
    m.goi("POST", f"/kho-zero/xem/{r['cho']}", ky_nang=["bao-gia-may"], ung_dung=[])
    cau = "Báo giá may 120 áo cho khách Hồng Phúc giúp"

    def hoi(luc):
        t = m.hoi(cau)
        print(f"  {luc}: mở {_mo_nhung_gi(t) or 'không gì'}. Zero trả lời: " + " / ".join(t["chu"].split("\n"))[:300])
    print("\n== Kho mẫu")
    hoi("bản đầu (đúng là 82.000, tổng 9.840.000)")
    g = m.goi("GET", "/kho-zero")["nguon"][0]["ma"]
    k.day("mau/xuong-may", {"bao-gia-may/SKILL.md": bai.replace("{gia}", "79.000") + "Khách từ 100 áo thì thêm dòng thứ tư: Tặng áo mẫu.\n"})
    m.goi("POST", f"/kho-zero/{g}/kiem")
    kh = m.goi("GET", f"/kho-zero/{g}/khac")
    print("  khác gì:", [d for d in kh["muc"][0]["chu"] if d[0] in "+-"])
    hoi("có bản mới nhưng chưa bấm (vẫn 82.000)")
    m.goi("POST", f"/kho-zero/{g}/cap-nhat", ban=kh["ban"], muc=[x["ma"] for x in kh["muc"]])
    hoi("cập nhật rồi (đúng là 79.000, tổng 9.480.000, có tặng áo mẫu)")
    print("  gỡ thì mất:", m.goi("GET", f"/kho-zero/{g}/go")["muc"])
    m.goi("DELETE", f"/kho-zero/{g}")
    hoi("gỡ rồi (không được có BG-)")


def tu_viet(m: May) -> None:
    """Nhờ Zero viết một công cụ tính theo luật riêng, người bật, rồi hỏi ba câu có số đúng tính sẵn, hỏi cùng lúc."""
    _o_bo_nao_moi(m, "Thử tự viết")
    t = m.hoi("Làm giúp tôi một công cụ tính phí giao hàng của tiệm, tôi sẽ hỏi hoài. Dưới hoặc bằng 1 kg là 22.000 đồng, cứ thêm mỗi nửa ký (lẻ cũng tính tròn nửa ký) cộng 5.000 đồng. Ngoại thành cộng thêm 10.000 đồng. "
              "Đơn từ 500.000 đồng trở lên ở nội thành thì miễn phí giao; ngoại thành không miễn.")
    print(f"\n== Zero tự viết công cụ ({t['ms'] / 1000:.0f} giây): " + ", ".join(f"{b['nhan']} [{b['trang_thai']}]" for b in t["buoc"]))
    print("  ", t["chu"][:500].replace("\n", "\n   "))
    for c in (t.get("mang") or {}).get("ca_thu", []):
        for x in c["ca"]:
            print("   ca mẫu", x["dat"], x["vao"], "->", x["ra"][:120])
    ds = m.goi("GET", "/ket-noi")
    print("   đang bật ngay sau khi viết:", [k["bat"] for k in ds])
    if not ds:
        return
    m.goi("PATCH", f"/ket-noi/{ds[0]['ma']}", bat=True)
    print("   lời tả:", [(c["ten"], c["mo_ta"]) for c in ds[0]["cong_cu"]])
    hoi = [("Đơn 320 nghìn, nặng 2,3 ký, giao ngoại thành thì phí giao bao nhiêu?", "47.000"), ("Khách nội thành mua 650k, hàng 4 ký, ship nhiêu?", "miễn phí (0)"), ("ship 1 ký 1 nội thành đơn 90k?", "27.000")]
    with ThreadPoolExecutor(3) as nhom_:
        for (cau, dung), x in zip(hoi, nhom_.map(lambda h: m.hoi(h[0]), hoi)):
            print(f"   đúng là {dung}: {x['chu'][:160]!r}, gọi {[b['nhan'] for b in x['buoc']]}, {x['ms'] / 1000:.0f} giây")


def viet_loi(m: May) -> None:
    """Nhờ viết kỹ năng bằng lời, rồi ở cuộc mới hỏi đúng việc đó và một việc nghe giống. Sau đó cho Zero viết lại một câu "khi nào dùng" cụt lủn và đo."""
    t = m.hoi("Viết giúp một kỹ năng soạn tin nhắn nhắc nợ khách sỉ của xưởng: xưng em, gọi chị Hai (khách quen ai cũng gọi vậy); câu đầu hỏi thăm việc bán; nêu số nợ và ngày hẹn; không dùng chữ nợ, viết là phần tiền hàng còn lại; câu cuối luôn là 'Chị Hai xem giúp em nghen'. Dưới 60 chữ.")
    ds = m.goi("GET", "/ky-nang")["ky_nang"]
    print(f"\n== Viết kỹ năng bằng lời ({t['ms'] / 1000:.0f} giây): {[(k['ma'], k['khi_nao']) for k in ds]}\n   {t['chu'][:300]!r}")
    for cau in ("Soạn tin nhắc khách sỉ Thanh Hà còn 12 triệu, hẹn thứ sáu", "Soạn tin cảm ơn khách sỉ Thanh Hà vừa trả 12 triệu"):
        x = m.hoi(cau)
        print(f"   {cau}: mở {_mo_nhung_gi(x) or 'không gì'}. {x['chu'][:330]!r}")
    for ten, khi in (("Bảng giá sỉ", "Khi nhờ báo giá sỉ"), ("Đối soát tiền hàng", "Khi nhờ khớp tiền khách chuyển với đơn"), ("Tin giao hàng", "Khi nhờ soạn tin báo khách hàng đã gửi đi")):
        m.goi("POST", "/ky-nang", ten=ten, khi_nao=khi, chu="Làm theo quy ước của xưởng.")
    if not ds:
        return
    m.goi("PATCH", f"/ky-nang/{ds[0]['ma']}", khi_nao="Tin nhắn cho khách")
    m.goi("POST", f"/ky-nang/{ds[0]['ma']}/mo-ta")
    while (d := m.goi("GET", f"/ky-nang/{ds[0]['ma']}"))["dang"]["dang"]:
        time.sleep(1)
    if l := d["lan_chon"]:
        print(f"   Viết lại câu khi nào dùng: 'Tin nhắn cho khách' chọn đúng {l['dung'][0]}/{l['tong']}, câu mới đúng {l['dung'][1]}/{l['tong']}: {l['moi']}")
    else:
        print("   Viết lại hỏng:", d["dang"]["loi"])


def ve_anh(m: May) -> None:
    """Kỹ năng vẽ ảnh có sẵn: đặt chữ lên một ảnh nền tự dựng. Ảnh ra nằm ở thư mục tệp của bộ não, phải mở ra xem bằng mắt."""
    from PIL import Image, ImageDraw

    from zero import kho
    kho.dat_goc(GOC)
    _o_bo_nao_moi(m, "Thử vẽ ảnh")
    goc = kho.thu_muc_tep(m.bo)
    anh = Image.new("RGB", (1080, 1350), "#E9DCC9")
    ve = ImageDraw.Draw(anh)
    for i in range(9):
        ve.ellipse((80 + i * 95, 620 + (i % 3) * 90, 330 + i * 95, 870 + (i % 3) * 90), fill=("#B5651D", "#8F4A2B", "#D9A066")[i % 3])
    anh.save(goc / "nen.png")
    m.goi("POST", "/kho-zero/san/ve-anh")
    t = m.hoi("Ghi chữ lên ảnh nen.png giúp tôi, lưu thành poster-tet.png: tiêu đề Nghỉ Tết Đinh Mùi, dòng nhỏ Từ 28 tháng Chạp đến hết mùng 6, cuối ảnh ghi Tiệm Mây hẹn gặp lại.")
    print(f"\n== Đặt chữ lên ảnh ({t['ms'] / 1000:.0f} giây): mở {_mo_nhung_gi(t)}, có tệp {(goc / 'poster-tet.png').exists()}: {goc / 'poster-tet.png'}\n   {t['chu'][:300]!r}")
    t = m.hoi("Vẽ cho tôi tấm ảnh bìa Facebook, tô phở bốc khói buổi sáng")
    print(f"   Chưa nối ứng dụng vẽ: thẻ {(t.get('mang') or {}).get('ung_dung')}, {t['chu'][:300]!r}")


CUA_CHU = {"github", "kho_mau", "tu_viet", "ve_anh"}  # việc chỉ Chủ làm được


if __name__ == "__main__":
    mk = secrets.token_hex(8)
    (GOC / "mat-khau-thu.txt").write_text(mk)
    httpx.post(f"http://127.0.0.1:{CONG}/api/lan-dau", json={"ten": "Chủ thử", "mat_khau": mk, "ten_bo_nao": "Thử"}).raise_for_status()
    chu = May("Chủ thử", mk)
    chon = sys.argv[3:] or ["co_ich", "sau_muoi"]
    for ten in set(chon) - CUA_CHU:  # mỗi phần một người không phải Chủ, một bộ não riêng, nên không có lệnh máy
        chu.goi("POST", "/nguoi", ten=ten, mat_khau=mk, ten_bo_nao=ten)
    with ThreadPoolExecutor(len(chon)) as nhom:
        list(nhom.map(lambda t: globals()[t](May("Chủ thử" if t in CUA_CHU else t, mk)), chon))
