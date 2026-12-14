"""Bước 6, phần thêm: khi chính cái móc im lặng thoát 0, dontAsk còn cho lệnh Bash chỉ đọc chạy không? Và có --restricted thì sao?"""
from buoc05 import *
for i in range(5):
    l = Luot("b5d", None)
    lam = l.thu_muc / "lam"
    dung_moi(lam)
    d = goi("Bash", command="cat doc-moi.txt", description="d")
    l.kich_ban = kich_ban_lan_luot([d])
    p = PhienClaude(l, cong_cu="default", co=["--permission-mode", "dontAsk"], cai_dat=cai_dat(), bien={"ZERO_MOC": "rong0"})
    p.noi("Làm")
    p.dong()
    print(i + 1, "cat chạy:", MAT in chu_cua(ket_qua_cong_cu(l.yeu_cau)[d["id"]]))
