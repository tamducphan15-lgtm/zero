"""Lát 1.10, phiên 1.10d: chỗ cắm (phiếu 1.10, bước 4; bài T1.26).

- Trang khai một chỗ cắm có tên; phần sau thả `web\\manh\\<chỗ>\\<tên>.js` là trang có thêm mảnh đó, không sửa tệp nào
  của phần trước.
- Mảnh hỏng (sai cú pháp, ném lỗi, không có hàm) thì ô của nó hiện một dòng, các mảnh khác và trang vẫn chạy.
Bài dùng thư mục mảnh trong `tmp_path`. Phần chạy trong trình duyệt (tệp nạp mảnh) được chạy thật bằng node với một
trang giả; máy không có node thì bài đó tự bỏ qua."""

import asyncio
import json
import shutil
import subprocess

import httpx
import pytest

from dung.phu import bai

CONG = {"tai_may": 45001, "ngoai": 45002}  # chỉ là chữ ở tiêu đề Host của khách thử, không mở cổng
BI_MAT = "CHU-BI-MAT-NGOAI-THU-MUC-MANH-51c2"
TRANG_GIA = r"""
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';
const thuMuc = process.argv[2];
const { napMoiCho } = await import(pathToFileURL(thuMuc + '/nap.mjs'));
const cho = [];
const doc = { createElement: () => o(), querySelectorAll: () => cho };
function o(ten) {
  const x = { dataset: {}, con: [], textContent: '', ownerDocument: doc,
              appendChild(c) { this.con.push(c); return c; }, replaceChildren() { this.con = []; } };
  if (ten) x.dataset.choCam = ten;
  return x;
}
cho.push(o('_khung'), o('trong'), o('mat'));
const ds = JSON.parse(readFileSync(thuMuc + '/ds.json', 'utf8'));
const lay = async (u) => (ds[u] === undefined ? { ok: false, status: 404 } : { ok: true, json: async () => ds[u] });
const nhap = (u) => import(pathToFileURL(thuMuc + '/tai' + u.slice('/manh'.length).replace(/\.js$/, '.mjs')));
await napMoiCho(doc, lay, nhap);
console.log(JSON.stringify(cho.map((c) => ({ chu: c.textContent, con: c.con.map(
  (x) => ({ ten: x.dataset.manh, loi: x.dataset.loi || null, chu: x.textContent })) }))));
"""


@pytest.fixture
def trang(tmp_path):
    """Hai ứng dụng của khung (đường thật của máy chủ), thư mục mảnh là `tmp_path\\manh`."""
    from may_chu.khung.khai import gom_bang
    from may_chu.khung.ung_dung import Khung, dung_hai_ung_dung

    manh = tmp_path / "manh"
    ung = dung_hai_ung_dung(Khung(None, None, thu_muc_manh=manh), gom_bang())

    def lay(duong, cong="ngoai", pt="GET"):
        async def chay():
            vt = httpx.ASGITransport(app=ung[cong], client=("127.0.0.1", 50125))
            async with httpx.AsyncClient(transport=vt, base_url=f"http://127.0.0.1:{CONG[cong]}") as kh:
                return await kh.request(pt, duong)

        return asyncio.run(chay())

    def tha(cho, ten, chu):
        (manh / cho).mkdir(parents=True, exist_ok=True)
        (manh / cho / ten).write_bytes(chu.encode("utf-8"))  # đúng từng byte: không để Windows đổi dấu xuống dòng

    lay.manh, lay.tha = manh, tha
    return lay


@bai("T1.26", lat="1.10", ma=["35.79"], cau=[], nguyen_ly=["P8"])
def test_T1_26_phan_sau_tha_mot_manh_vao_cho_cam_thi_trang_co_them_ma_khong_sua_tep_nao_cua_phan_truoc(trang, tmp_path):
    from may_chu.khung import cho_cam

    truoc = {cong: trang("/", cong) for cong in CONG}
    for tl in truoc.values():  # trang báo sống khai chỗ cắm `_khung` và nạp tệp nạp mảnh, ở cả hai cổng
        assert tl.status_code == 200 and 'data-cho-cam="_khung"' in tl.text and cho_cam.DUONG_NAP in tl.text
    assert trang("/manh/_khung/ds").json() == {"cho": "_khung", "manh": []}, "chưa ai thả mảnh nào"
    nap = trang(cho_cam.DUONG_NAP)
    assert nap.status_code == 200 and "javascript" in nap.headers["content-type"] and "napMoiCho" in nap.text
    # phần sau thả một tệp: chỉ thêm tệp, không sửa gì của phần trước
    chu = "export default (o) => { o.textContent = 'Phần sau chào'; };\n"
    trang.tha("_khung", "chao.js", chu)
    trang.tha("_khung", "ghi-chu.txt", "không phải mảnh")
    trang.tha("_khung", "Ten Sai.js", "tên không đúng khuôn")
    trang.tha("khac", "o-cho-khac.js", chu)
    (tmp_path / "bi-mat.js").write_text(BI_MAT, encoding="utf-8")
    for cong in CONG:
        assert trang("/manh/_khung/ds", cong).json() == {"cho": "_khung", "manh": ["chao"]}
        tl = trang("/manh/_khung/chao.js", cong)
        assert tl.status_code == 200 and tl.text == chu and "javascript" in tl.headers["content-type"]
        assert tl.headers["x-content-type-options"] == "nosniff"
        assert trang("/", cong).content == truoc[cong].content, "trang của phần trước không đổi một byte"
    assert trang("/manh/khac/ds").json()["manh"] == ["o-cho-khac"]
    # chỉ tệp .js đúng khuôn tên, nằm ngay trong thư mục của chỗ cắm, mới ra được
    for duong in ("/manh/_khung/ghi-chu.txt", "/manh/_khung/ghi-chu.js", "/manh/_khung/Ten%20Sai.js",
                  "/manh/_khung/..%2f..%2fbi-mat.js", "/manh/_khung/%2e%2e%5c%2e%2e%5cbi-mat.js", "/manh/../bi-mat.js",
                  "/manh/..%2f/ds", "/manh/_khung/khong-co.js", "/manh/%2e%2e/bi-mat.js", "/manh/CHO%20LA/ds"):
        tl = trang(duong)
        assert tl.status_code == 404 and BI_MAT not in tl.text, duong
    assert trang("/manh/_khung/chao.js", pt="POST").status_code == 405
    # mảnh đi kèm kho code nằm đúng chỗ phiếu ghi: web\manh\<chỗ>\<tên>.js
    assert cho_cam.THU_MUC_MANH.parts[-2:] == ("web", "manh")
    assert cho_cam.cac_manh(cho_cam.THU_MUC_MANH, "_khung") == sorted(
        p.stem for p in (cho_cam.THU_MUC_MANH / "_khung").glob("*.js"))


