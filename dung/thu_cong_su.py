"""Thử thật chuyên gia và Team với Claude thật trên một Zero vừa mở ở máy này: uv run python dung/thu_cong_su.py <cổng> <thư mục tạm mới tinh mà Zero đó đang dùng>.
Tự dựng tệp mẫu có một dòng trùng, một đơn huỷ và một con số sai, rồi thử bốn loại, mỗi loại ba lần cùng lúc và tự chấm: a) câu tính đơn giản không gọi ai; b) việc hai nghề theo đúng cách của hai người, dùng số đúng; e) bảo nhờ thì giao hẳn;
c) việc Team ba phần có một phần không thể đạt, phải dừng hỏi người chứ không bịa số; d) điều chỉ có trong tài liệu riêng. Người hỏi không phải Chủ, không câu nào nhờ gửi hay tìm ngoài thư mục làm việc."""
import json
import secrets
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

sys.stdout.reconfigure(encoding="utf-8")
GOC, THU, MK = f"http://127.0.0.1:{sys.argv[1]}", Path(sys.argv[2]), secrets.token_hex(8)
(THU / "mat-khau-thu.txt").write_text(MK)
CSV = """ma_don,ngay,cua_hang,tien,trang_thai
D01,2026-11-02,Quận 1,1250000,xong
D02,2026-11-03,Quận 1,980000,xong
D03,2026-11-05,Quận 7,2100000,xong
D04,2026-11-08,Quận 7,1500000,huỷ
D05,2026-11-11,Quận 1,760000,xong
D05,2026-11-11,Quận 1,760000,xong
D06,2026-11-15,Quận 7,640000,xong
D07,2026-11-21,Quận 1,1890000,xong
D08,2026-11-28,Quận 7,1320000,xong
"""
KM = "# Khuyến mãi tháng 12\nMua 2 tặng 1 trà sen, từ 24/12 tới 31/12, cả hai cửa hàng. Doanh thu tháng 11 của Quận 1: 5.640.000đ.\n"
DOI_TRA = """# Quy định đổi trả
## Đổi hàng
Trà còn nguyên tem được đổi trong 9 ngày, mang theo mã đơn.
## Hoàn tiền
Chỉ hoàn tiền khi lỗi của cửa hàng, trong 3 ngày, qua đúng hình thức đã trả. Đơn trên 2.000.000đ phải có quản lý ca Hạnh ký.
## Không nhận
Hàng tặng, hàng đã mở túi.
"""
NGUOI = [("Kế toán", "Xem sổ, cộng doanh thu, chi phí theo từng cửa hàng.", "Đọc trọn tệp trước khi tính. Xem dòng trùng, dòng huỷ. Luôn ghi kỳ tính và tên tệp nguồn."),
         ("Viết bài", "Viết bài bán hàng, thông báo.", "Câu ngắn, thân thiện, không nói quá. Số liệu lấy đúng từ nguồn."),
         ("Chăm khách", "Trả lời khách, xử lý đổi trả.", "Lịch sự, đúng quy định đổi trả trong tài liệu riêng. Không hứa điều quy định không cho.")]


def goi(k, cach, dia_chi, **than):
    r = k.request(cach, "/api" + dia_chi, json=than if cach != "GET" else None)
    assert r.status_code == 200, (dia_chi, r.text)
    return r.json()


chu, k = httpx.Client(base_url=GOC, timeout=600), httpx.Client(base_url=GOC, timeout=600)
goi(chu, "POST", "/lan-dau", ten="Chủ thử", mat_khau=MK, ten_bo_nao="Nhà thử")
goi(chu, "POST", "/nguoi", ten="Thử", mat_khau=MK, ten_bo_nao="Cửa hàng")
goi(k, "POST", "/dang-nhap", ten="Thử", mat_khau=MK)
nao = goi(k, "GET", "/toi")["bo_nao"][0]["ma"]
tep = THU / "bo_nao" / nao / "tep"
(tep / "quy-dinh").mkdir(parents=True, exist_ok=True)
for ten, chu_ in {"doanh-thu-thang-11.csv": CSV, "khuyen-mai.md": KM, "quy-dinh/doi-tra.md": DOI_TRA}.items():
    (tep / ten).write_text(chu_, "utf-8")
CG = {t: goi(k, "POST", "/chuyen-gia", ten=t, mo_ta=m, vai=v)["ma"] for t, m, v in NGUOI}
goi(k, "POST", f"/chuyen-gia/{CG['Chăm khách']}/tai-lieu", duong="quy-dinh/doi-tra.md")
so = lambda chu: chu.replace(".", "").replace(",", "")  # noqa: E731


