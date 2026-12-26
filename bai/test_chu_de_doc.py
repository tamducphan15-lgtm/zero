"""Chữ nhạt vẫn đọc được, và giờ chỉ viết một kiểu."""
import pytest
from test_trang import p, trinh_duyet  # noqa: F401

DO = """async (tong) => {
  window.datTong(tong);
  const { veBuoc } = await import("/web/js/chay-buoc.js"), the = document.createElement("section"); the.className = "the-kinh"; document.querySelector(".trang").replaceChildren(the);
  the.append(veBuoc([{ trang_thai: "cho", ten: "Viết bài", thu: 1, loai: "lam", nguoi_lam: "Zero", chang: 1 }], () => {}));
  await new Promise((r) => setTimeout(r, 400));
  const x = document.createElement("canvas").getContext("2d", { willReadFrequently: true }), so = (m) => { x.clearRect(0, 0, 1, 1); x.fillStyle = m; x.fillRect(0, 0, 1, 1); const d = x.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const chong = (tren, duoi) => tren.slice(0, 3).map((v, i) => v * tren[3] + duoi[i] * (1 - tren[3])), sang = (k) => k.map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((t, v, i) => t + v * [0.2126, 0.7152, 0.0722][i], 0);
  return [...the.querySelectorAll("strong, .huy, .nho")].map((o) => {
    const cha = []; for (let e = o; e; e = e.parentElement) cha.unshift(e);
    let nen = [255, 255, 255], mo = 1; for (const e of cha) { nen = chong(so(getComputedStyle(e).backgroundColor), nen); mo *= +getComputedStyle(e).opacity; }
    const chu = so(getComputedStyle(o).color); chu[3] *= mo;
    const [a, b] = [sang(chong(chu, nen)), sang(nen)].sort((u, v) => v - u); return [o.textContent, (a + 0.05) / (b + 0.05)];
  });
}"""


@pytest.mark.parametrize("tong", ["sang", "toi"])
def test_buoc_chua_toi_cua_quy_trinh_van_doc_duoc(p, tong):  # noqa: F811
    ds = p.evaluate(DO, tong)
    assert len(ds) == 3 and all(ty_le >= 4.5 for _, ty_le in ds), ds


def test_gio_khuya_cua_ngay_mai_la_sang_mai(p):  # noqa: F811
    noi = "(luc) => import('/web/js/ngay-gio.js').then((m) => m.ngayGio(luc, { nay: new Date('2026-12-26T22:00') }))"
    assert p.evaluate(noi, "2026-12-27T02:00") == "2:00 sáng mai" and p.evaluate(noi, "2026-12-27T19:30") == "19:30 tối mai"
