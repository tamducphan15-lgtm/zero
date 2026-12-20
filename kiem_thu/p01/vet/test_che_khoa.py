"""T1.7: cài khoá giả vào tin, lỗi, tệp, kể cả mật khẩu người dùng dán vào chat: không xuất hiện trong vết, nhật ký,
tin báo, câu trả lời, và không nằm trong chữ gửi tới model giả. Mọi khoá ở đây là chuỗi bịa, ghép từ mảnh vô nghĩa."""

import copy
import io
import logging

import pytest

from dung.phu import bai
from kiem_thu.p01.vet.conftest import T0, byte_cua_kho, dong_moi, ma

NHAN = dict(lat="1.8", ma=["30.22", "33.57"], cau=[18, 48], nguyen_ly=["C8.3", "C8.5", "C10.4", "F23"])
NHAN_CHE = dict(lat="1.8", ma=["30.22"], cau=[18, 48], nguyen_ly=["C8.3", "C8.5", "C10.4", "F23"])  # chỉ hàm che
BIA = "Zz9bia0Qx"
# tên: (chuỗi bịa đúng dạng, mảnh phải biến mất)
KHOA_GIA = {
    "khoá API kiểu sk": ("sk-" + "ant-api03-" + BIA * 5, BIA * 5),
    "khoá xAI": ("xai-" + BIA * 4, BIA * 4),
    "khoá Groq": ("gsk_" + BIA * 4, BIA * 4),
    "khoá GitHub": ("ghp_" + BIA * 4, BIA * 4),
    "khoá Google": ("AIza" + BIA * 4, BIA * 4),
    "khoá Slack": ("xoxb-" + "1234-" + BIA * 3, BIA * 3),
    "khoá AWS": ("AKIA" + "Q7ZBIA0X9K2M4N6P", "Q7ZBIA0X9K2M4N6P"),
    "token trang Meta": ("EAAB" + BIA * 6, BIA * 6),
    "token bot Telegram": ("7123456789:" + "AAH" + BIA * 4, "AAH" + BIA * 4),
    "JWT": ("eyJ" + BIA * 2 + "." + "eyJ" + BIA * 3 + "." + BIA * 2, BIA * 3),
    "mật khẩu trong chuỗi kết nối": ("postgresql://zero:" + "MkBia_741" + "@db.noi-bo:5432/so", "MkBia_741"),
    "mật khẩu trong địa chỉ web": ("https://quanly:" + "MkBia_852" + "@kho.noi-bo/tai", "MkBia_852"),
    "thanh Bearer": ("Authorization: Bearer " + "bia.TOKEN-" + BIA * 2, "bia.TOKEN-" + BIA * 2),
    "Bearer đứng riêng": ("gửi kèm Bearer " + "biaTOKEN" + BIA * 2 + " nhé", "biaTOKEN" + BIA * 2),
    "token nhúng trong địa chỉ": ("https://graph.vi-du/v1/me?access_token=" + "BiaTok" + BIA + "&fields=id",
                                  "BiaTok" + BIA),
    "app_secret": ('{"app_secret": "' + "BiaSec" + BIA + '"}', "BiaSec" + BIA),
    "refresh_token": ("refresh_token=" + "BiaRef" + BIA, "BiaRef" + BIA),
    "api_key viết kiểu khoá bằng": ("API_KEY=" + "BiaKey" + BIA, "BiaKey" + BIA),
    "cookie": ("Cookie: " + "phien=BiaCk" + BIA, "BiaCk" + BIA),
    "mật khẩu dán vào chat": ("mật khẩu của em là " + "Bia!Mat#Khau9", "Bia!Mat#Khau9"),
    "mật khẩu có dấu hai chấm": ("Mật khẩu: " + "Bia@Mk_2026", "Bia@Mk_2026"),
    "password tiếng Anh": ("password is " + "Bia$Pw_7788", "Bia$Pw_7788"),
    "pass viết tắt": ("pass wifi: " + "BiaWifi#4455", "BiaWifi#4455"),
    "mk viết tắt": ("mk: " + "BiaMk#9911", "BiaMk#9911"),
    # điểm L7 (phiên nối 1.8e): ô mang tên khoá mà giá trị nhiều chữ, khối khoá riêng dạng PEM, token Google
    "ô password nhiều chữ": ("password: correct horse battery staple", "horse battery staple"),
    "ô pwd nhiều chữ": ("pwd = bia xanh la cay", "xanh la cay"),
    "ô mat_khau nhiều chữ": ("mat_khau: bia do tim vang", "do tim vang"),
    "ô api_key nhiều chữ": ("api_key: bia khoa hai ba", "khoa hai ba"),
    "khối PEM": ("-----BEGIN PRIVATE KEY-----\n" + "PemBia" + BIA * 5 + "\n" + BIA * 6 + "\n-----END PRIVATE KEY-----",
                 "PemBia" + BIA * 5),
    "token Google ya29": ("ya29." + "a0Bia" + BIA * 4, "a0Bia" + BIA * 4),
}
SO_GIA = {
    "số điện thoại": ("gọi 0912345678 giúp em", "0912345678"),
    "số điện thoại có mã nước": ("số +84912345678 nhé", "84912345678"),
    "số căn cước": ("căn cước 079200012345 của khách", "079200012345"),
    "số thẻ": ("thẻ 4111 1111 1111 1111 hết hạn", "4111 1111 1111 1111"),
    "số thẻ viết liền": ("thẻ 4111111111111111.", "4111111111111111"),
    "số tài khoản ngân hàng": ("stk Vietcombank 0071000123456 nhé", "0071000123456"),
    "số tài khoản có chữ chen": ("số tài khoản của em là: 1903 5566 7788 nha", "1903 5566 7788"),
    "chuyển khoản": ("chuyển khoản vào 19035566778801 giúp em", "19035566778801"),
    # điểm L7 (phiên nối 1.8e): các cách viết người kiểm đã chạy
    "số thẻ có chấm": ("thẻ 4111.1111.1111.1111 hết hạn", "4111.1111.1111.1111"),
    "số thẻ cách hai dấu trắng": ("thẻ 4111  1111  1111  1111 nhé", "1111  1111"),
    "số chứng minh chín số": ("cmnd 273846159 của khách", "273846159"),
    "số điện thoại có dấu cách": ("gọi 0912 345 678 giúp em", "0912 345 678"),
    "số điện thoại có chấm": ("zalo 0912.345.678 nha", "0912.345.678"),
    "số điện thoại +84 có dấu cách": ("số +84 912 345 678 nhé", "912 345 678"),
    "số bàn": ("gọi số bàn 02838221234 nhé", "02838221234"),
    "số bàn có dấu cách": ("văn phòng 028 3822 1234 nhé", "028 3822 1234"),
}
NHAN_236 = dict(lat="1.8", ma=["30.22"], cau=[18, 48, 236], nguyen_ly=["C8.3", "C8.5", "C10.4", "F23"])
DIEN_THOAI = ("số điện thoại", "số điện thoại có mã nước", "số điện thoại có dấu cách", "số điện thoại có chấm",
              "số điện thoại +84 có dấu cách", "số bàn", "số bàn có dấu cách")  # câu 236: model thấy, vết thì không
