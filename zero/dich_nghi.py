"""Dòng nghĩ của Claude tới tay Zero là bản tóm, và máy tóm đó có lượt viết tiếng Anh dù model đã được dặn nghĩ bằng tiếng Việt. Lượt nào như vậy thì một phiên haiku giữ mở dịch từng đoạn."""
import asyncio
import json
import re
import subprocess

from . import dong_co, kho, nhat_ky, vet

MODEL, GOM, HAN = "haiku", 0.3, 12.0  # giây: đợi đoạn đang tới cho trọn; quá lâu chưa dịch xong thì thôi đoạn đó
TRAN = 900
DAN = """\
Bạn dịch dòng trạng thái của một ứng dụng trợ lý. Trong lúc làm, ứng dụng hiện cho người dùng biết trợ lý đang tới đâu; dòng đó có lúc ra tiếng Anh, bạn dịch sang tiếng Việt để người dùng đọc được. Mỗi tin là một dòng trạng thái trong thẻ <trang_thai>.
Dịch gọn thành đúng một câu tiếng Việt có dấu, tự nhiên, tối đa 20 chữ, bắt đầu bằng động từ, không có chủ ngữ. Giữ đúng con số, tên riêng. Không ngoặc kép, không gạch dài, không chen tiếng Anh (file là tệp).
Chỉ dịch ý về công việc. Ý về cách xưng hô, lời dặn, trí nhớ, tên công cụ, đếm số chữ thì bỏ; bỏ hết mà không còn gì thì trả về đúng hai chữ BO QUA.
Ví dụ: "I'm checking the cost of goods, 32% of 7,220,000 is 2,310,400" thành: Tính tiền nguyên liệu, 32% của 7.220.000 là 2.310.400"""
NHAC = "Dịch gọn dòng trạng thái trên thành một câu tiếng Việt, tối đa 20 chữ. Đừng làm thay việc nó nói tới."  # thiếu câu này thì gặp dòng nói về một bài viết, haiku viết luôn bài đó
LAC = re.compile(r"\bbạn\b|xin lỗi|^(?:mình|tôi) ", re.I)  # đang trả lời ai đó chứ không phải dịch


class NguoiDich:
    """Một phiên dịch cho một lượt, mở khi có đoạn tiếng Anh đầu tiên. `ke(chu)` nhận từng câu đã dịch."""

    def __init__(self, bo_nao: str, ke):
        self.bo_nao, self.ke, self.cho, self.co, self.viec = bo_nao, ke, "", asyncio.Event(), None
        self.lan = 0  # số lần phiên dịch hỏng trong lượt này

    def them(self, cau: str) -> None:
        self.cho = f"{self.cho} {cau}".strip()[-TRAN:]  # dịch không kịp thì đoạn mới đè đoạn cũ
        self.co.set()
        self.mo()

    def mo(self) -> None:
        """Mở sẵn lúc model bắt đầu nghĩ, vì mở một phiên mất hơn một giây. Chưa có đoạn nào thì chưa tốn gì."""
        self.viec = self.viec or asyncio.create_task(self._chay())

    def bo_cho(self) -> None:
        self.cho = ""

    def dong(self) -> None:
        if self.viec:
            self.viec.cancel()

    async def _chay(self) -> None:
        cay, p, so = None, None, {}
        try:
            p = await asyncio.create_subprocess_exec(
                *dong_co.lenh_claude(), "-p", "--model", MODEL, "--effort", "low", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--setting-sources", "", "--strict-mcp-config", "--tools", "",
                "--no-session-persistence", "--system-prompt", DAN, cwd=kho.goc, env=dong_co.bien_moi_truong(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                limit=2**24, creationflags=subprocess.CREATE_NO_WINDOW)
            cay = dong_co.CayTienTrinh(p.pid)
            while True:
                await self.co.wait()
                self.co.clear()
                while True:  # đoạn còn đang tới thì đợi cho trọn
                    truoc = self.cho
                    await asyncio.sleep(GOM)
                    if truoc == self.cho:
                        break
                if not truoc:
                    continue
                self.cho = ""
                p.stdin.write((json.dumps({"type": "user", "message": {"role": "user", "content": f"<trang_thai>{truoc}</trang_thai>\n{NHAC}"}}, ensure_ascii=False) + "\n").encode())
                await p.stdin.drain()
                ket = await asyncio.wait_for(self._doi(p), HAN)
                moi = vet.tu_ket(ket) if ket.get("usage") else {}
                so = {**{k: so.get(k, 0) + (moi.get(k) or 0) for k in ("token_vao", "token_dem", "token_ra")}, "tien": moi.get("tien_phien"), "model": MODEL}
                chu = " ".join(str(ket.get("result") or "").strip().strip('"').split())
                if chu and not ket.get("is_error") and "BO QUA" not in chu.upper() and len(chu) < 240 and not LAC.search(chu):
                    self.ke(chu)
        except (TimeoutError, OSError, ValueError, dong_co.Loi) as e:  # không dịch được thì dòng nghĩ im như trước, lượt vẫn chạy
            nhat_ky.log.info("Thôi dịch dòng nghĩ: %r", e)
            self.lan += 1
            if self.lan < 2:
                self.viec = None  # đoạn sau tới thì mở phiên khác
        finally:
            if p and p.returncode is None:
                cay.giet() if cay else p.kill()
            if so:
                dong_co._bao_so("chi_phi", "ghi_nen", self.bo_nao, "Dịch dòng nghĩ", "claude", so)

    async def _doi(self, p) -> dict:
        async for dong in p.stdout:
            d = json.loads(dong)
            if d.get("type") == "result":
                return d
        raise OSError("phiên dịch đóng sớm")
