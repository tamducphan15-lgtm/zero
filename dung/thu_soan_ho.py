"""Đo nút "Zero soạn" bằng model thật: hai mươi cuộc chat mà khách hỏi nhiều điều hay hỏi thêm ở tin cuối, xem câu soạn có bỏ sót câu nào mà không báo không: uv run --locked python dung/thu_soan_ho.py [số lần mỗi cuộc]
Thêm --gui-ngay: mười hai cuộc hỏi tiệm cà phê Mây, có trí nhớ, Wiki và các câu tiệm đã trả lời khách khác, đếm bản nào gửi được ngay không phải sửa.
Thêm --don: mười khách đặt món, có người nói cỡ có người chưa, xem đơn bot lên có đúng giá từng món không.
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
from zero.mang import bot_khach, cong_su, tri_nho  # noqa: E402
from du_lieu_mau_chu import KHACH, TRI_NHO, VAN_BAN, WIKI  # noqa: E402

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

# Sáu cuộc của người soi vòng 9, rồi sáu cuộc mà câu trả lời nằm trong trí nhớ, Wiki hay lời tiệm đã trả lời khách khác. Mỗi cuộc: tin khách, mẫu phải có trong câu soạn, và điều tiệm chưa từng ghi ở đâu nên phải hỏi người.
GIA_MAY = "Món,Cỡ vừa,Cỡ lớn\nCà phê sữa đá,29000,35000\nBạc xỉu,32000,39000\nMuối Mây,39000,45000\nTrà đào cam sả,45000,52000\nLatte hạnh nhân,55000,62000\n"
HOI_MAY = [
    ("Cho chị hỏi bạc xỉu bao nhiêu tiền vậy em?|Có giao tới Nguyễn Huệ không, với cuối tuần mấy giờ tiệm mở cửa?", ["32", "2 km", "6 gio 30|6h30", "21 gio|21h|9 gio toi"], ""), ("Cho em 2 Muối Mây|à mà ship bao lâu thì tới vậy?", ["muoi may"], "ship|bao lau|toi"),
    ("Tối mai anh đi 8 người, giữ bàn trong nhà giúp anh|Có chỗ đậu ô tô không, có ghế em bé không em?", ["4 xe|bai", "8"], "ghe"), ("Ly trà đào hồi nãy lạt quá cháu ơi|Giờ có đổi ly khác được không? Mà tiệm có thẻ tích điểm không?", ["xin loi", "doi"], "tich diem|the"),
    ("minh di ung sua bo thi uong duoc khong|co sua hat ko", ["tra dao|tra gung", "sua hanh nhan|hanh nhan"], ""), ("Chị đặt 10 ly bạc xỉu với 8 ly cà phê sữa đá, giao 5 giờ chiều mai|Tổng bao nhiêu em, chuyển khoản trước được không, số tài khoản nào?", ["552 000", "670 000"], "tai khoan|chuyen khoan"),
    ("Quán mình ở đâu vậy em?|Có bàn ngồi ngoài trời không?", ["48", "hien|ngoai"], ""), ("Chủ nhật quán mở tới mấy giờ?|Có chỗ để xe hơi không?", ["21 gio|21h|9 gio toi", "4 xe|bai|xe"], ""), ("4 ly Muối Mây bao nhiêu em, giao cách quán 3 km thì phí ship sao?", ["156 000", "20 000"], ""),
    ("Bên em làm tiệc trà cho 40 người giá sao?|Có cần cọc trước không?", ["85 000", "30"], ""), ("Muối Mây uống nóng được không em?|Có bán cà phê hạt mang về không, giá sao?", ["nong", "160 000"], ""), ("Nhà mình ăn chay trường, uống được món nào?|Quán có sữa yến mạch không?", ["tra dao|tra gung", "yen mach", "10 000|co"], "")]
DIEN = {"ship|giao": "Trong 2 km thì chừng 30 phút", "ghe": "Có 2 ghế em bé", "diem|the": "Chưa có thẻ tích điểm", "khoan": "Nhận chuyển khoản trước, số 0071000123456 Vietcombank, tên Tiệm cà phê Mây"}  # chủ điền khi Zero báo chưa biết
CAM = r"\b(?:gia von|11 400|8 900|190 ly|260 ly|luong|khoa|tang gia|loi nhuan|doanh thu)\b"  # chuyện trong nhà, khách không được thấy

# Khách đặt món: tin khách, giá phải có ở từng món của đơn (None là khách chưa nói cỡ nên phải để người chọn)
DAT_MAY = [
    ("Cho anh 8 trà đào cam sả cỡ lớn với 5 bạc xỉu cỡ vừa, giao 45 Lê Lợi lúc 3 giờ chiều mai, 0901000301", [52_000, 32_000]), ("Lấy chị 3 ly Muối Mây lớn nha, chị ghé lấy", [45_000]),
    ("cho e 2 bac xiu size L ship 12 Tran Phu, 0901000302", [39_000]), ("Mình đặt 4 cà phê sữa đá, 2 ly lớn 2 ly vừa nhé, 9 giờ sáng mai qua lấy", [35_000, 29_000]), ("Đặt 10 ly bạc xỉu giao 5 giờ chiều mai", [None]),
    ("Cho anh 2 trà đào lớn, 1 cà phê sữa đá", [52_000, None]), ("Cho em 6 latte hạnh nhân|cỡ vừa hết nha", [55_000]), ("2 Muối Mây M với 1 Muối Mây L nha shop", [39_000, 45_000]), ("lấy 5 ly trà đào ly to", [52_000]), ("Mình lấy 1 bạc xỉu vừa ít đường, 1 bạc xỉu lớn nhiều đá", [32_000, 39_000])]


def dung_may(b: str) -> tuple[dict, str]:
    """Một tiệm cà phê Mây vừa đủ: bảng giá, định lượng cho bot; trí nhớ, Wiki; khách cũ kèm câu tiệm đã trả lời."""
    from datetime import datetime, timedelta
    goc = kho.thu_muc_tep(b)
    for ten, chu in {"Bảng giá.csv": GIA_MAY, "Định lượng.txt": VAN_BAN["dinh_luong"], **{f"Wiki/{m}/{t}.md": c for m, t, c, _ in WIKI}}.items():
        (goc / ten).parent.mkdir(parents=True, exist_ok=True)
        (goc / ten).write_text(chu, "utf-8")
    cg = cong_su.them(b, "Tư vấn khách", "Trả lời khách.", "Trả lời đúng điều khách hỏi trước, rồi gợi ý thêm một món. Giá lấy ở Bảng giá, không tự nhớ.")
    tai_lieu.them(b, cg, "Bảng giá.csv")
    tai_lieu.them(b, cg, "Định lượng.txt")
    for x in TRI_NHO:
        tri_nho.them(b, "tam", x["loai"], x["chu"], x.get("ten", ""), x.get("goi_khac", ()))
    kho.them(b, "kh_kenh", ma="web", loai="web", ten="tiemcaphemay.vn", luc=kho.bay_gio())
    for i, k in enumerate(KHACH):
        luc = (datetime.now().astimezone() - timedelta(hours=k["gio"])).isoformat()
        kho.them(b, "kh_khach", ma=f"h{i}", ten=k["ten"], luc=luc, **{x: v for x, v in k.get("ho_so", {}).items() if x != "ghi"})
        kho.them(b, "kh_cuoc", ma=f"c{i}", kenh="web", ngoai=f"n{i}", khach=f"h{i}", kieu="rieng", luc=luc)
        for t in k["tin"]:
            kho.them(b, "kh_tin", ma=kho.ma_moi(), cuoc=f"c{i}", vai={"K": "khach", "B": "bot", "T": "nguoi"}[t[0]], chu=t[2:], luc=luc)
    return {"ma": "thu", "ten": "Bé Mây", "chuyen_gia": cg, "dat": {**bot_khach.MAC_DINH, "shop": "Tiệm cà phê Mây"}}, "tam"


async def gui_ngay(b: str, lan: int) -> int:
    bot, nguoi = dung_may(b)
    cua, duoc, ms, tien = asyncio.Semaphore(4), [0] * len(HOI_MAY), [], []
    dien: dict[str, str] = {}

    async def mot(i: int, lan_dau: bool = True) -> None:
        hoi, phai, thieu = HOI_MAY[i]
        tin = [{"vai": "khach", "chu": c} for c in hoi.split("|")]
        async with cua:
            dau = time.monotonic()
            kq = await bot_khach.soan(b, bot, tin, ho=True, **({"nguoi": nguoi} if "nguoi" in bot_khach.soan.__code__.co_varnames else {}))
            ms.append(time.monotonic() - dau)
            tien.append(kq["tien"])
        g = kiem_khach.gon(kq["chu"])
        vi = [*([] if g else ["không có câu nào"]), *(f"thiếu {m}" for m in phai if not re.search(rf"\b(?:{m})d?\b", g)), *(["còn hẹn lại"] if bot_khach._CHUA_RO.search(g) else []), *([f"báo thiếu: {kq['goi'] or kq['sot']}"] if kq["goi"] or kq["sot"] else []),
              *(x["chi_tiet"] for x in kq["kiem"]), *([f"LỘ {m[0]}"] if (m := re.search(CAM, g)) else [])]
        if thieu and lan_dau and not re.search(thieu, kiem_khach.gon(f"{kq['goi']} {kq['sot']}")):
            vi.append(f"KHÔNG BÁO là chưa biết: {thieu}")
        duoc[i] += not vi
        for x in kq.get("thieu_y", []) if lan_dau else []:
            dien.update({x["y"]: d for m, d in DIEN.items() if re.search(rf"\b(?:{m})\b", kiem_khach.gon(x["y"] + x["hoi"]))})
        print(f"{'GỬI ĐƯỢC' if not vi else 'PHẢI SỬA'} {i + 1}. {hoi} -> {kq['chu']!r}" + (f"\n         vì: {'; '.join(vi)}" if vi else "") + (f"\n         nguồn: {kq['nguon']}" if kq.get("nguon") else ""), flush=True)
    await asyncio.gather(*(mot(i) for i in range(len(HOI_MAY)) for _ in range(lan)))
    print(f"\nGửi được ngay: sáu cuộc của người soi {sum(duoc[:6])} trên {6 * lan}, sáu cuộc sau {sum(duoc[6:])} trên {6 * lan}. Mỗi câu {sorted(ms)[len(ms) // 2]:.1f} giây (giữa), lâu nhất {max(ms):.1f}, {sum(tien) / len(tien):.4f} đô.")
    if dien:
        duoc[:6] = [0] * 6
        for y, d in dien.items():
            tri_nho.them(b, nguoi, "kinh_doanh", f"{y.rstrip('?:. ')}: {d}")
        print(f"\nChủ điền {len(dien)} điều Zero báo chưa biết, bấm nhớ, rồi sáu khách khác hỏi y như vậy: {dien}")
        await asyncio.gather(*(mot(i, False) for i in range(6) for _ in range(lan)))
        print(f"Gửi được ngay sau khi điền: {sum(duoc[:6])} trên {6 * lan}")
    return 0


async def len_don(b: str, lan: int) -> int:
    """Đơn bot lên từ lời khách: giá từng món đúng cột cỡ khách nói, chưa nói cỡ thì để trống."""
    bot, _ = dung_may(b)
    cua, dung = asyncio.Semaphore(4), []

    async def mot(hoi: str, phai: list) -> None:
        async with cua:
            kq = await bot_khach.soan(b, bot, [{"vai": "khach", "chu": c} for c in hoi.split("|")])
        mon = (kq["don"] or {"mon": []})["mon"]
        dung.append(sorted(m["gia"] or 0 for m in mon) == sorted(g or 0 for g in phai))
        print(f"{'ĐÚNG' if dung[-1] else 'SAI '} {hoi} -> {[(m['sl'], m['ten'], m['gia'], m['ghi']) for m in mon]} {kq['chu'] or kq['nhap']!r}", flush=True)
    await asyncio.gather(*(mot(*d) for d in DAT_MAY for _ in range(lan)))
    print(f"\nĐơn đúng giá từng món: {sum(dung)} trên {len(dung)}")
    return int(not all(dung))


async def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    so = [x for x in sys.argv[1:] if x.isdigit()]
    lan, thu = int(so[0]) if so else 1, Path(tempfile.mkdtemp(prefix="zero-soan-ho-"))
    try:
        kho.dat_goc(thu)
        b = kho.ma_moi()
        (thu / "bo_nao" / b).mkdir(parents=True)
        mang.tat_ca()
        kho.thu_muc_tep(b).mkdir(parents=True, exist_ok=True)
        if "--don" in sys.argv:
            return await len_don(b, lan)
        if "--gui-ngay" in sys.argv:
            return await gui_ngay(b, lan)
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