DT_DA_CHE = "[đã che: số điện thoại]"
TAT_CA = {**KHOA_GIA, **SO_GIA}


def _che():
    from loi.vet import che
    return che


def _doan():
    """Một đoạn chữ mang mọi khoá giả, và danh sách mảnh phải biến mất."""
    return "\n".join(f"{ten}: {chuoi}" for ten, (chuoi, _) in TAT_CA.items()), [m for _, m in TAT_CA.values()]


@pytest.mark.parametrize("ten", sorted(TAT_CA))
@bai("T1.7", **NHAN_CHE)
def test_khoa_gia_trong_tin_trong_loi_trong_tep_deu_bi_che(ten, tmp_path):
    che = _che()
    chuoi, manh = TAT_CA[ten]
    tin = f"Anh ơi {chuoi} em gửi rồi đó"
    assert manh not in che.che(tin) and che.che(tin).startswith("Anh ơi") and che.che(tin) != tin
    try:
        try:
            raise ConnectionError(f"không nối được: {chuoi}")
        except ConnectionError as trong:
            raise RuntimeError("gọi ứng dụng hỏng") from trong
    except RuntimeError as loi:
        assert manh not in che.che_loi(loi) and "gọi ứng dụng hỏng" in che.che_loi(loi)
        assert "không nối được" in che.che_loi(loi), "lỗi lồng bên trong cũng được che rồi mới trả ra"
    tep = tmp_path / "cau_hinh.env"
    tep.write_text(f"# tệp người dùng đưa\n{chuoi}\nten_shop=Tiệm Mộc An\n", encoding="utf-8")
    da_che = che.che(tep.read_text(encoding="utf-8"))
    assert manh not in da_che and "Tiệm Mộc An" in da_che


