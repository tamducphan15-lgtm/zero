"""Thử thật giọng nói với Claude thật, qua trang web bằng mic giả của Chrome, rồi một tin thoại Telegram giả. Không bật mic, không phát tiếng, không gọi Telegram thật.

    uv run python bai/telegram_gia.py 0                                              (in ra địa chỉ và token, để chạy)
    set ZERO_TELEGRAM=<địa chỉ đó> rồi: uv run python -m zero --goc <thư mục mới> --cong <cổng> --khong-mo
    uv run python dung/thu_giong_noi.py <cổng> <thư mục đó> <địa chỉ Telegram giả> <token>

In ra từng mốc của cuộc gọi, số giây từ lúc ngừng nói tới tiếng đầu tiên, và tin Telegram tới lúc nào. Chừng ba phút, lần đầu tải thêm 60 và 129 MB."""
import asyncio
import io
import json
import secrets
import sys
import time
from pathlib import Path

import httpx
import numpy as np
import soundfile as sf
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent.parent))
from zero import kho, may_tieng  # noqa: E402

U, GOC, TG, TOKEN = f"http://127.0.0.1:{sys.argv[1]}", Path(sys.argv[2]), sys.argv[3], sys.argv[4]
CAU = [("Chào Zero, hôm nay là thứ mấy vậy?", 14), ("Kể cho anh nghe một câu chuyện ngắn về con mèo đi lạc.", 9), ("Dừng lại đã, anh hỏi cái khác. Hai mươi nhân ba bằng mấy?", 14),
       ("Mở giúp anh tệp doanh thu tháng mười hai rồi cho biết tổng cộng là bao nhiêu.", 32)]
GHI = """(() => { const g = window.__ghi = [], them = (k, x) => g.push([performance.now(), k, String(x).slice(0, 140)]);
const gum = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices); navigator.mediaDevices.getUserMedia = async (c) => { const s = await gum(c); them('mic', ''); return s; };
for (const [ham, ten] of [['start', 'phát'], ['stop', 'im']]) { const cu = AudioBufferSourceNode.prototype[ham]; AudioBufferSourceNode.prototype[ham] = function (...a) { them(ten, ''); return cu.apply(this, a); }; }
const W = window.WebSocket; window.WebSocket = class extends W { constructor(...a) { super(...a); this.addEventListener('message', (e) => { if (typeof e.data !== 'string') return; const m = JSON.parse(e.data); if (m.kieu !== 'tam') them(m.kieu, m.chu || m.loi || ''); }); } };
})()"""


async def tieng() -> list:
    """Tệp mic: từng câu nói, giữa hai câu là khoảng im. Trả về [câu, bắt đầu nói, ngừng nói]."""
    kho.goc = GOC
    mau, moc = [np.zeros(96000, "float32")], []
    for cau, im in CAU:
        a, n = sf.read(io.BytesIO(await may_tieng.doc(cau, "may_nam")), dtype="float32", always_2d=True)
        a = np.interp(np.arange(int(len(a) * 48000 / n)) * n / 48000, np.arange(len(a)), a.mean(axis=1)).astype("float32")
        to, bat = np.where(np.abs(a) > 0.02)[0], sum(map(len, mau)) / 48000
        moc.append((cau, bat + to[0] / 48000, bat + to[-1] / 48000))
        mau += [a, np.zeros(im * 48000, "float32")]
    het = np.concatenate(mau)
    sf.write(GOC / "mic.wav", het, 48000, subtype="PCM_16")
    dau, cuoi = int(moc[-1][1] * 48000) - 9600, int(moc[-1][2] * 48000) + 9600
    with sf.SoundFile(GOC / "hoi.ogg", "w", 48000, 1, format="OGG", subtype="OPUS") as f:
        for i in range(dau, cuoi, 48000):
            f.write(het[i:min(cuoi, i + 48000)])
    return moc


