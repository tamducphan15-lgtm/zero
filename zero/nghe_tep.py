"""Nghe một tệp ghi âm dài: mở tệp loại nào cũng được, cắt ở chỗ im, ra từng đoạn chữ có mốc giờ. Đọc tới đâu nghe tới đó nên cuộc họp ba tiếng cũng không chiếm bộ nhớ."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

from . import may_tieng
from .loi import Loi

DUOI = {".m4a", ".mp3", ".wav", ".ogg", ".oga", ".opus", ".aac", ".flac", ".mp4", ".mov", ".webm"}
NHIP = may_tieng.NHIP
LUI = NHIP // 3  # tai hay nhận ra tiếng nói hơi muộn và mất chữ đầu, nên lùi lại chừng này
CHAC = 27 * NHIP  # tai cắt một đoạn dài nhất 25 giây, nên tiếng cũ hơn chừng này mà chưa thành đoạn thì tai đã bỏ qua
QUANG = 20 * NHIP
GIU = CHAC + 2 * QUANG  # tiếng vừa qua giữ lại để nghe
KHUNG = NHIP // 2  # khung đo to nhỏ
KHONG_RO = 0.8  # máy tin dưới mức này thì ghi là nghe không chắc. Đo 31/12/2026: câu rõ 0,80 tới 0,99, câu lẫn tiếng ồn 0,76 tới 0,80


class KhongTieng(Loi):
    """Tệp mở được mà không có đường tiếng nào."""


@dataclass(frozen=True)
class Doan:
    tu: float  # giây tính từ đầu tệp
    den: float
    chu: str  # trống là có tiếng mà không nghe ra chữ nào
    ro: bool  # sai là máy nghe không chắc


def _mo(tep: Path):
    import av

    try:
        o = av.open(str(tep))
    except av.FFmpegError as e:
        raise Loi(f"Zero không mở được {tep.name}.", "Tệp có thể bị hỏng hay chép dở. Chép lại từ điện thoại rồi thả lần nữa.") from e
    if not o.streams.audio:
        o.close()
        raise KhongTieng(f"{tep.name} không có tiếng.", "Thả tệp khác giúp Zero.")
    return o


def dai(tep: Path) -> float:
    """Số giây của tệp, 0 là tệp không ghi."""
    with _mo(tep) as o:
        s = o.streams.audio[0]
        if o.format.name == "aac":  # loại này không ghi độ dài, máy chỉ đoán theo cỡ tệp: cộng từng gói mới đúng
            return float(sum(g.duration or 0 for g in o.demux(s)) * s.time_base)
        return float(s.duration * s.time_base) if s.duration else (o.duration or 0) / 1e6


def _tieng(tep: Path) -> Iterator:
    """Từng khúc một giây, một kênh, 16.000 mẫu một giây. Gói hỏng giữa tệp thì bỏ qua gói đó."""
    import av
    import numpy as np

    with _mo(tep) as o:
        doi, gom, co = av.AudioResampler(format="flt", layout="mono", rate=NHIP), [], 0
        for goi in o.demux(o.streams.audio[0]):
            try:
                khung = goi.decode()
            except av.InvalidDataError:
                continue
            for k in khung:
                for r in doi.resample(k):
                    gom.append(r.to_ndarray()[0])
                    co += len(gom[-1])
            if co >= NHIP:
                yield np.concatenate(gom)
                gom, co = [], 0
        yield np.concatenate([*gom, *(r.to_ndarray()[0] for r in doi.resample(None)), np.zeros(1, "float32")])


class _Nghe:
    """Tiếng vào dần, đoạn ra dần. Tai tìm chỗ có tiếng nói, quãng nào tai bỏ qua mà vẫn to thì nghe lại: câu nói lẫn tiếng ồn tai hay bỏ, mất im một câu trong biên bản là hỏng việc."""

    def __init__(self, dau: int):
        import numpy as np

        self.np, self.tai = np, may_tieng._tai_nghe(0.5, nhay=0.2, ngan=0.1)
        self.dau = self.giu_tu = self.xong = self.den = (
            dau  # mẫu đầu tiên đưa cho tai, mẫu đầu còn giữ, đã nghe xong tới đâu, đã nhận tới đâu
        )
        self.giu = self.le = np.zeros(0, "float32")
        self.to: list[float] = []  # mức to của từng khung từ đầu, để biết phòng im thì to chừng nào

    def vao(self, khuc) -> Iterator[Doan]:
        self.giu, self.le, self.den = self.np.concatenate([self.giu, khuc]), self.np.concatenate([self.le, khuc]), self.den + len(khuc)
        while len(self.le) >= 512:
            self.tai.accept_waveform(self.le[:512])
            self.le = self.le[512:]
        yield from self._lay()
        while self.den - CHAC - self.xong > QUANG:
            yield from self._quang(self.xong + QUANG)
        if len(self.giu) > GIU + NHIP:
            self.giu_tu, self.giu = self.giu_tu + len(self.giu) - GIU, self.giu[-GIU:]

    def het(self) -> Iterator[Doan]:
        self.tai.accept_waveform(self.np.concatenate([self.le, self.np.zeros(NHIP // 2, "float32")]))
        self.tai.flush()
        yield from self._lay()
        yield from self._quang(self.den)

    def _mau(self, tu: int, den: int):
        return self.giu[max(0, tu - self.giu_tu) : max(0, den - self.giu_tu)]

    def _lay(self) -> Iterator[Doan]:
        while not self.tai.empty():
            tu, dai = self.dau + self.tai.front.start, len(self.tai.front.samples)
            self.tai.pop()
            yield from self._quang(tu)
            chu, tin = may_tieng.nghe_doan(self._mau(tu - LUI, tu + dai))
            self.xong = tu + dai
            if chu:
                yield Doan(tu / NHIP, self.xong / NHIP, chu, tin >= KHONG_RO)

    def _quang(self, den: int) -> Iterator[Doan]:
        """Quãng từ chỗ đã nghe xong tới `den` mà tai không thấy tiếng nói."""
        while den > self.xong:
            tu, toi = self.xong, min(den, self.xong + QUANG)
            self.xong, mau = toi, self._mau(tu, toi)
            muc = [float(self.np.sqrt((mau[i : i + KHUNG] ** 2).mean())) for i in range(0, len(mau) - KHUNG + 1, KHUNG)]
            self.to += muc
            im = max(0.001, 3 * sorted(self.to)[len(self.to) // 10]) if self.to else 0
            if sum(x > im for x in muc) < 2:
                continue
            chu, _ = may_tieng.nghe_doan(mau)
            yield Doan(tu / NHIP, toi / NHIP, "" if chu == "ừ" else chu, False)  # nghe tiếng ồn thì máy hay đoán là "ừ"


def nghe(tep: Path, tu: float = 0, thoi: Callable[[], bool] = lambda: False) -> Iterator[Doan | float]:
    """Các đoạn nói từ giây `tu`, xen với số giây đã nghe xong. `thoi` nói có thì ngừng ở đó."""
    bo, qua = int(tu * NHIP), 0
    may = _Nghe(bo)
    for khuc in _tieng(tep):
        qua += len(khuc)
        if thoi():
            return
        if qua > bo:
            yield from may.vao(khuc[max(0, bo - (qua - len(khuc))) :])
            yield may.xong / NHIP
    yield from may.het()