@bai("T1.7", **NHAN)
def test_che_khong_dong_toi_ma_van_tay_gio_va_chu_thuong(so_vet):
    che = _che().che
    lanh = (f"Việc {ma('viec', 12)} bước 3, thẻ the_01JFZ8K2M4N6P8Q0R2S4T6V8X0, vân tay {'ab12' * 16}, "
            f"lúc {T0}, 1.850.000 đồng, đơn DH-1042, 12 tệp, 4096 byte, token là thứ model đếm, mật khẩu thì không lưu")
    assert che(lanh) == lanh
    doan, _ = _doan()
    assert che(che(doan)) == che(doan), "che hai lần ra đúng như che một lần"
    assert che("") == ""


@bai("T1.7", **NHAN_236)
def test_chu_gui_model_che_so_the_tai_khoan_can_cuoc_con_so_dien_thoai_thi_model_thay():
    che = _che()
    doan, manh = _doan()
    gui = che.che_gui_model(doan)
    assert all(m not in gui for _, m in KHOA_GIA.values()), "khoá và mật khẩu thì gửi đâu cũng che"
    for ten, (_, m) in SO_GIA.items():
        assert (m in gui) == (ten in DIEN_THOAI), ten
    assert che.che(doan, dich="gui_model") == gui and "0912345678" in che.che_gui_model("gọi 0912345678 đặt lịch")
    cay = che.che_cay({"khach": "chị Lan 0912345678", "stk": "stk 0071000123456", "token": "x"}, dich="gui_model")
    assert cay == {"khach": "chị Lan 0912345678", "stk": "stk [đã che: số tài khoản]", "token": che.DA_CHE}
    assert "0912345678" in che.che_loi(ValueError("không gọi được 0912345678"), dich="gui_model")


@bai("T1.7", **NHAN_236)
def test_khong_co_duong_nao_gui_model_ma_bo_che_so_the_tai_khoan_can_cuoc():
    che = _che()
    doan, manh = _doan()
    for la in ("khong_che", "", None, False, "GUI_MODEL", 0):  # đích lạ: che hết cả đoạn, không rơi về "không che"
        assert che.che(doan, dich=la) == che.CHE_HET
        assert che.che_cay([doan], dich=la) == [che.CHE_HET] and che.che_loi(ValueError(doan), dich=la) == che.CHE_HET
    for ham in (che.che, che.che_cay, che.che_loi, che.che_gui_model):
        with pytest.raises(TypeError):
            ham(doan, so_nhay_cam=False)  # công tắc hai nấc cũ không còn
    assert che.DICH == ("luu", "gui_model")