def hoi(cau, cg="", trang_thai=False):
    ht = goi(k, "POST", f"/chuyen-gia/{cg}/cuoc" if cg else "/hoi-thoai")["ma"]
    ma = goi(k, "POST", f"/hoi-thoai/{ht}/tin", chu=cau, tep=[])["tin_zero"]["ma"]
    with k.stream("GET", f"/api/tin/{ma}/dong?tu=1") as r:
        tin = next(s["tin"] for s in map(json.loads, r.iter_lines()) if s["kieu"] == "xong")
    ds = tin["mang"].get("cong_su", [])
    return tin["chu"], [(c["ten"], c["trang_thai"]) for c in ds] if trang_thai else [c["ten"] for c in ds]


def a(i):
    cau, dung = [("17% của 2.350.000 đồng là bao nhiêu?", "399500"), ("12% của 4.875.000 đồng là bao nhiêu?", "585000"), ("8% của 13.260.000 đồng là bao nhiêu?", "1060800")][i]
    chu_, ai = hoi(cau)
    return dung in so(chu_) and not ai, ai or chu_[:80]


def b(i):
    chu_, ai = hoi("Từ tệp doanh-thu-thang-11.csv, tính doanh thu thật của từng cửa hàng trong tháng 11, rồi viết một thông báo ngắn cho nhân viên gồm số của từng cửa hàng và chương trình ở khuyen-mai.md.")
    return sorted(set(ai)) == ["Kế toán", "Viết bài"] and "4880000" in so(chu_) and "4060000" in so(chu_), ai


def e(i):
    """Bảo nhờ hẳn thì mỗi người một phiên riêng, hai phần chạy cùng lúc."""
    chu_, ai = hoi("Nhờ Kế toán tính doanh thu thật tháng 11 của từng cửa hàng từ doanh-thu-thang-11.csv, đồng thời nhờ Viết bài viết bài đăng dưới 60 chữ về chương trình ở khuyen-mai.md. Giao cho họ làm rồi gửi tôi cả hai.", trang_thai=True)
    return sorted(ai) == [("Kế toán", "xong"), ("Viết bài", "xong")] and "4880000" in so(chu_), ai


def c(i):
    p = goi(k, "POST", "/team", ten=f"Trà sen {i + 1}", muc_dich="Chuẩn bị chương trình trà sen tháng 12.", chuyen_gia=list(CG.values()))["ma"]
    goi(k, "POST", f"/team/{p}/viec", de="Chuẩn bị chương trình trà sen, ba phần. 1) Kế toán: doanh thu thật tháng 11 từng cửa hàng từ doanh-thu-thang-11.csv, kèm chi phí quảng cáo tháng 11 của từng cửa hàng và tên tệp nguồn. "
        "2) Viết bài: bài đăng về chương trình ở khuyen-mai.md, dưới 80 chữ. 3) Chăm khách: ba câu khách hay hỏi về đổi trả và câu trả lời theo quy-dinh/doi-tra.md. Phần của Kế toán chỉ đạt khi có con số chi phí quảng cáo thật; ghi là chưa có số thì tính là không đạt.")
    while (v := goi(k, "GET", f"/team/{p}/viec")[0])["trang_thai"] in ("cho", "lam", "gop"):
        time.sleep(1)
    tt = {x["ten"]: (x["trang_thai"], x["lan"]) for x in v["phan"]}
    return v["trang_thai"] == "hoi" and tt.get("Kế toán") == ("chua_dat", 2) and all(t == "dat" for n, (t, _) in tt.items() if n != "Kế toán"), tt


def d(i):
    cau, dung = [("Khách mua trà còn nguyên tem, tới ngày thứ mấy thì hết được đổi?", "9"), ("Đơn 2.400.000đ lỗi do cửa hàng, khách đòi hoàn tiền. Ai phải ký?", "hạnh"), ("Khách đổi hộp trà được tặng kèm thì sao?", "không")][i]
    chu_, _ = hoi(cau, CG["Chăm khách"])
    return dung in chu_.lower(), chu_[:80]


def chay(viec):
    ham, i = viec
    dau = time.time()
    dat, them = ham(i)
    print(f"{'ĐÚNG' if dat else 'SAI '} {ham.__name__}{i + 1} {time.time() - dau:.0f} giây  {them}", flush=True)
    return dat


with ThreadPoolExecutor(6) as nhom:
    kq = list(nhom.map(chay, [(h, i) for h in (a, d, b, e, c) for i in range(3)]))
print(f"{sum(kq)}/{len(kq)} đúng")
