"""Sổ của một bộ não: tệp jsonl chỉ thêm dòng. Mọi thứ khác suy ra từ đây.

Một việc ra ngoài đi qua: xin -> khong | chay -> tra | loi. Dừng ở `xin` là chưa ai bấm. Dừng ở `chay` là không rõ đã tới nơi chưa."""
import contextlib
import datetime as dt
import json
import threading
from pathlib import Path

from .chu import gon, khong_dau

LUC = "%Y-%m-%d %H:%M:%S"


class So:
    def __init__(self, tep: Path):
        self.tep, self.khoa = tep, threading.RLock()
        self._dong: list[dict] = []
        self._viec: dict[str, dict] = {}
        self._toi = 0  # đã đọc tới byte thứ mấy

    def ghi(self, buoc: str, **x) -> None:
        with self.khoa:
            self.tep.parent.mkdir(parents=True, exist_ok=True)
            with open(self.tep, "ab+") as f:
                if f.tell():
                    f.seek(-1, 2)
                    if f.read(1) != b"\n":  # dòng cụt vì tắt ngang: xuống dòng, kẻo dính vào dòng mới
                        f.write(b"\n")
                f.write((json.dumps({"luc": f"{dt.datetime.now():{LUC}}", "buoc": buoc, **x}, ensure_ascii=False) + "\n").encode())

    def _doc(self) -> None:
        """Đọc phần mới thêm từ lần trước. Sổ dài tới đâu thì mỗi lần cũng chỉ đọc vài dòng cuối."""
        co = self.tep.stat().st_size if self.tep.exists() else 0
        if co < self._toi:  # sổ vừa được thay bằng bản sao lưu
            self._dong, self._viec, self._toi = [], {}, 0
        if co == self._toi:
            return
        with open(self.tep, "rb") as f:
            f.seek(self._toi)
            moi = f.read()
        tron = moi[:moi.rfind(b"\n") + 1]
        self._toi += len(tron)
        for d in tron.decode("utf-8", "replace").splitlines():
            with contextlib.suppress(ValueError):
                x = json.loads(d)
                self._dong.append(x)
                self._vao_viec(x, len(self._dong) - 1)

    def _vao_viec(self, x: dict, thu: int) -> None:
        if x["buoc"] == "xin":
            self._viec[x["ma"]] = {**x, "o": "xin", "chu": "", "xin_thu": thu, "chay_thu": -1, "nguoi_bam": False}
        elif x["buoc"] in ("khong", "chay", "tra", "loi") and x["ma"] in self._viec:
            v = self._viec[x["ma"]]
            v |= {"o": x["buoc"], "chu": x.get("chu", ""), **{k: x[k] for k in ("vao", "bam", "nguoi_bam") if k in x}}
            if x["buoc"] == "chay":
                v["chay_thu"] = thu

    def dong(self) -> list[dict]:
        """Mọi dòng, cũ trước."""
        with self.khoa:
            self._doc()
            return list(self._dong)

    def viec(self) -> dict[str, dict]:
        """Các việc ra ngoài theo mã, cũ trước. Mỗi việc kèm `o`: bước cuối nó tới; `chu`: nguyên văn máy chủ trả lời; `xin_thu`, `chay_thu`: dòng thứ mấy trong sổ."""
        with self.khoa:
            self._doc()
            return {ma: dict(v) for ma, v in self._viec.items()}

    def ke_viec(self, tu: str = "") -> list[str]:
        """Mỗi việc một dòng chữ, cũ trước. Không đoán thay người đọc là thành công hay chưa."""
        ra, can = [], khong_dau(tu).split()
        for v in self.viec().values():
            kq = {"tra": f'máy chủ trả lời: "{gon(v["chu"], 260)}"', "loi": f'BÁO LỖI: "{gon(v["chu"], 260)}"', "khong": "CHƯA CHẠY, người dùng không đồng ý",
                  "xin": "CHƯA CHẠY, chưa ai bấm", "chay": "KHÔNG RÕ đã tới nơi chưa: đang chạy, hoặc máy tắt đúng lúc đó"}[v["o"]]
            d = f"{v['luc'][:16]} | {v['cong_cu'].split('__')[-1]} | " + "; ".join(f"{k}: {gon(y)}" for k, y in v["vao"].items() if y) + f" | {kq} | lúc đó người dùng nhờ: \"{gon(v['nho'], 200)}\""
            if all(t in khong_dau(d) for t in can):
                ra.append(d)
        return ra

    def ke_chuyen(self, tu: str = "") -> list[str]:
        """Các lần nhờ trước và câu trả lời, cũ trước."""
        ra, mo, can = [], {}, khong_dau(tu).split()
        for x in self.dong():
            if x["buoc"] == "nho":
                mo[x["phien"]] = [x["luc"][:16], x["chu"], "(lượt này chưa trả lời xong)"]
                ra.append(mo[x["phien"]])
            elif x["buoc"] == "het" and x["phien"] in mo:
                mo[x["phien"]][2] = x.get("chu") or "(không ghi được câu trả lời)"
        return [d for d in (f"{luc} | nhờ: \"{gon(nho, 400)}\" | trả lời: {gon(tra, 700)}" for luc, nho, tra in ra) if all(k in khong_dau(d) for k in can)]
