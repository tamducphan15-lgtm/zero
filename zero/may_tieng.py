"""Máy nghe và máy đọc. Nghe trên máy bằng một model tiếng Việt nhỏ, tải về khi người dùng bật. Đọc bằng giọng của Microsoft (chữ gửi đi) hay bằng model trên máy.
Trình duyệt cũng nghe được, nhưng việc đó nằm ở trang web: tiếng nói không đi qua đây."""

import asyncio
import functools
import hashlib
import io
import shutil
import tarfile
import threading
import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import httpx

from . import doc_loi, goi_web, kho, nhat_ky
from .loi import Loi

NHIP = 16000  # mẫu tiếng mỗi giây mà máy nghe nhận
IM = 0.7  # giây im thì coi như nói xong câu
DOI_DOC, CHAM = 13.0, 2.0  # giây đợi giọng Microsoft cho một câu; quá CHAM giây thì giọng trên máy, nếu đã tải, đọc đua
_hong_toi = 0.0
_KHO = "https://github.com/k2-fsa/sherpa-onnx/releases/download"


@dataclass
class Goi:
    """Một bộ model tải về một lần. `tep`: [(địa chỉ, sha256)], tệp nén thì bung ra."""

    ten: str
    mb: int
    tep: list
    can: tuple  # tệp phải có đủ: thiếu một tệp là thư viện đọc model tắt ngang cả Zero, không ném lỗi
    da: int = 0  # số byte đã tải
    loi: str = ""
    viec: asyncio.Task | None = field(default=None, repr=False)

    @property
    def cho(self) -> Path:
        return kho.goc / "giong" / self.ten

    def co(self) -> bool:
        return all((self.cho / t).is_file() for t in self.can)

    def ra(self) -> dict:
        return {
            "mb": self.mb,
            "co": self.co(),
            "dang_tai": bool(self.viec and not self.viec.done()),
            "phan": min(99, self.da * 100 // (self.mb * 10**6)),
            "loi": self.loi,
        }


GOI = {
    "nghe": Goi(
        "nghe-1",
        60,
        [
            (
                f"{_KHO}/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2",
                "48d0fdc9b3515eb9b00c4dfec2883207ee5ebe5c95b1959e7afce87fc3391938",
            ),
            (f"{_KHO}/asr-models/silero_vad.int8.onnx", "c36d490aff5ab924ca6c7aeec4d8f6bd3d22db6fa17611b9c5b17eae58ac3a20"),
        ],
        (
            "encoder-epoch-12-avg-8.int8.onnx",
            "decoder-epoch-12-avg-8.onnx",
            "joiner-epoch-12-avg-8.int8.onnx",
            "tokens.txt",
            "silero_vad.int8.onnx",
        ),
    ),
    "doc": Goi(
        "doc-1",
        129,
        [
            (
                f"{_KHO}/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2",
                "82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427",
            )
        ],
        (
            "duration_predictor.int8.onnx",
            "text_encoder.int8.onnx",
            "vector_estimator.int8.onnx",
            "vocoder.int8.onnx",
            "tts.json",
            "unicode_indexer.bin",
            "voice.bin",
        ),
    ),
}
GIONG = [
    {"ma": "hoai_my", "ten": "Hoài My, nữ", "noi": "vi-VN-HoaiMyNeural"},
    {"ma": "nam_minh", "ten": "Nam Minh, nam", "noi": "vi-VN-NamMinhNeural"},
    {"ma": "may_nu", "ten": "Giọng nữ trên máy", "noi": 0},
    {"ma": "may_nam", "ten": "Giọng nam trên máy", "noi": 6},
]


# ---------- tải model ----------
def tai(ma: str) -> asyncio.Task:
    """Bắt đầu tải, đang tải thì thôi. Trả về việc đang tải để ai cần thì đợi."""
    g = GOI[ma]
    if not g.viec or g.viec.done():
        g.da, g.loi = 0, ""
        g.viec = asyncio.create_task(_tai(g))
    return g.viec


async def _tai(g: Goi) -> bool:
    if g.co():
        return True
    tam = g.cho.with_name(g.ten + "-dang-tai")
    shutil.rmtree(tam, ignore_errors=True)
    tam.mkdir(parents=True)
    try:
        async with goi_web.khach(follow_redirects=True, timeout=60) as may:
            for dia_chi, dau in g.tep:
                tep, bam = tam / dia_chi.rsplit("/", 1)[-1], hashlib.sha256()
                async with may.stream("GET", dia_chi) as t:
                    t.raise_for_status()
                    with open(tep, "wb") as f:
                        async for khuc in t.aiter_bytes(1 << 18):
                            f.write(khuc)
                            bam.update(khuc)
                            g.da += len(khuc)
                if bam.hexdigest() != dau:
                    raise Loi("Tệp tải về không đúng bản gốc nên Zero không dùng.")
                if tep.name.endswith(".tar.bz2"):
                    await asyncio.to_thread(_bung, tep, tam)
        shutil.rmtree(g.cho, ignore_errors=True)  # bản cũ thiếu tệp
        tam.rename(g.cho)
        nhat_ky.ghi("", "Tải bộ giọng nói", f"{g.ten}, {g.mb} MB")
        return True
    except (httpx.HTTPError, OSError, tarfile.TarError, Loi) as e:
        g.loi = e.loi if isinstance(e, Loi) else "Không tải được, có thể do mạng."
        nhat_ky.ghi("", "Không tải được bộ giọng nói", f"{g.ten}: {type(e).__name__} {e}", loi=True)
        shutil.rmtree(tam, ignore_errors=True)
        return False


def _bung(tep: Path, vao: Path) -> None:
    with tarfile.open(tep) as t:
        for m in t:
            if m.isfile() and "test_wavs" not in m.name:
                m.name = Path(m.name).name  # tệp nào cũng nằm thẳng trong thư mục, tên trong gói nén không dẫn đi đâu được
                t.extract(m, vao, filter="data")
    tep.unlink()


# ---------- nghe ----------
# Đo 24/12/2026 lúc máy đang bận: nhiều luồng hơn thì chậm hơn, vì các luồng đứng đợi nhau.
_khoa = threading.Lock()


@functools.cache
def _may_nghe(cho: Path):
    import sherpa_onnx

    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(cho / "encoder-epoch-12-avg-8.int8.onnx"),
        decoder=str(cho / "decoder-epoch-12-avg-8.onnx"),
        joiner=str(cho / "joiner-epoch-12-avg-8.int8.onnx"),
        tokens=str(cho / "tokens.txt"),
        num_threads=2,
        model_type="transducer",
    )