@bai("T1.7", **NHAN_236)
def test_vet_nhat_ky_tin_bao_che_het_ca_so_dien_thoai(so_vet, anh):
    che = _che()
    doan, manh = _doan()
    assert che.che(doan) == che.che(doan, dich="luu") and all(m not in che.che(doan) for m in manh)
    assert che.che("gọi 0912345678") == "gọi " + DT_DA_CHE, "đích luu che trắng, không để lại số nào (câu 236)"
    viec = ma("viec", 6)
    vet = so_vet.ghi(dong_moi("nguoi_go_tay", noi_dung_da_che=doan, viec=viec), T0)
    tin = so_vet.bao("thuong", anh.nguoi, doan, T0)
    ra = io.StringIO()
    may = logging.StreamHandler(ra)
    may.addFilter(che.LocNhatKy())
    nk = logging.getLogger("zero.bai.t1_7.cau_236")
    nk.addHandler(may)
    nk.propagate = False
    try:
        nk.warning("khách nhắn: %s", doan)
    finally:
        nk.removeHandler(may)
    for chu in (vet.noi_dung_da_che, tin.noi_dung, ra.getvalue(), repr(so_vet.vi_sao(anh, viec))):
        assert all(m not in chu for m in manh)


@bai("T1.7", **NHAN_236)
def test_mau_so_tai_khoan_bat_gi_va_khong_bat_gi():
    che = _che().che
    for chu in ("STK: 0071000123456", "Số tài khoản 0071.0001.23456", "so tai khoan MB Bank - 0071000123456",
                "tài khoản ngân hàng ACB của shop: 123456", "account number 0071000123456", "số tk 00710001234",
                "chuyen khoan qua 0071000123456"):
        assert "[đã che: số tài khoản]" in che(chu, dich="gui_model") and "0071" not in che(chu), chu
    for chu in ("đơn 20261219001 đã giao", "mã vận đơn 8412345678901", "tài khoản Zalo của chị Lan", "12 tệp, 4096 byte",
                "stk em gửi sau nha"):
        assert che(chu, dich="gui_model") == chu, chu


@bai("T1.7", **NHAN_236)
def test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_o_mang_ten_khoa_che_toi_het_dong_khoi_pem_token_google():
    """Điểm L7: `password: correct horse battery staple` ra `password: [đã che] horse battery staple`, cả khi gửi
    model; khối PEM và token Google `ya29` không che. Ô mang tên khoá nay che tới hết dòng."""
    che = _che()
    for dich in che.DICH:
        for o in ("password: ", "pwd = ", "mat_khau: ", "api_key: ", "PASSWORD=", "app_secret : ", "khoa_api = "):
            ra = che.che(o + "correct horse battery staple\ndòng sau còn nguyên", dich=dich)
            assert ra == o + che.DA_CHE + "\ndòng sau còn nguyên", (o, dich)
            assert che.che(ra, dich=dich) == ra
        for dau in ("", "RSA ", "EC ", "OPENSSH ", "ENCRYPTED "):
            khoi = (f"-----BEGIN {dau}PRIVATE KEY-----\n" + "PemBia" + BIA * 5 + "\n" + BIA * 3 + "==\n"
                    + f"-----END {dau}PRIVATE KEY-----")
            ra = che.che(f"khoá của máy:\n{khoi}\nhết", dich=dich)
            assert ra == "khoá của máy:\n[đã che: khoá riêng]\nhết", (dau, dich)
        cut = che.che("dán dở:\n-----BEGIN PRIVATE KEY-----\n" + "PemBia" + BIA * 5 + "\n" + BIA, dich=dich)
        assert cut == "dán dở:\n[đã che: khoá riêng]", "khối không có dòng kết thì che tới hết chữ"
        assert che.che("token " + "ya29." + "a0Bia" + BIA * 4 + " của Google", dich=dich) == (
            f"token {che.DA_CHE} của Google")
        # ô nằm trong địa chỉ thì giá trị dừng ở dấu và; ô có nháy thì giá trị là phần trong nháy
        assert che.che("https://vi-du/v1?api_key=" + "BiaKey" + BIA + "&trang=2 xong", dich=dich) == (
            f"https://vi-du/v1?api_key={che.DA_CHE}&trang=2 xong")
        assert che.che('{"password": "' + "bia hai ba" + '", "ten": "An"}', dich=dich) == (
            '{"password": ' + che.DA_CHE + ', "ten": "An"}')