@bai("T1.26", lat="1.10", ma=["35.79"], cau=[], nguyen_ly=["P8"])
def test_T1_26_manh_hong_thi_o_cua_no_hien_mot_dong_cac_manh_khac_va_trang_van_chay(trang, tmp_path):
    from may_chu.khung import cho_cam

    node = shutil.which("node")
    if node is None:
        pytest.skip("máy không có node: không chạy được tệp nạp mảnh ngoài trình duyệt")
    trang.tha("_khung", "a-tot.js", "export default (o) => { o.textContent = 'MẢNH TỐT A'; };\n")
    trang.tha("_khung", "b-sai-cu-phap.js", "export default (o) => { o.textContent = ;;; \n")
    trang.tha("_khung", "c-nem-loi.js",
              "export default (o) => { o.appendChild({ dataset: {} }); o.textContent = 'dở dang'; throw new Error('x'); };\n")
    trang.tha("_khung", "d-khong-co-ham.js", "export const khac = 1;\n")
    trang.tha("_khung", "e-tot-sau.js", "export default async (o, tin) => { o.textContent = 'MẢNH TỐT E ở ' + tin.cho; };\n")
    (trang.manh / "trong").mkdir()
    thu = tmp_path / "trinh-duyet-gia"
    (thu / "tai" / "_khung").mkdir(parents=True)
    (thu / "nap.mjs").write_text(trang(cho_cam.DUONG_NAP).text, encoding="utf-8")
    ds = {}
    for cho in ("_khung", "trong"):
        ds[f"/manh/{cho}/ds"] = trang(f"/manh/{cho}/ds").json()
    assert ds["/manh/_khung/ds"]["manh"] == ["a-tot", "b-sai-cu-phap", "c-nem-loi", "d-khong-co-ham", "e-tot-sau"]
    for ten in ds["/manh/_khung/ds"]["manh"]:  # trang giả nạp đúng những byte máy chủ trả
        (thu / "tai" / "_khung" / f"{ten}.mjs").write_bytes(trang(f"/manh/_khung/{ten}.js").content)
    (thu / "ds.json").write_text(json.dumps(ds), encoding="utf-8")
    (thu / "trang.mjs").write_text(TRANG_GIA, encoding="utf-8")
    kq = subprocess.run([node, str(thu / "trang.mjs"), thu.as_posix()], capture_output=True, timeout=60)
    assert kq.returncode == 0, kq.stderr.decode("utf-8", "replace")
    khung, trong, mat = json.loads(kq.stdout.decode("utf-8"))
    con = {c["ten"]: c for c in khung["con"]}
    assert list(con) == ["a-tot", "b-sai-cu-phap", "c-nem-loi", "d-khong-co-ham", "e-tot-sau"], "mỗi mảnh một ô"
    assert con["a-tot"] == {"ten": "a-tot", "loi": None, "chu": "MẢNH TỐT A"}
    assert con["e-tot-sau"]["chu"] == "MẢNH TỐT E ở _khung" and con["e-tot-sau"]["loi"] is None, \
        "mảnh đứng sau các mảnh hỏng vẫn chạy"
    for ten in ("b-sai-cu-phap", "c-nem-loi", "d-khong-co-ham"):
        o = con[ten]
        assert o["loi"] == "1" and ten in o["chu"] and "\n" not in o["chu"] and "dở dang" not in o["chu"], o
    assert trong == {"chu": "", "con": []}, "chỗ cắm chưa có mảnh nào thì để trống"
    assert mat["con"] == [] and mat["chu"] and "\n" not in mat["chu"], "không lấy được danh sách: ô hiện một dòng"
