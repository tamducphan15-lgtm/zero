"""Giờ chỉ viết một kiểu."""
from test_trang import p, trinh_duyet  # noqa: F401


def test_gio_khuya_cua_ngay_mai_la_sang_mai(p):  # noqa: F811
    noi = "(luc) => import('/web/js/ngay-gio.js').then((m) => m.ngayGio(luc, { nay: new Date('2026-12-26T22:00') }))"
    assert p.evaluate(noi, "2026-12-27T02:00") == "2:00 sáng mai" and p.evaluate(noi, "2026-12-27T19:30") == "19:30 tối mai"
