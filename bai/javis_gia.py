"""Dựng một bộ não Javis giả, giống bản thật ở cách xếp thư mục và ở những chỗ xấu: tệp hỏng, thiếu đầu tệp, tên có dấu, tệp OneDrive chưa tải, bản chép thừa.
Biết cách xếp bằng cách đọc code của Javis, không đọc bộ não nào của người dùng. Chạy thẳng: uv run python bai/javis_gia.py <thư mục mới> [số tệp thêm]."""
import ctypes
import json
import os
import sys
import time
from pathlib import Path

TOKEN = "1234567890:AAFabcdefghijklmnopqrstuvwxyz0123456"
TEP = {
    "Javis/index.md": "# Mục lục tự sinh\n", "Javis/brain.json": '{"label": "Cửa hàng"}', "Javis/loop-log/don-email.md": "log\n", "Javis/kanban.json": "{}",
    "CLAUDE.md": "Bạn là Javis, trợ lý của shop.\n",
    "memory/MEMORY.md": "# Trí nhớ\n- [Xưởng Đại Cát](facts/xuong-dai-cat.md) - nơi may áo thun\n- [Bỏ kênh Shopee](facts/bo-shopee.md) - quyết định tháng 9\n",
    "memory/muc-luc-khach.md": "---\ntype: index\n---\n- [Khách Lan sỉ](facts/khách-lan.md) - mua áo thun\n",
    "memory/facts/xuong-dai-cat.md": "---\ntype: business\ncreated: 2026-03-02\nupdated: 2026-11-20\n---\n# Xưởng Đại Cát\nMay áo thun cho shop, giao vải thứ Năm, trả sau 15 ngày.\n",
    "memory/facts/bo-shopee.md": "---\ntype: decision\ncreated: 2026-09-01\n---\nBỏ kênh Shopee từ tháng 9.\n\n**Vì sao:** phí sàn 18%.\n**Áp dụng:** không gợi ý đăng bán ở Shopee.\n",
    "memory/facts/khách-lan.md": "---\r\ntype: 'user'\r\ncreated: 2026-10-05\r\n---\r\nChị Lan ở Gò Vấp mua sỉ mỗi tháng 40 áo.\r\n",
    "memory/facts/thich-ngan.md": "Thích báo cáo ngắn, có số.\n",  # thiếu đầu tệp
    "memory/facts/dau-hong.md": "---\ntype: preference\ncreated: hôm qua\nKhông uống cà phê sau 15 giờ.\n",  # đầu tệp không đóng
    "memory/facts/trong.md": "---\ntype: business\n---\n",
    "memory/facts/cu-roi.md": "---\ntype: business\nsuperseded_by: xuong-dai-cat\n---\nXưởng giao vải thứ Hai.\n",
    "memory/facts/bot.md": f"---\ntype: business\n---\nBot báo đơn dùng {TOKEN}\n",
    "memory/facts/dai.md": "---\ntype: business\ncreated: 2026-12-01\n---\n# Quy trình trả hàng\n" + "Khách trả hàng trong 7 ngày thì kho kiểm tem, chụp ảnh rồi mới hoàn tiền. " * 12 + "\nMã phiếu trả hàng bắt đầu bằng TH.\n",
    "memory/agents/viet-bai/MEMORY.md": "# Viết bài\n\n## Luật chủ dặn\n- Không dùng chữ 'siêu phẩm'\n\n## Bài học (tự học)\n- [2026-11-02] Bài dưới 80 chữ được chia sẻ nhiều hơn\n",
    "memory/agents/viet-bai/runs/2026-11-02.md": "log chạy\n",
    "memory/conversations/2026-12-10.md": "\n## 09:15\n**Bạn:** Áo thun còn bao nhiêu?\n\n**Javis:** Còn 42 cái ở kho Gò Vấp.\n\nChi tiết theo cỡ: M 20, L 22.\n\n## 10:02\n**Bạn:** Đặt thêm 60 cái\n\n**Javis:** Đã ghi vào sổ đặt hàng.\n",
    "memory/conversations/2026-12-11.md": "không theo khuôn nào cả\n",
    "agents/viet-bai.md": "---\ntype: agent\nname: Viết bài\nslug: viet-bai\nrole: Viết bài Facebook cho shop\ntags: [nội dung]\nskills:\n  - gia-si\n---\nBạn viết bài ngắn, có giá.\n",
    "workflows/dang-bai.md": "---\ntype: workflow\nname: Đăng bài hằng tuần\nsteps:\n  - agent: viet-bai\n    task: viết 3 bài\n---\n",
    "skills/gia-si/SKILL.md": "---\nname: Tính giá sỉ\ndescription: >-\n  Tính giá sỉ từ giá vốn khi khách hỏi mua\n  từ 20 cái trở lên.\ngroup: bán hàng\n---\n1. Lấy giá vốn.\n2. Nhân 1,25.\n3. Làm tròn lên 5.000 đồng.\n",
    "skills/bao-ton/SKILL.md": "---\nname: Báo tồn\ndescription: Báo hàng tồn mỗi sáng\n---\nGọi javis_task rồi đọc `mau.csv`.\n", "skills/bao-ton/mau.csv": "mã,tồn\nA1,3\n",
    "skills/thieu/ghi.md": "không có SKILL.md\n", "skills/notes/SKILL.md": "---\nname: Notes\n---\ncó sẵn\n",
    ".claude/skills/gia-si/SKILL.md": "bản chép cho Claude Code\n", ".mcp.json": '{"token": "x"}', ".obsidian/app.json": "{}",
    "Javis/loops/don-email.md": "---\ntype: loop\nname: Dọn email\nenabled: true\nmode: full\ninterval_min: 90\n---\nĐọc email mới, tóm tắt đơn hàng.\n",
    "Javis/loops/hong.md": "---\nname: Hỏng\n---\n",
    "Javis/learned/agents/viet-bai.json": json.dumps({"version": 1, "lessons": [{"text": "Bài có ảnh người thật bán tốt hơn", "status": "active", "created_at": "2026-11-20T08:00:00"}, {"text": "Đã bỏ", "status": "revoked"}]}),
    "Javis/learned/agents/viet-bai.private.json": '{"judge_cases": [{"text": "tin của khách"}]}',
    "Javis/plugins/tinh-thue/plugin.json": "{}", "Javis/plugins/tinh-thue/plugin.py": "x = 1\n",
    "07 - Wiki/Chất vải cotton.md": "---\ntype: wiki\n---\nCotton 2 chiều co 3 phần trăm sau lần giặt đầu. Xem [[Bảng cỡ áo]].\n", "07 - Wiki/Bảng cỡ áo.md": "M: 50 tới 58 kg. L: 59 tới 66 kg.\n",
    "01 - Daily Log/2026-12-10.md": "Hôm nay nhập 40 áo.\n", "05 - Attachments/bang gia.csv": "mã,giá\nA1,120000\n", "05 - Attachments/desktop.ini": "x",
    "06 - Sources/bao-gia.md": "Báo giá vải tháng 12.\n", "Mật khẩu wifi.txt": "abc", "ghi nhanh.md": "mật khẩu wifi: quangoc2026\n", "khoa/may-chu.pem": "x",
}


