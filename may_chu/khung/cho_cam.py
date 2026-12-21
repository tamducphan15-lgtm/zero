"""Chỗ cắm (phiếu 1.10, bước 4; bài T1.26): phần sau thêm một mảnh vào trang của phần trước mà không sửa tệp của nó.

- Trang khai một chỗ cắm có tên bằng `the_cho_cam("<chỗ>")` và gắn `THE_NAP` một lần ở cuối trang.
- Phần sau thả tệp `web\\manh\\<chỗ>\\<tên>.js`. Tệp là một mô-đun JavaScript, xuất mặc định một hàm `(o, tin)`: `o` là ô
  riêng của mảnh trong chỗ cắm, `tin` là `{cho, ten}`. Mảnh xếp theo tên tệp.
- Tệp nạp (`/manh/nap.js`) hỏi máy chủ danh sách mảnh của từng chỗ cắm rồi nạp từng mảnh. Mảnh nào hỏng (sai cú pháp,
  ném lỗi, không xuất hàm) thì ô của nó hiện đúng một dòng; các mảnh khác và trang vẫn chạy.
- Ba đường của chỗ cắm đi qua bảng khai như mọi đường (`may_chu\\khung\\duong.py`), để `ai_cung_duoc`: mảnh là code của
  giao diện, không phải dữ liệu của ai. Mảnh muốn có dữ liệu thì tự gọi một đường có khai `ai_duoc_vao`.
- Tên chỗ cắm và tên mảnh chỉ gồm chữ thường, số, gạch nối, gạch dưới; máy chủ chỉ trả tệp `.js` nằm ngay trong thư mục
  của chỗ cắm."""

import re
from pathlib import Path

from starlette.requests import Request
from starlette.responses import JSONResponse, Response

THU_MUC_MANH = Path(__file__).resolve().parents[2] / "web" / "manh"
DUONG_NAP = "/manh/nap.js"
DUONG_DS = "/manh/{cho}/ds"
DUONG_MANH = "/manh/{cho}/{ten}.js"
THE_NAP = f'<script type="module" src="{DUONG_NAP}"></script>'
MANH_LON_NHAT = 1 << 20  # byte
_TEN = re.compile(r"[a-z0-9_][a-z0-9_-]{0,63}")
_KIEU_JS = "text/javascript; charset=utf-8"
_TIEU_DE = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}

NAP_JS = """// Tệp nạp mảnh của Zero (chỗ cắm). Mảnh nào hỏng thì ô của nó hiện một dòng, phần còn lại của trang vẫn chạy.
function baoLoi(o, chu, loi) {
  if (o.replaceChildren) o.replaceChildren();
  o.textContent = chu;
  o.dataset.loi = '1';
  if (typeof console !== 'undefined') console.error(chu, loi);
}

export async function napCho(o, lay, nhap) {
  const cho = o.dataset.choCam;
  let ds;
  try {
    const tl = await lay(`/manh/${cho}/ds`);
    if (!tl.ok) throw new Error(`máy chủ trả ${tl.status}`);
    ds = (await tl.json()).manh;
  } catch (loi) {
    baoLoi(o, `Chỗ cắm ${cho} chưa nạp được, phần còn lại của trang vẫn chạy.`, loi);
    return;
  }
  for (const ten of ds) {
    const khung = o.ownerDocument.createElement('div');
    khung.dataset.manh = ten;
    o.appendChild(khung);
    try {
      const manh = await nhap(`/manh/${cho}/${ten}.js`);
      if (typeof manh.default !== 'function') throw new Error('mảnh không xuất mặc định một hàm');
      await manh.default(khung, { cho, ten });
    } catch (loi) {
      baoLoi(khung, `Mảnh ${ten} đang lỗi, phần còn lại của trang vẫn chạy.`, loi);
    }
  }
}

export function napMoiCho(trang, lay, nhap) {
  return Promise.all(Array.from(trang.querySelectorAll('[data-cho-cam]'), (o) => napCho(o, lay, nhap)));
}

if (typeof document !== 'undefined') {
  napMoiCho(document, (u) => fetch(u, { credentials: 'same-origin' }), (u) => import(u));
}
"""


def the_cho_cam(cho: str) -> str:
    """Thẻ HTML của một chỗ cắm có tên, đặt vào trang ở chỗ muốn các mảnh hiện ra."""
    if not isinstance(cho, str) or not _TEN.fullmatch(cho):
        raise ValueError("tên chỗ cắm chỉ gồm chữ thường, số, gạch nối, gạch dưới")
    return f'<div data-cho-cam="{cho}"></div>'


def _goc(request: Request) -> Path:
    rieng = request.app.state.khung.thu_muc_manh
    return THU_MUC_MANH if rieng is None else Path(rieng)


def _tep_manh(goc: Path, cho: str, ten: str) -> Path | None:
    """Tệp của một mảnh, hoặc trống: tên phải đúng khuôn và tệp phải nằm ngay trong thư mục của chỗ cắm."""
    if not (isinstance(cho, str) and isinstance(ten, str) and _TEN.fullmatch(cho) and _TEN.fullmatch(ten)):
        return None
    thu_muc, tep = goc / cho, goc / cho / f"{ten}.js"
    try:
        if not tep.is_file() or tep.resolve().parent != thu_muc.resolve() or tep.stat().st_size > MANH_LON_NHAT:
            return None
    except OSError:
        return None
    return tep


def cac_manh(goc: Path, cho: str) -> list:
    """Tên các mảnh của một chỗ cắm, xếp theo tên. Chỗ cắm chưa có thư mục thì chưa có mảnh nào."""
    if not isinstance(cho, str) or not _TEN.fullmatch(cho):
        return []
    try:
        ten = [p.name[:-3] for p in (Path(goc) / cho).iterdir() if p.name.endswith(".js")]
    except OSError:
        return []
    return sorted(t for t in ten if _tep_manh(Path(goc), cho, t) is not None)


def _khong_co() -> JSONResponse:
    return JSONResponse({"detail": "Không có mảnh này."}, status_code=404, headers=_TIEU_DE)


async def nap(request: Request):
    return Response(NAP_JS, media_type=_KIEU_JS, headers=_TIEU_DE)


async def ds_manh(request: Request, cho: str):
    if not _TEN.fullmatch(cho):
        return _khong_co()
    return JSONResponse({"cho": cho, "manh": cac_manh(_goc(request), cho)}, headers=_TIEU_DE)


async def tep_manh(request: Request, cho: str, ten: str):
    tep = _tep_manh(_goc(request), cho, ten)
    if tep is None:
        return _khong_co()
    try:
        than = tep.read_bytes()
    except OSError:
        return _khong_co()
    return Response(than, media_type=_KIEU_JS, headers=_TIEU_DE)
