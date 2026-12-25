"""Đo nút "Zero soạn" bằng model thật: hai mươi cuộc chat mà khách hỏi nhiều điều hay hỏi thêm ở tin cuối, xem câu soạn có bỏ sót câu nào mà không báo không: uv run --locked python dung/thu_soan_ho.py [số lần mỗi cuộc]
Tự dựng một bộ não ở thư mục tạm, không gửi gì cho ai, xong thì xoá."""
import asyncio
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from zero import kho, kiem_khach, mang, tai_lieu  # noqa: E402
from zero.mang import bot_khach, cong_su  # noqa: E402

TIEM = """# Bảng giá
| Món | Cỡ vừa | Cỡ lớn |
|---|---|---|
| Cà phê sữa đá | 29.000đ | 35.000đ |
| Bạc xỉu | 32.000đ | 39.000đ |
| Muối Mây | 39.000đ | 45.000đ |
| Trà đào cam sả | 45.000đ | 52.000đ |

Giờ mở cửa: 6h30 đến 22h, cả tuần. Địa chỉ 45 Lê Lợi. Giao trong 2 km miễn phí, xa hơn 20.000đ.
Muối Mây: 25 ml cà phê, 20 ml sữa đặc, 40 ml kem béo, 1 g muối."""
DON = "- 25 Cà phê sữa đá, 29.000đ một cái\nGiờ giao: 9 giờ sáng mai\nGiao tới: Tầng 6, 21 Lê Lợi"
HOI_THEM = "K:Bên anh cần 25 ly cà phê sữa đá cho buổi họp sáng mai|B:Dạ 25 ly là 725.000đ ạ. Anh cho em xin địa chỉ và giờ giao nhé.|K:Tầng 6, 21 Lê Lợi. 9 giờ sáng mai giao giúp anh|"
# (cuộc chat, đơn đang mở, mỗi điều khách hỏi: mẫu chữ không dấu phải thấy ở câu trả lời, hay ở lời nhắc là chưa trả lời)
CUOC = [
    (HOI_THEM + "K:À mà có xuất hoá đơn được không em?", DON, ["hoa don"]), (HOI_THEM + "K:Có người mang lên tận tầng 6 không em?", DON, ["tan tang|mang len|len tan"]),
    (HOI_THEM + "K:Chuyển khoản được không?|K:Cho anh số tài khoản luôn", DON, ["chuyen khoan|tai khoan"]), (HOI_THEM + "K:Muối Mây là gì vậy em, có mặn không?", DON, ["muoi"]),
    (HOI_THEM + "K:À đường để riêng được không, có ống hút giấy không?", DON, ["duong", "ong hut"]), ("K:Quán mở mấy giờ?|K:Với lại có chỗ đậu xe hơi không?", "", ["6h30|6 gio 30|22", "xe"]),
    ("K:Muối Mây nhiêu z|K:có wifi hông shop", "", ["39", "wifi"]), ("K:Cho mình 2 bạc xỉu|K:Có bớt đường được không ạ?", "", ["duong"]), ("K:Trà đào cỡ lớn nhiêu|K:Giao qua quận bên phí sao|K:Trả thẻ được không", "", ["52", "20 000|phi", "the"]),
    ("K:Quán ở đâu vậy|K:Có phòng họp riêng không, giá sao?", "", ["le loi", "phong"]), ("K:Cho hỏi cà phê sữa đá với bạc xỉu giá sao, có loại không đường không?", "", ["29", "duong"]), ("K:Mai Chủ nhật có mở không em|K:Mang thú cưng vô được hông", "", ["mo|6h30", "thu cung|cho|meo"]),
    ("K:Đặt 10 ly Muối Mây chiều nay|K:Có tặng túi giữ nhiệt không vậy?", "", ["tui"]), ("K:Mình dị ứng sữa bò, uống được món nào?|K:Có sữa hạt không?", "", ["di ung|sua", "sua hat|hat"]), ("K:Chào shop|K:Cho hỏi có bán hạt cà phê không", "", ["hat"]),
    ("K:Bạc xỉu với Muối Mây khác nhau sao vậy em?|K:Món nào ít cà phê hơn?", "", ["muoi may", "it"]), ("K:Có giao trước 7h sáng không|K:Đơn tối thiểu bao nhiêu ly?", "", ["7h|7 gio|sang", "toi thieu"]),
    ("K:Hôm qua mình để quên cái dù ở quán|K:Shop có giữ giúp không ạ?", "", ["du"]), ("K:Bên em có nhận trang trí sinh nhật không|K:8 người thì ngồi bàn nào được", "", ["sinh nhat|trang tri", "8|ban"]), ("K:Thẻ tích điểm dùng sao shop|K:Còn trà đào thì cỡ vừa nhiêu", "", ["the|diem", "45"])]


async def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    lan, thu = int(sys.argv[1]) if len(sys.argv) > 1 else 1, Path(tempfile.mkdtemp(prefix="zero-soan-ho-"))
    try:
        kho.dat_goc(thu)
        b = kho.ma_moi()
        (thu / "bo_nao" / b).mkdir(parents=True)
        mang.tat_ca()
        kho.thu_muc_tep(b).mkdir(parents=True, exist_ok=True)
        (kho.thu_muc_tep(b) / "gia.md").write_text(TIEM, "utf-8")
        cg = cong_su.them(b, "Tư vấn", "Trả lời khách.", bot_khach.VAI_SAN)
        tai_lieu.them(b, cg, "gia.md")
        bot = {"ma": "thu", "ten": "Bé Mây", "chuyen_gia": cg, "dat": {**bot_khach.MAC_DINH, "shop": "Tiệm Mây"}}
        cua, sot, ms = asyncio.Semaphore(4), [], []

        async def mot(cuoc: str, don: str, hoi: list[str]) -> None:
            tin = [{"vai": "khach" if t[0] == "K" else "bot", "chu": t[2:]} for t in cuoc.split("|")]
            async with cua:
                dau = time.monotonic()
                kq = await bot_khach.soan(b, bot, tin, ho=True, don_mo=don)
                ms.append(time.monotonic() - dau)
            noi, nhac = (kiem_khach.gon(x) for x in (kq["chu"], f"{kq['goi']} {' '.join(kq.get('sot') or [])}"))
            thieu = [m for m in hoi if not re.search(rf"\b(?:{m})\b", f"{noi} | {nhac}")]
            sot.extend(thieu)
            print(("BỎ SÓT " if thieu else "ĐẠT    ") + f"{tin[-1]['chu']} -> {kq['chu']!r}" + (f" [nhắc: {kq['goi']} {kq.get('sot') or ''}]" if nhac.strip() else "") + (f" (kiểm: {'; '.join(x['chi_tiet'] for x in kq['kiem'])})" if kq["kiem"] else ""), flush=True)
        await asyncio.gather(*(mot(*c) for c in CUOC for _ in range(lan)))
        print(f"\nBỏ sót mà không báo: {len(sot)} trên {lan * sum(len(h) for _, _, h in CUOC)} điều khách hỏi. Mỗi câu soạn {sorted(ms)[len(ms) // 2]:.1f} giây (giữa), lâu nhất {max(ms):.1f}.")
        return int(bool(sot))
    finally:
        kho.dong()
        shutil.rmtree(thu, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
