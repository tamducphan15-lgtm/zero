"""Đọc video: chọn đúng tiếng gốc, đoạn nào cũng có phút giây, video không phụ đề thì nói không có. Không ra mạng."""
import asyncio

import httpx
import pytest

from zero.loi import Loi
from zero.mang import youtube

XML = '<?xml version="1.0"?><timedtext format="3"><body><p t="1200" d="900">Chào <s>các</s> bạn</p><p t="9000" d="900">hôm nay ta nấu &amp;quot;phở&amp;quot;</p><p t="3725000" d="900">hết rồi</p></body></timedtext>'
DS = [{"languageCode": "en", "baseUrl": "https://yt/en"}, {"languageCode": "vi", "kind": "asr", "baseUrl": "https://yt/may"}, {"languageCode": "vi", "baseUrl": "https://yt/vi"}]


@pytest.fixture
def mang(monkeypatch):
    tra = {"playabilityStatus": {"status": "OK"}, "videoDetails": {"title": "Nấu phở", "author": "Bếp", "lengthSeconds": "3800"}, "captions": {"playerCaptionsTracklistRenderer": {"captionTracks": DS}}}
    goi = []

    def dap(yc):
        goi.append(str(yc.url))
        return httpx.Response(200, json=tra) if "player" in str(yc.url) else httpx.Response(200, text=XML)
    that = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **k: that(transport=httpx.MockTransport(dap)))
    return tra, goi


def doc(*a):
    return asyncio.run(youtube.doc(*a))


def test_doc_phu_de_goc_kem_moc_thoi_gian(mang):
    tra, goi = mang
    chu = doc("https://youtu.be/abcdefghijk?t=5")
    assert "Video: Nấu phở" in chu and "Dài: 1:03:20" in chu and goi[-1] == "https://yt/vi"
    assert '[0:01] Chào các bạn hôm nay ta nấu "phở"' in chu and "[1:02:05] hết rồi" in chu and "người viết" in chu
    doc("https://www.youtube.com/watch?v=abcdefghijk&list=x", "en-US")
    assert goi[-1] == "https://yt/en"


def test_khong_co_phu_de_hay_khong_xem_duoc_thi_noi_ro(mang):
    tra, _ = mang
    tra["captions"] = {}
    assert "không có phụ đề" in doc("abcdefghijk")
    tra["playabilityStatus"] = {"status": "LOGIN_REQUIRED", "reason": "Video riêng tư"}
    with pytest.raises(Loi, match="Video riêng tư"):
        doc("https://www.youtube.com/shorts/abcdefghijk")
    with pytest.raises(Loi, match="không phải địa chỉ"):
        doc("https://example.com/video")
