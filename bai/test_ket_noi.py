"""Dán ứng dụng vào là dùng được: hiểu đoạn dán, cất khoá, hỏi trước đúng chỗ."""
import json
import sys
from pathlib import Path

import pytest

from zero import duong, ket_noi, kho, lenh_xoa, quyen
from zero.loi import Loi

MAY = [sys.executable, str(Path(__file__).with_name("may_mcp.py"))]

DAN = [
    ("https://mcp.linear.app/mcp", "linear", "http", "https://mcp.linear.app/mcp", {}),
    ("https://x.vn/sse?api_key=abc123", "x", "sse", "https://x.vn/sse?api_key=${api_key}", {"api_key": "abc123"}),
    ("https://mcp.zapier.com/api/mcp/s/ZjU4YTk1MzctNGQ3NC00/mcp", "zapier", "http",
     "https://mcp.zapier.com/api/mcp/s/${khoa_trong_dia_chi}/mcp", {"khoa_trong_dia_chi": "ZjU4YTk1MzctNGQ3NC00"}),
    ("npx -y @modelcontextprotocol/server-filesystem D:\\Anh", "filesystem", "stdio",
     "npx -y @modelcontextprotocol/server-filesystem D:\\Anh", {}),
    ('KEY=abc npx -y "@hang/mcp-kho" --api-key s3cret --port 80', "kho", "stdio", "npx -y @hang/mcp-kho --api-key ${api_key} --port 80",
     {"KEY": "abc", "api_key": "s3cret"}),
    ("uvx mcp-server-postgres postgresql://u:p@localhost/db", "postgres", "stdio", "uvx mcp-server-postgres ${chuoi_ket_noi}",
     {"chuoi_ket_noi": "postgresql://u:p@localhost/db"}),
    ('{"mcpServers": {"github": {"command": "npx", "args": ["-y", "gh-mcp"], "env": {"GH_TOKEN": "<your-token>"}}}}', "github", "stdio",
     "npx -y gh-mcp", {"GH_TOKEN": "<your-token>"}),
    ('```json\n"notion": {"url": "https://mcp.notion.com/mcp", "headers": {"Authorization": "Bearer x"},},\n```', "notion", "http",
     "https://mcp.notion.com/mcp", {"Authorization": "Bearer x"}),
    ('{"servers": {"a": {"type": "sse", "serverUrl": "https://a.vn/stream"}}}', "a", "sse", "https://a.vn/stream", {}),
    ('claude mcp add --transport http stripe https://mcp.stripe.com --header "Authorization: Bearer k"', "stripe", "http",
     "https://mcp.stripe.com", {"Authorization": "Bearer k"}),
    (f'"{sys.executable}" -m mcp_server_kho --port 80', "kho", "stdio", f"{sys.executable} -m mcp_server_kho --port 80", {}),
    ("docker run -i --rm -e GH_TOKEN ghcr.io/github/github-mcp-server", "github", "stdio", "docker run -i --rm -e GH_TOKEN ghcr.io/github/github-mcp-server", {}),
    ("claude mcp add airtable -e AIRTABLE_API_KEY=k1 -- npx -y airtable-mcp-server", "airtable", "stdio", "npx -y airtable-mcp-server",
     {"AIRTABLE_API_KEY": "k1"}),
]


@pytest.mark.parametrize("dan,ten,truyen,dia_chi,bi_mat", DAN, ids=[d[1] + "-" + d[2] for d in DAN])
def test_hieu_doan_dan_vao(dan, ten, truyen, dia_chi, bi_mat):
    m, = ket_noi.hieu(dan)
    assert (m["ten"], m["truyen"], m["bi_mat"]) == (ten, truyen, bi_mat)
    assert (m.get("url") or " ".join([m["command"], *m["args"]])) == dia_chi


@pytest.mark.parametrize("dan", ["", "nối gmail cho tôi", '{"mcpServers": {', '{"a": 1}', "claude mcp add x"])
def test_dan_sai_thi_noi_ro_cach_dan(dan):
    with pytest.raises(Loi) as e:
        ket_noi.hieu(dan)
    assert e.value.cach_sua


def test_chu_thuong_khong_bi_coi_la_cau_lenh():
    for dan, co in (("xin chào", False), ("noi gmail giup toi", False), ("lenh-la --port 80", True)):
        with pytest.raises(Loi) as e:
            ket_noi.hieu(dan)
        assert ("không có lệnh" in e.value.loi) == co, dan