def nghe_doan(mau) -> tuple[str, float]:
    """Một đoạn nói (mảng số thực, 16.000 mẫu một giây) thành chữ thường, không dấu câu, kèm mức máy tin vào các chữ đó, 0 tới 1."""
    import numpy as np

    with _khoa:  # mỗi lúc một đoạn: hai đoạn chồng nhau chỉ giành nhau lõi máy
        may = _may_nghe(GOI["nghe"].cho)
        t = may.create_stream()
        t.accept_waveform(NHIP, np.concatenate([mau, np.zeros(NHIP // 3, "float32")]))  # thiếu quãng im ở cuối thì hay mất chữ cuối
        may.decode_stream(t)
        diem = t.result.ys_log_probs
        return " ".join(t.result.text.lower().split()), float(np.exp(np.mean(diem))) if len(diem) else 0.0


def ra_chu(mau) -> str:
    return nghe_doan(mau)[0]


def _tai_nghe(im: float = IM, nhay: float = 0.5, ngan: float = 0.2):
    """`nhay`: thấp thì tiếng nhỏ cũng tính là tiếng nói. `ngan`: câu ngắn nhất, giây."""
    import sherpa_onnx

    c = sherpa_onnx.VadModelConfig()
    c.silero_vad.model = str(GOI["nghe"].cho / "silero_vad.int8.onnx")
    c.silero_vad.min_silence_duration, c.silero_vad.min_speech_duration, c.silero_vad.max_speech_duration, c.silero_vad.threshold = (
        im,
        ngan,
        25,
        nhay,
    )
    c.sample_rate = NHIP
    return sherpa_onnx.VoiceActivityDetector(c, buffer_size_in_seconds=90)


class LuongNghe:
    """Tiếng từ mic tới dần. `vao` trả về các việc vừa xảy ra: ("noi",) bắt đầu có tiếng nói, ("doan", mẫu) nói xong một câu."""

    def __init__(self):
        import numpy as np

        _may_nghe(GOI["nghe"].cho)  # nạp sẵn, để câu đầu tiên không phải đợi
        self.np, self.tai, self.dang, self.le = np, _tai_nghe(), False, np.zeros(0, "float32")
        self.dem = self.le  # tiếng của câu đang nói dở, có thêm một chút ở trước, để đoán chữ trong lúc chờ

    def vao(self, pcm: bytes) -> Iterator[tuple]:
        moi = self.np.frombuffer(pcm[: len(pcm) // 2 * 2], "<i2").astype("float32") / 32768
        self.le, self.dem = self.np.concatenate([self.le, moi]), self.np.concatenate([self.dem, moi])
        while len(self.le) >= 512:
            self.tai.accept_waveform(self.le[:512])
            self.le = self.le[512:]
        if self.tai.is_speech_detected() and not self.dang:
            self.dang = True
            yield ("noi",)
        while not self.tai.empty():
            mau = self.np.array(self.tai.front.samples, "float32")
            self.tai.pop()
            self.dang = self.tai.is_speech_detected()
            self.dem = self.dem[-NHIP // 2 :]
            yield "doan", mau
        if not self.dang:
            self.dem = self.dem[-NHIP // 2 :]


def doc_tep(duong) -> str:
    """Chữ của một tin thoại. Tin dài thì cắt ở chỗ im."""
    from . import nghe_tep

    return viet_hoa(", ".join(d.chu for d in nghe_tep.nghe(Path(duong)) if isinstance(d, nghe_tep.Doan) and d.chu))


def viet_hoa(chu: str) -> str:
    return chu[:1].upper() + chu[1:]


# ---------- đọc ----------
@functools.cache
def _may_doc(cho: Path):
    import sherpa_onnx as s

    return s.OfflineTts(
        s.OfflineTtsConfig(
            model=s.OfflineTtsModelConfig(
                num_threads=3,
                supertonic=s.OfflineTtsSupertonicModelConfig(
                    **{k: str(cho / f"{k}.int8.onnx") for k in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder")},
                    tts_json=str(cho / "tts.json"),
                    unicode_indexer=str(cho / "unicode_indexer.bin"),
                    voice_style=str(cho / "voice.bin"),
                ),
            )
        )
    )


def _doc_tren_may(chu: str, so: int, toc: float) -> bytes:
    import sherpa_onnx as s
    import soundfile as sf

    with _khoa_doc:
        g = s.GenerationConfig()
        g.sid, g.speed, g.num_steps, g.extra = so, toc, 4, {"lang": "vi"}
        a = _may_doc(GOI["doc"].cho).generate(chu, g)
    ra = io.BytesIO()
    sf.write(ra, a.samples, a.sample_rate, format="MP3", subtype="MPEG_LAYER_III")
    return ra.getvalue()


_khoa_doc = threading.Lock()


async def _doc_microsoft(chu: str, noi: str, toc: float) -> bytes:
    import edge_tts

    return b"".join(
        [k["data"] async for k in edge_tts.Communicate(chu, noi, rate=f"{round((toc - 1) * 100):+d}%").stream() if k["type"] == "audio"]
    )


async def doc(chu: str, giong: str, toc: float = 1.0) -> bytes:
    """Một câu thành tiếng (MP3). `chu` còn nguyên Markdown. Trống là câu không có gì để đọc. Microsoft chậm hay hỏng thì mượn giọng trên máy nếu đã tải."""
    chu = doc_loi.loi(chu)
    if not chu:
        return b""
    g = next((g for g in GIONG if g["ma"] == giong), GIONG[0])
    if isinstance(g["noi"], int):
        if not GOI["doc"].co():
            raise Loi("Chưa tải giọng trên máy.", "Vào Cài đặt, mục Giọng nói, để tải hoặc chọn giọng khác.")
        return await asyncio.to_thread(_doc_tren_may, chu, g["noi"], toc)
    ms = asyncio.create_task(_microsoft(chu, g["noi"], toc))
    try:
        if not GOI["doc"].co():
            if tieng := await ms:
                return tieng
        else:  # Microsoft chậm thì giọng trên máy đọc đua, ai xong trước lấy người đó
            await asyncio.wait([ms], timeout=CHAM if time.monotonic() > _hong_toi else 0)
            may = (
                None
                if ms.done() and ms.result()
                else asyncio.create_task(asyncio.to_thread(_doc_tren_may, chu, 0 if giong == "hoai_my" else 6, toc))
            )
            if may:
                await asyncio.wait((ms, may), return_when=asyncio.FIRST_COMPLETED)
            return ms.done() and ms.result() or await may
    finally:
        ms.cancel()
    raise Loi("Không lấy được giọng đọc từ Microsoft.", "Thử lại sau ít phút, hoặc tải giọng trên máy ở Cài đặt, mục Giọng nói.", 503)


async def _microsoft(chu: str, noi: str, toc: float) -> bytes:
    """Trống là không lấy được. Hỏng một câu thì năm phút sau đó giọng trên máy đọc đua ngay từ đầu."""
    global _hong_toi
    dau, loi = time.monotonic(), None
    for _ in range(2):
        try:
            if tieng := await asyncio.wait_for(_doc_microsoft(chu, noi, toc), DOI_DOC):
                return tieng
        except Exception as e:  # thư viện này ném nhiều kiểu lỗi mạng, kiểu nào cũng là không đọc được
            loi = e
        _hong_toi = time.monotonic() + 300
    nhat_ky.log.warning("Giọng Microsoft không trả lời sau %.0f giây: %r", time.monotonic() - dau, loi)
    return b""


def tin_thoai(cac_cau: list[bytes]) -> tuple[bytes, int]:
    """Các câu MP3 thành một tin thoại Ogg Opus của Telegram, kèm số giây."""
    import numpy as np
    import soundfile as sf

    mau, nhip = [], 24000
    for c in cac_cau:
        a, n = sf.read(io.BytesIO(c), dtype="float32", always_2d=True)
        a = a.mean(axis=1)
        mau.append(a if n == nhip else np.interp(np.arange(int(len(a) * nhip / n)) * n / nhip, np.arange(len(a)), a).astype("float32"))
    het, ra = np.concatenate(mau), io.BytesIO()
    with sf.SoundFile(ra, "w", nhip, 1, format="OGG", subtype="OPUS") as f:
        for i in range(0, len(het), nhip):
            f.write(het[i : i + nhip])  # ghi một hơi cả đoạn dài thì libsndfile tràn ngăn xếp
    return ra.getvalue(), round(len(het) / nhip)