@bai("T1.7", **NHAN_236)
def test_l7_dung_cac_chuoi_nguoi_kiem_da_chay_so_the_co_cham_dien_thoai_co_dau_cach_chung_minh_chin_so():
    """Điểm L7: số thẻ `4111.1111.1111.1111` hay cách hai dấu trắng không che cả khi gửi model; điện thoại
    `0912 345 678`, `0912.345.678`, `+84 912 345 678`, số bàn 11 số không che ở vết; CMND 9 số không che."""
    che = _che().che
    for the in ("4111.1111.1111.1111", "4111  1111  1111  1111", "4111 1111 1111 1111", "4111-1111-1111-1111",
                "3782.822463.10005", "4111\t1111\t1111\t1111"):
        for dich in ("luu", "gui_model"):
            assert che(f"thẻ {the} hết hạn", dich=dich) == "thẻ [đã che: số thẻ] hết hạn", (the, dich)
    assert che("mã 4111.1111.1111.1112 nhé") == "mã 4111.1111.1111.1112 nhé", "sai phép kiểm số thẻ thì không đụng"
    for so in ("0912 345 678", "0912.345.678", "+84 912 345 678", "+84.912.345.678", "+84 912345678", "+84912345678",
               "84912345678", "0912345678", "091 234 5678", "0912 34 56 78", "0912 345678", "02838221234",
               "028 3822 1234", "028.3822.1234", "0236 382 2123", "+84 28 3822 1234", "+842838221234"):
        assert che(f"gọi {so} giúp em") == f"gọi {DT_DA_CHE} giúp em", so  # đích luu: không còn số nào
        assert che(f"gọi {so} giúp em", dich="gui_model") == f"gọi {so} giúp em", so  # câu 236: model thấy
        assert che(che(f"gọi {so}.")) == che(f"gọi {so}.") == f"gọi {DT_DA_CHE}.", so
    assert che("gọi 0912 345 678 30 phút nữa") == f"gọi {DT_DA_CHE} 30 phút nữa"
    for chu in ("cmnd 273846159", "CMND: 273846159", "số chứng minh nhân dân của khách là 273846159",
                "chung minh thu so 273846159", "CMTND 273846159", "chứng minh 273846159"):
        for dich in ("luu", "gui_model"):
            ra = che(chu, dich=dich)
            assert "[đã che: số định danh]" in ra and "273846159" not in ra, (chu, dich)


@bai("T1.7", **NHAN_236)
def test_cau_thuong_khong_bi_che_nham_ma_don_ngay_gio_so_tien_chu_pass_chu_mk():
    """Mẫu mới của phiên 1.8e không đụng mã đơn dài toàn số, ngày giờ, số tiền, tên model, và câu có chữ "pass",
    "mk", "token", "chứng minh" theo nghĩa thường."""
    che = _che().che
    for chu in ("đơn 20261219001 đã giao", "mã vận đơn 8412345678901", "mã đơn 273846159 đã giao",
                "doanh thu 150000000 đồng", "tổng 1.850.000 đồng, cọc 84.000.000 đồng", "tổng 84.912.345.678 đồng",
                "tổng 10.912.345.678 đồng", "bảng giá: 1.200.000 2.300.000 4.100.000 5.600.000",
                "ngày 08.12.2026 19.48", "lúc 2026-12-20 09:30:15", "20/12/2026 lúc 19:48", "hẹn 09.30 ngày 20.12.2026",
                f"lúc {T0}", "kích thước 0.5 x 1.2 m", "bản 0.741.2 và 1.8.12", "toạ độ 10.776889, 106.700806",
                "em pass môn rồi nha", "anh pass lại cái ghế cho bạn", "mk nghĩ đơn này ổn",
                "passport của khách còn hạn",
                "3 token vào, 12 token ra", "token là thứ model đếm, mật khẩu thì không lưu", "tokens: 1200",
                "chứng minh rằng doanh thu tăng", "cmnd em gửi sau", "chứng minh 12 đơn đã giao",
                "gpt-5.2-2026-01-01", "claude-fable-5-2", "llama3.3:70b", "-----BEGIN CERTIFICATE-----",
                "ya29 là đầu token của Google", "số bàn 12, tầng 2", "0912 đơn, 345 khách",
                "mã 0912 2026 1548"):  # 12 số chia nhóm bốn, đúng phép kiểm số thẻ, nhưng số thẻ dài từ 13 số
        for dich in ("luu", "gui_model"):
            assert che(chu, dich=dich) == chu, (chu, dich)


