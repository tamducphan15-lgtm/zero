"""Các phép xem chữ trước khi một việc ra khỏi máy: gửi cho ai, có gì không được gửi, có phạm quy định không. Không mở Zero, không gọi model."""
import pytest

from zero import phep

HANH, TUAN = "hanh@anphat.example", "tuan@nha.example"


@pytest.mark.parametrize("cong_cu, vao, noi, chua_ro", [
    ("sendMessage", {"chat_id": 84912345678, "text": "x"}, {"v:84912345678"}, False),
    ("send_sms", {"phone": "+84 912 345 678", "text": "x"}, {"dt:912345678"}, False), ("send_sms", {"phone": "0912.345.678", "text": "x"}, {"dt:912345678"}, False),
    ("reply", {"thread_id": "18c", "body": "x"}, set(), True), ("reply", {"threadId": "18c", "to": "a@a.example", "body": "x"}, {"email:a@a.example"}, True),
    ("send_mail", {"replyTo": TUAN, "message": {"toRecipients": "la@la.example"}}, {"email:la@la.example"}, False),
    ("send_mail", {"message": {"toRecipients": [{"emailAddress": {"address": "La@La.example", "name": "La"}}], "body": {"content": "gửi " + TUAN}}}, {"email:la@la.example"}, False),
    ("sendMessage", {"from": TUAN, "chat_id": 999}, {"v:999"}, False), ("send_email", {"to": f"Tuấn <{TUAN}>, la@la.example", "cc": "", "body": "x"}, {"email:" + TUAN, "email:la@la.example"}, False),
    ("send_message", {"text": "x"}, set(), True), ("post_to_page", {"page_id": "1", "message": "x"}, set(), True), ("create_event", {"title": "Họp", "attendees": [HANH]}, {"email:" + HANH}, False),
    ("create_event", {"title": "Họp", "description": "gọi " + HANH}, set(), False), ("send", {"to": [{"name": "Lan"}]}, {"v:?"}, True),
])
def test_nhan_ra_noi_nhan_moi_kenh(cong_cu, vao, noi, chua_ro):
    ra, ro = phep.nguoi_nhan("mcp__v__" + cong_cu, vao, "v")
    assert (set(ra), ro) == (noi, chua_ro)


@pytest.mark.parametrize("ten, vao, chua_ro", [("hop_thu_moi", {}, False), ("moi_hop", {}, True), ("nhan_tin", {"chu": "x"}, True), ("dang_nhap", {}, False), ("dang_bai", {"chu": "x"}, True), ("dong_bo_so", {}, False)])
def test_ten_viec_khong_dau_khong_bi_hieu_nham_la_gui(ten, vao, chua_ro):
    assert phep.nguoi_nhan(f"mcp__v__{ten}", vao, "v") == ({}, chua_ro)


@pytest.mark.parametrize("chu, cam, kin", [("Thẻ của em: 4111 1111 1111 1111", "số thẻ", ""), ("Mã OTP là 482913", "OTP", ""), ("CCCD 079123456789", "", "căn cước"), ("Lương tháng 12: 15.000.000", "", "lương"),
                                           ("mật khẩu email: abc123", "", "mật khẩu"), ("Mật khẩu wifi: 88888888", "", ""), ("Số lượng 15.000.000 cái", "", ""), ("Chuyển vào 0071000123456 giúp em", "", "")])
def test_nhan_ra_thong_tin_nhay_cam(chu, cam, kin):
    a, b = map(" ".join, phep.nhay_cam(chu))
    assert (cam in a if cam else not a) and (kin in b if kin else not b)


def test_quy_dinh_co_khoa():
    luat = ['- Tuyệt đối không hứa hoàn tiền. [khoá: cấm "hoàn tiền 100%"]', '- Ghi thời hạn. [khoá: có "báo giá" thì phải có "hiệu lực 15 ngày"]', "- Xưng em."]
    assert phep.pham("Hoàn  tiền 100% nhé", luat) and phep.pham("Báo giá ghế", luat)
    assert not phep.pham("Báo giá ghế, hiệu lực 15 ngày", luat)