@pytest.mark.parametrize("ten,mo_ta,chi_doc,pha_huy,hoi", [
    ("deleteOrder", "", None, None, True), ("xoa_don", "", None, None, True), ("chuyen-tien", "", None, None, True),
    ("run", "Hoàn tiền cho khách", None, None, True), ("anything", "", None, True, True), ("create_payment", "Charge a card", None, None, True),
    ("display_payload", "Show the payload", None, None, False), ("get_refund_status", "Returns the refund", None, None, True),
    ("list_orders", "List orders, including ones with a refund", None, None, False), ("remove_noise", "", True, None, False),
    ("send_email", "Send an email", None, None, False)])
def test_cong_cu_nao_hoi_truoc(ten, mo_ta, chi_doc, pha_huy, hoi):
    assert quyen.nen_hoi_truoc(ten, mo_ta, chi_doc, pha_huy) is hoi


@pytest.mark.parametrize("lenh,hoi", [
    ("rm -rf D:/Anh", True), ("cd /d/Anh && rm *.jpg", True), ("rm -rf ~/Documents/x", True), ('powershell -c "Remove-Item C:\\Users\\a -Recurse"', True),
    ("rm ../../so.db", True), ("python -c \"import shutil; shutil.rmtree('D:/x')\"", True), ("rm -rf $HOME/x", True),
    ("rm nhap.txt", False), ("rm -rf D:/Zero/tep/cu && ls", False), ("rm -f /d/Zero/tep/a.txt", False), ("ls D:/Anh", False),
    ("rm -rf $TEMP/nhap", False), ("rm a.txt 2>/dev/null", False), ("echo form D:/x", False), ("rm -rf D:/Zero/tepkhac", True)])
def test_xoa_ngoai_thu_muc_lam_viec(lenh, hoi):
    assert bool(lenh_xoa.ngoai(lenh, Path("D:/Zero/tep"))) is hoi


def test_noi_bang_cau_lenh_dien_khoa_roi_dung(tam):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Quầy hàng": {"command": MAY[0], "args": [MAY[1], "--can-khoa"]}}}))
    assert (k["trang_thai"], k["can_khoa"]) == ("can_khoa", ["POS_API_KEY"])
    k = tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"POS_API_KEY": "sai-khoa-roi"})
    assert k["trang_thai"] == "loi" and "Invalid key •••" in k["loi"]
    k = tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"POS_API_KEY": "sk-that-778899"})
    assert k["trang_thai"] == "tot" and {c["ten"]: c["hoi_truoc"] for c in k["cong_cu"]} == {"doanh_thu": False, "xoa_don": True}

    cuoi = tam.hoi('goi mcp__quay-hang__doanh_thu {"ngay": "2026-12-21"}')
    assert "đã chạy mcp__quay-hang__doanh_thu" in cuoi["chu"] and "•••" in cuoi["chu"] and cuoi["buoc"][0]["nhan"] == "Quầy hàng: Doanh thu theo ngày"
    assert "CHƯA làm" in tam.hoi("goi mcp__quay-hang__xoa_don {}", bam=False)["chu"]

    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}/cong-cu/xoa_don", 400, hoi_truoc=False)  # xoá thì không công tắc nào bỏ hỏi được
    tam.goi("POST", f"/api/ket-noi/{k['ma']}/thu")
    assert "đã chạy" in tam.hoi("goi mcp__quay-hang__xoa_don {}", bam=True)["chu"]
    for tep in kho.goc.rglob("*"):
        assert not tep.is_file() or tep.parent.name == "phien-gia" or b"sk-that-778899" not in tep.read_bytes(), tep

    tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bat=False)
    assert "Quầy hàng" not in tam.hoi("loi dan")["chu"]
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")
    assert tam.goi("GET", "/api/ket-noi") == []


def test_dan_nhieu_may_chu_mot_lan_va_dan_lai_khong_de_ban_trung(tam):
    dan = json.dumps({"mcpServers": {"a": {"command": MAY[0], "args": [MAY[1]]}, "b": {"command": "khong-co-lenh-nay", "args": ["x"]}}})
    ds = tam.goi("POST", "/api/ket-noi", dan_vao=dan)
    assert [d["trang_thai"] for d in ds] == ["tot", "loi"] and "chưa có lệnh khong-co-lenh-nay" in ds[1]["loi"]
    tam.goi("POST", "/api/ket-noi", dan_vao=dan)
    assert len(tam.goi("GET", "/api/ket-noi")) == 2
    for d in ds:
        tam.goi("DELETE", f"/api/ket-noi/{d['ma']}")