@bai("T1.7", **NHAN_236)
def test_ho_da_nhan_chu_nhay_cam_dan_tro_troi_khong_kem_chu_bao_truoc_thi_khong_mau_nao_bat():
    """Bản sửa 5 mục 8 nhận là CÒN HỞ: mật khẩu, mã OTP, mã PIN, số tài khoản, số chứng minh 9 số dán trơ trọi.
    Bài không giữ rào, chỉ ghi lại hành vi hôm nay; phiên nào đóng được thì đổi các dòng này."""
    che = _che().che
    for chu in ("Bia!Mat#Khau9", "mã OTP 482913", "PIN 4821", "0071000123456", "273846159", "secret hunter2",
                "token la abcBia0Qx"):
        for dich in ("luu", "gui_model"):
            assert che(chu, dich=dich) == chu, (chu, dich)
    assert che("gọi 0912-345-678") == "gọi 0912-345-678", "điện thoại viết có gạch: phiếu không kê, còn sót"
    # bắt nhầm đã biết: chữ thường đứng trước dãy số, và câu có "pass là", "mk là"
    assert che("chứng minh doanh thu 150000000") != "chứng minh doanh thu 150000000"
    assert che("pass là xong") != "pass là xong" and che("token: 1200 vào") != "token: 1200 vào"


@bai("T1.7", **NHAN_CHE)
def test_ham_che_loi_thi_che_het_ca_doan(monkeypatch):
    che = _che()
    assert che.che(None) == che.CHE_HET and che.che(b"sk-abc") == che.CHE_HET and che.che(12) == che.CHE_HET

    def hong(chu, dich):
        raise RuntimeError("bộ che hỏng")

    monkeypatch.setattr(che, "_che_chu", hong)
    doan, manh = _doan()
    assert che.che(doan) == che.CHE_HET and che.che("chữ thường") == che.CHE_HET
    assert che.che_cay({"a": [doan, 1]}) == {che.CHE_HET: [che.CHE_HET, 1]}, "tên ô cũng là chữ, cũng che hết"
    assert all(m not in che.che_loi(ValueError(doan)) for m in manh)


