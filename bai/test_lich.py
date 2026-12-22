"""Lần chạy tới do code tính, và lịch nói thành lời người dùng đọc được."""
from datetime import datetime

import pytest

from zero import lich
from zero.loi import Loi


def d(chu: str) -> datetime:
    return datetime.fromisoformat(chu)


@pytest.mark.parametrize("l,sau,toi", [
    ({"kieu": "ngay", "gio": "07:00"}, "2026-12-22T06:59:59", "2026-12-22T07:00"),
    ({"kieu": "ngay", "gio": "07:00"}, "2026-12-22T07:00:00", "2026-12-23T07:00"),
    ({"kieu": "ngay", "gio": "00:00"}, "2026-12-31T23:59:59", "2027-01-01T00:00"),
    ({"kieu": "tuan", "thu": [0, 1, 2, 3, 4], "gio": "08:00"}, "2026-12-25T08:00:01", "2026-12-28T08:00"),
    ({"kieu": "tuan", "thu": [1], "gio": "08:00"}, "2026-12-22T09:00", "2026-12-29T08:00"),
    ({"kieu": "thang", "ngay": 31, "gio": "20:00"}, "2027-01-31T20:00", "2027-02-28T20:00"),
    ({"kieu": "thang", "ngay": 31, "gio": "20:00"}, "2028-02-01T00:00", "2028-02-29T20:00"),
    ({"kieu": "thang", "ngay": 31, "gio": "20:00"}, "2027-02-28T20:00", "2027-03-31T20:00"),
    ({"kieu": "thang", "ngay": 5, "gio": "09:00"}, "2026-12-22T10:00", "2027-01-05T09:00"),
    ({"kieu": "mot_lan", "luc": "2026-12-24T15:00:00"}, "2026-12-22T10:00", "2026-12-24T15:00"),
    ({"kieu": "moi", "phut": 30}, "2026-12-22T10:07", "2026-12-22T10:37")])
def test_lan_toi(l, sau, toi):
    assert lich.lan_toi(l, d(sau)) == d(toi)


def test_viec_mot_lan_da_qua_thi_khong_con_lan_nao():
    assert lich.lan_toi({"kieu": "mot_lan", "luc": "2026-12-22T09:00:00"}, d("2026-12-22T09:00")) is None


def test_viec_lap_theo_phut_giu_dung_nhip_ke_ca_khi_tat_may_lau():
    l = {"kieu": "moi", "phut": 30}
    assert lich.lan_toi(l, d("2026-12-22T10:00:04"), d("2026-12-22T10:00")) == d("2026-12-22T10:30")
    assert lich.lan_toi(l, d("2026-12-23T08:12"), d("2026-12-22T10:00")) == d("2026-12-23T08:30")


@pytest.mark.parametrize("l,loi", [
    ({"kieu": "ngay", "gio": "7:5"}, "07:00"), ({"kieu": "ngay", "gio": "24:00"}, "07:00"), ({"kieu": "moi", "phut": 4}, "từ 5"),
    ({"kieu": "tuan", "thu": [], "gio": "07:00"}, "Chưa chọn thứ"), ({"kieu": "tuan", "thu": [7], "gio": "07:00"}, "từ 0 tới 6"),
    ({"kieu": "thang", "ngay": 32, "gio": "07:00"}, "1 tới 31"), ({"kieu": "mot_lan", "luc": "mai"}, "2026-12-24T15:00"),
    ({"kieu": "mot_lan", "luc": "2026-12-22T07:00"}, "đã qua rồi. Bây giờ là 09:00 thứ Ba, 22/12/2026"), ({"kieu": "gì"}, "Chưa rõ lịch"), (None, "Chưa rõ lịch")])
def test_lich_sai_thi_noi_ro_sai_gi(l, loi):
    with pytest.raises(Loi) as e:
        lich.chuan(l, d("2026-12-22T09:00"))
    assert loi in e.value.loi


@pytest.mark.parametrize("l,loi", [
    ({"kieu": "mot_lan", "sau_phut": 15}, "Một lần, 00:05 thứ Tư, 23/12/2026"),
    ({"kieu": "ngay", "gio": "7:00"}, "07:00 mỗi ngày"),
    ({"kieu": "tuan", "thu": [4, 0, 1, 2, 3], "gio": "08:30"}, "08:30 thứ Hai tới thứ Sáu mỗi tuần"),
    ({"kieu": "tuan", "thu": [0, 3], "gio": "08:30"}, "08:30 thứ Hai, thứ Năm mỗi tuần"),
    ({"kieu": "thang", "ngay": 5, "gio": "09:00"}, "09:00 ngày 5 mỗi tháng"),
    ({"kieu": "thang", "ngay": 31, "gio": "09:00"}, "09:00 ngày 31 mỗi tháng, tháng không có ngày đó thì ngày cuối tháng"),
    ({"kieu": "moi", "phut": 45}, "Cứ 45 phút một lần"), ({"kieu": "moi", "phut": 120}, "Cứ 2 giờ một lần")])
def test_lich_noi_thanh_loi(l, loi):
    assert lich.bang_loi(lich.chuan(l, d("2026-12-22T23:50"))) == loi