def test_chi_chu_ngoi_o_may_moi_noi_duoc_bang_cau_lenh(tam, nhi, monkeypatch):
    """Câu lệnh chạy mã trên máy chạy Zero. Dán kiểu nào cũng vậy, địa chỉ thì ai cũng nối được."""
    lenh = f'"{MAY[0]}" "{MAY[1]}"'
    truoc = nhi.goi("GET", "/api/ket-noi")
    for dan in (lenh, json.dumps({"mcpServers": {"web": {"url": "http://127.0.0.1:9/mcp"}, "la": {"command": MAY[0], "args": [MAY[1]]}}}), f"claude mcp add la -- {lenh}"):
        assert "ngồi ở máy" in nhi.goi("POST", "/api/ket-noi", 403, dan_vao=dan)["loi"]
    assert nhi.goi("GET", "/api/ket-noi") == truoc
    k = nhi.goi("POST", "/api/ket-noi", dan_vao="http://127.0.0.1:9/mcp")
    nhi.goi("DELETE", f"/api/ket-noi/{k['ma']}")
    monkeypatch.setitem(duong.NGOAI, tam.http.base_url.netloc.decode(), ("mien", "https://zero.example"))  # Chủ đang vào từ xa
    assert tam.http.post("/api/ket-noi", json={"dan_vao": lenh}, headers={"X-Forwarded-For": "203.0.113.9"}).status_code == 403


def test_chi_dien_duoc_o_khoa_ung_dung_da_khai(tam):
    """Tên lạ như NODE_OPTIONS thành biến môi trường của câu lệnh, tức là chạy được mã trên máy."""
    assert "NODE_OPTIONS" in tam.goi("POST", "/api/ung-dung/kho/woocommerce", 400, khoa={"WP_API_USERNAME": "a", "NODE_OPTIONS": "--version"})["loi"]
    assert tam.goi("GET", "/api/ket-noi") == []
    k = tam.goi("POST", "/api/ket-noi", dan_vao=json.dumps({"mcpServers": {"Quầy hàng": {"command": MAY[0], "args": [MAY[1], "--can-khoa"]}}}))
    assert "PYTHONPATH" in tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", 400, bi_mat={"POS_API_KEY": "dung", "PYTHONPATH": "x"}, ten="Tên mới")["loi"]
    assert tam.goi("GET", "/api/ket-noi")[0]["ten"] == "Quầy hàng"  # từ chối thì không đổi gì
    assert tam.goi("PATCH", f"/api/ket-noi/{k['ma']}", bi_mat={"POS_API_KEY": "dung"})["trang_thai"] == "tot"
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_ung_dung_hong_luc_dang_hoi_thi_hien_mot_buoc_bao_loi(tam):
    """Claude giả báo hỏng mọi ứng dụng có chữ "hong" trong tên."""
    k = tam.goi("POST", "/api/ket-noi", dan_vao=f'"{MAY[1]}"', ten="Quầy hỏng")
    assert k["ten"] == "Quầy hỏng" and k["trang_thai"] == "tot"
    buoc = tam.hoi("doanh thu hôm nay")["buoc"]
    assert [(b["nhan"], b["trang_thai"]) for b in buoc] == [("Không nối được ứng dụng Quầy hỏng", "loi")]
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_dia_chi_khong_ai_nghe_thi_bao_bang_tieng_viet(tam):
    k = tam.goi("POST", "/api/ket-noi", dan_vao="http://127.0.0.1:9/mcp")
    assert (k["trang_thai"], k["loi"]) == ("loi", "Không nối được tới 127.0.0.1:9.") and "đang chạy" in k["cach_sua"]
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")


def test_dia_chi_khong_phai_mcp_thi_noi_dung_ly_do(tam, dia_chi):
    k = tam.goi("POST", "/api/ket-noi", dan_vao=dia_chi + "/khong-co")
    assert k["trang_thai"] == "loi" and "404" in k["loi"] and "/mcp" in k["cach_sua"]
    tam.goi("DELETE", f"/api/ket-noi/{k['ma']}")