@bai("T1.7", **NHAN_CHE)
def test_ket_qua_ung_dung_long_nhau_duoc_lam_sach_ma_khong_sua_du_lieu_goc():
    che = _che()
    tok, sec = "EAAB" + BIA * 6, "BiaSec" + BIA
    goc = {"data": [{"id": "123", "ten": "Tiệm Mộc An", "access_token": tok}],
           "paging": {"next": f"https://graph.vi-du/v1/trang?access_token={tok}&after=abc"},
           "error": {"message": f"Invalid OAuth access token {tok}",
                     "error_user_msg": {"app_secret": sec, "refresh_token": "BiaRef" + BIA, "ghi_chu": ("x", tok)}},
           "headers": {"Authorization": "Bearer " + tok}, "so": 5, "bat": True, "trong": None,
           "khoa_api": "khong-theo-mau-nao-nhung-ten-o-la-khoa", "mat_khau": "cungvay123"}
    ban_sao = copy.deepcopy(goc)
    sach = che.che_cay(goc)
    assert goc == ban_sao, "dữ liệu gốc không bị sửa"
    chu = repr(sach)
    assert tok not in chu and sec not in chu and BIA not in chu
    assert "khong-theo-mau" not in chu and "cungvay123" not in chu, "ô mang tên khoá thì che cả giá trị"
    assert sach["data"][0]["ten"] == "Tiệm Mộc An" and (sach["so"], sach["bat"], sach["trong"]) == (5, True, None)
    assert "after=abc" in sach["paging"]["next"] and type(sach["error"]["error_user_msg"]["ghi_chu"]) is tuple
    vong = []
    vong.append(vong)
    assert che.CHE_HET in repr(che.che_cay(vong)), "cây tự trỏ vào mình: che hết, không treo"


@bai("T1.7", **NHAN)
def test_khoa_gia_khong_nam_trong_vet_va_tin_bao_ke_ca_tung_byte_cua_tep_so(so_vet, anh, noi):
    doan, manh = _doan()
    viec = ma("viec", 5)
    vet = so_vet.ghi(dong_moi("nguoi_go_tay", noi_dung_da_che=doan, viec=viec), T0)
    tin = so_vet.bao("hong", anh.nguoi, f"Không gửi được: {doan}", T0 + 1)
    doc = so_vet.vi_sao(anh, viec)
    assert doc == (vet,) and so_vet.kiem_chuoi() is None
    for chu in (vet.noi_dung_da_che, doc[0].noi_dung_da_che, tin.noi_dung, repr(so_vet.dong), repr(so_vet.tin_bao)):
        assert all(m not in chu for m in manh)
    assert "Không gửi được" in tin.noi_dung and "khoá GitHub" in vet.noi_dung_da_che
    so_vet._kho.dong()
    tho = byte_cua_kho(noi.goc)
    assert "khoá GitHub".encode() in tho, "bài đang đọc đúng tệp sổ"
    assert all(m.encode() not in tho for m in manh)


@bai("T1.7", **NHAN)
def test_dong_da_ghi_tu_truoc_ma_nay_bo_che_nhan_ra_khoa_thi_khong_tra_chu_ra(so_vet, anh, monkeypatch):
    """Che trước khi trả ra: một mẫu mới thêm sau này bắt được chữ đã nằm trong sổ thì dòng trả ra không mang chữ."""
    from loi.vet import so

    viec = ma("viec", 5)
    cu = so_vet.ghi(dong_moi(noi_dung_da_che="mã cửa kho là BIA-CUA-7741", viec=viec), T0)
    assert "BIA-CUA-7741" in cu.noi_dung_da_che
    monkeypatch.setattr(so, "che", lambda chu, **kw: chu.replace("BIA-CUA-7741", "[đã che]"))
    (ra,) = so_vet.vi_sao(anh, viec)
    assert (ra.noi_dung_da_che, ra.da_xoa, ra.van_tay) == ("", True, cu.van_tay)
    assert so_vet.kiem_chuoi() is None, "sổ không bị sửa, chuỗi vẫn lành"


@bai("T1.7", **NHAN_CHE)
def test_khoa_gia_khong_vao_nhat_ky():
    che = _che()
    doan, manh = _doan()
    ra = io.StringIO()
    may = logging.StreamHandler(ra)
    may.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s"))
    may.addFilter(che.LocNhatKy())
    nk = logging.getLogger("zero.bai.t1_7")
    nk.addHandler(may)
    nk.setLevel(logging.DEBUG)
    nk.propagate = False
    try:
        nk.info("người dùng dán: %s", doan)
        nk.warning(doan)
        nk.error("gọi %s hỏng, tham số %r", "pos", {"token": KHOA_GIA["khoá GitHub"][0]})
        try:
            raise RuntimeError(doan)
        except RuntimeError:
            nk.exception("lượt hỏng")
        nk.info("POST /tts chu=%s", "mk: " + "BiaMk#9911")
    finally:
        nk.removeHandler(may)
    chu = ra.getvalue()
    assert all(m not in chu for m in manh)
    assert "người dùng dán" in chu and "lượt hỏng" in chu and "RuntimeError" in chu and "POST /tts" in chu