async def goi(mk: str, moc: list) -> None:
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome", args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", f"--use-file-for-fake-audio-capture={(GOC / 'mic.wav').as_posix()}%noloop",
                                                            "--mute-audio", "--autoplay-policy=no-user-gesture-required"])
        x = await b.new_context(permissions=["microphone"])
        await x.request.post(U + "/api/dang-nhap", data={"ten": "Tâm", "mat_khau": mk})
        t = await x.new_page()
        await t.add_init_script(GHI)
        await t.goto(U + "/#/")
        await t.click("[aria-label='Gọi thoại với Zero']")
        await t.wait_for_timeout((moc[-1][2] + CAU[-1][1]) * 1000)
        ghi, tin = await t.evaluate("window.__ghi"), await t.evaluate("[...document.querySelectorAll('.tin')].map((x) => x.innerText.split('\\n')[0])")
        await b.close()
    mic = next(a for a, k, _ in ghi if k == "mic")
    ghi = [((a - mic) / 1000, k, v) for a, k, v in ghi]
    for luc, k, v in ghi:
        print(f"{luc:7.2f} {k:5} {v}")
    for cau, bat, het in moc:
        dau = next((g[0] for g in ghi if g[1] == "phát" and g[0] > het), None)
        print(f"ngừng nói -> tiếng đầu tiên: {f'{dau - het:.1f} giây' if dau else 'KHÔNG CÓ'} | {cau}")
    im = next((g[0] for g in ghi if g[1] == "im" and g[0] > moc[2][1]), None)
    print(f"chen ngang -> loa im: {f'{im - moc[2][1]:.1f} giây' if im else 'KHÔNG CÓ'}\n" + "\n".join(tin))


def tin_thoai(h: httpx.Client) -> None:
    g = lambda viec, **k: httpx.post(f"{TG}/gia/{viec}", json={"token": TOKEN, **k}, timeout=30).json()
    h.post("/api/telegram", json={"token": TOKEN}).raise_for_status()
    g("nhan", ai=501, ten="Tâm", chu="/start " + h.post("/api/telegram/ma").json()["dia_chi"].split("start=")[1])
    time.sleep(2)
    truoc, dau = max(t["message_id"] for t in g("xem", ai=501)), time.time()
    g("nhan", ai=501, ten="Tâm", tep={"voice": ["", str(GOC / "hoi.ogg")]})
    while time.time() - dau < 90:
        moi = [t for t in g("xem", ai=501) if t["message_id"] > truoc and (not t["im"] or t.get("loai"))]
        for t in moi:
            print(f"Telegram {time.time() - dau:5.1f} giây: {t.get('loai', 'chữ')} {t['chu'][:300]!r}")
            truoc = t["message_id"]
        if any(t.get("loai") == "voice" for t in moi):
            return
        time.sleep(0.3)
    print("KHÔNG CÓ tin thoại trả lời")


h, mk = httpx.Client(base_url=U, timeout=120), GOC / "mat-khau-thu.txt"
if not mk.exists():
    mk.write_text(secrets.token_hex(8))
    h.post("/api/lan-dau", json={"ten": "Tâm", "mat_khau": mk.read_text(), "ten_bo_nao": "Thử"}).raise_for_status()
h.post("/api/dang-nhap", json={"ten": "Tâm", "mat_khau": mk.read_text()}).raise_for_status()
(GOC / "bo_nao" / h.get("/api/toi").json()["bo_nao"][0]["ma"] / "tep" / "doanh-thu-thang-12.csv").write_text(
    "Ngày,Doanh thu\n" + "".join(f"{i:02d}/12/2026,{1_200_000 + i * 35_000}\n" for i in range(1, 24)), "utf-8-sig")  # tổng 37.260.000
for goi_ in ("nghe", "doc"):
    h.post(f"/api/giong/tai/{goi_}")
    while (tt := h.get("/api/giong").json()["goi"][goi_])["dang_tai"]:
        time.sleep(1)
    print(goi_, json.dumps(tt, ensure_ascii=False))
h.patch("/api/giong", json={"moi": {"nghe": "may"}}).raise_for_status()
asyncio.run(goi(mk.read_text(), asyncio.run(tieng())))
tin_thoai(h)