def _nhac(ma: str, text: str, **them) -> dict:
    return {"id": ma, "text": text, "mode": "task", "due_at": 0, "chat_id": "", "repeat_min": 0, "cron": "", "script": "", "label": "", "status": "pending", **them}


def dung(goc: Path, nhieu: int = 0) -> Path:
    mai = time.time() + 86400
    tep = {**TEP, "Javis/reminders.json": json.dumps({"reminders": [
        _nhac("r_1", "Báo doanh thu hôm qua", cron="0 7 * * 1-5", label="Báo sáng"), _nhac("r_2", "Trả tiền xưởng", mode="notify", cron="30 8 5 * *"),
        _nhac("r_3", "Xem tồn kho", cron="0 8,17 * * *", status="paused"), _nhac("r_4", "Gọi chị Lan", mode="notify", due_at=mai), _nhac("r_5", "Đã qua", due_at=1000),
        _nhac("r_6", "Đã xong", status="done", due_at=mai), _nhac("r_7", "", mode="script", script="a.py", label="Chạy script", cron="@daily")]}, ensure_ascii=False)}
    for i in range(nhieu):
        tep[f"06 - Sources/Kho cũ/{i // 100:02}/Ghi chú số {i}.md"] = f"Ghi chú cũ thứ {i} về đơn hàng.\n" * 8
    for ten, chu in tep.items():
        p = goc / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(chu.encode())
    os.utime(goc / "memory/facts/thich-ngan.md", (1_760_000_000,) * 2)
    for ten in ("07 - Wiki/Trên mây.md", "memory/facts/trên-mây.md", "memory/agents/cham-khach/MEMORY.md"):
        (goc / ten).parent.mkdir(exist_ok=True)
        (goc / ten).write_bytes("nằm trên OneDrive".encode())
        ctypes.windll.kernel32.SetFileAttributesW(str(goc / ten), 0x1000)
    return goc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(dung(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0))