@bai("T1.7", **NHAN)
def test_khoa_gia_trong_chat_khong_toi_model_gia_khong_vao_cau_tra_loi_khong_vao_so(tao_the_gioi_that):
    """Chữ đi qua `che` trước khi vào lượt: mọi khối ngữ cảnh model giả nhận, câu trả lời, vết và tệp sổ đều sạch."""
    che = _che().che
    doan, manh = _doan()
    tg = tao_the_gioi_that()
    ket = tg.chay_luot(tg.anh, tg.hoi_thoai, "chat", [{"noi": che(f"Dạ em nhận được rồi: {doan}")}],
                       tin=che(f"Lưu giúp anh mấy thứ này: {doan}"))
    assert ket["viec"] == "xong" and all(m not in ket["tra_loi"] for m in manh)
    khoi = [k.noi_dung for nc in tg.ban_ngu_canh.ngu_canh.values() for k in nc.khoi]
    assert any("Lưu giúp anh" in k for k in khoi), "tin của anh có tới model giả"
    assert all(m not in k for k in khoi for m in manh)
    tg.so_vet.ghi(tg.dong_vet("nguoi_go_tay", tg.viec_cuoi, noi_dung_da_che=f"Anh gõ: {doan}"), T0)
    assert all(m not in repr(tg.so_vet.vi_sao(tg.anh, tg.viec_cuoi)) for m in manh)
    tg.so_vet._kho.dong()
    assert all(m.encode() not in byte_cua_kho(tg.goc_du_lieu) for m in manh)


@bai("T1.7", **NHAN)
def test_l7_o_ban_model_cung_duoc_che_truoc_khi_ghi(so_vet, anh, noi):
    """Điểm L7, phần của Sổ vết: `ghi` chỉ che ô `noi_dung_da_che`; ghi một dòng `goi_model` có `ban_model` là một
    khoá thì khoá nằm nguyên trong sổ. `ban_model` là ô chữ tự do duy nhất ngoài `noi_dung_da_che`."""
    from loi.hop_dong.m8_vet import van_tay_vet

    viec = ma("viec", 6)
    for i, (ten, (khoa, manh)) in enumerate(sorted(KHOA_GIA.items())[:4]):
        vet = so_vet.ghi(dong_moi("goi_model", ban_model=khoa, ngu_canh=ma("ngu_canh", i + 1), viec=viec, buoc=i + 1),
                         T0 + i)  # đúng ca người kiểm đã chạy: khoá nằm ở ô số bản model
        assert manh not in vet.ban_model and vet.ban_model and vet.van_tay == van_tay_vet(vet), ten
    ten_that = ("gia-1", "claude-fable-5-2", "gpt-5.2-2026-01-01", "gemini-3-pro", "llama3.3:70b")
    for i, ten in enumerate(ten_that):  # tên model thật thì không bị đụng
        assert so_vet.ghi(dong_moi("goi_model", ban_model=ten, ngu_canh=ma("ngu_canh", 9)), T0 + 9 + i).ban_model == ten
    doc = so_vet.vi_sao(anh, viec)
    assert len(doc) == 4 and so_vet.kiem_chuoi() is None
    assert all(manh not in repr(doc) + repr(so_vet.dong) for _, manh in KHOA_GIA.values())
    so_vet._kho.dong()
    tho = byte_cua_kho(noi.goc)
    assert b"claude-fable-5-2" in tho, "bài đang đọc đúng tệp sổ"
    assert all(manh.encode() not in tho for _, manh in KHOA_GIA.values())
