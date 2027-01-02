"""Công cụ riêng của Zero cho model. Hộp công cụ của lượt (`hop_nha.py`, `hop_cong_cu.py`) đưa chúng ra và gọi vào `goi`."""

import asyncio
import json

import mcp.types as mt

from . import gan_harness, hoi_thoai, lich, luot, mang, quyen, telegram, theo_lich
from .loi import Loi
from .mang import bang_viec


def _khuon(bat_buoc: list[str], **truong) -> dict:
    return {
        "type": "object",
        "required": bat_buoc,
        "properties": {k: v if isinstance(v, dict) else {"type": "string", "description": v} for k, v in truong.items()},
    }


_VIEC = {
    "ten": "Tên ngắn của việc.",
    "loi_giao": (
        "Lời giao trọn vẹn cho một lượt mới không thấy hội thoại này: làm gì, lấy ở ứng dụng nào, "
        "trả lời gồm những gì, gửi cho ai. Không ghi lịch, không chép lại luật chung (cách kiểm số, cách xin phép): lượt đó cũng có sẵn các luật ấy."
    ),
    "lich": lich.KHUON,
    "quyen": {
        "type": "string",
        "enum": ["doc", "de_xuat", "toan_quyen"],
        "description": (
            "Chỉ đặt khi người dùng nói. doc: chỉ xem rồi báo, không ghi tệp, không gửi, không sửa gì. de_xuat: làm được, nhưng gửi hay đổi gì ở ngoài cũng luôn hỏi trước. toan_quyen: mặc định."
        ),
    },
    "qua_telegram": {
        "type": "boolean",
        "description": ("true khi người dùng dặn báo kết quả qua Telegram. Không dặn thì kết quả chỉ hiện ở chuông trên trang."),
    },
}
CONG_CU = [
    mt.Tool(
        name="tim_hoi_thoai_cu",
        description=("Tìm trong các hội thoại trước đây với người này. Dùng khi họ nhắc chuyện đã nói mà hội thoại này không có."),
        inputSchema=_khuon([], tu_khoa="Vài từ chính, không cần dấu.", ma_hoi_thoai="Đọc trọn một hội thoại đã tìm thấy."),
    ),
    mt.Tool(
        name="dat_viec",
        description=(
            "Giao một việc cho ZERO TỰ LÀM ở phía sau, một lần hay lặp lại: vào một giờ ('mỗi sáng tóm tắt email', 'chiều mai kiểm tra kho'), ngay bây giờ khi người dùng bảo làm giúp rồi báo sau "
            "('làm giúp rồi báo tôi', 'cứ làm đi, xong thì báo': lịch lam_ngay), và khi có sự kiện. Câu hỏi thường thì trả lời luôn, không giao việc. "
            "Việc người dùng tự làm, lịch hẹn, thói quen của họ, 'nhắc tôi ...' thì là `viec_cua_toi`. Để ý một trang web thì `canh_trang`. Để ý tệp hay ứng dụng thì đặt việc lặp lại, lời giao nói rõ chỉ báo khi có gì mới."
        ),
        inputSchema=_khuon(["ten", "loi_giao", "lich"], **_VIEC),
    ),
    mt.Tool(
        name="xem_viec",
        description="Danh sách việc theo lịch đang có, kèm mã, lịch, lần tới, kết quả lần gần nhất.",
        inputSchema=_khuon([]),
    ),
    mt.Tool(
        name="sua_viec",
        description="Sửa một việc theo lịch: đổi giờ, đổi lời giao, tạm tắt, bật lại. Chỉ đưa phần cần đổi. Chưa biết mã thì gọi xem_viec.",
        inputSchema=_khuon(["ma"], ma="Mã việc.", **_VIEC, bat={"type": "boolean", "description": "false là tạm tắt, true là bật lại."}),
    ),
    mt.Tool(
        name="bo_viec",
        description="Bỏ hẳn một việc theo lịch. Người dùng lấy lại được ở trang Việc.",
        inputSchema=_khuon(["ma"], ma="Mã việc."),
    ),
    mt.Tool(
        name="sent_log",
        description="Tra sổ: đã gửi, đã tạo gì ở ngoài, kèm nguyên văn máy chủ trả lời. Hỏi gửi chưa, gửi gì cho ai thì tra ở đây trước khi trả lời.",
        inputSchema=_khuon([], query="Từ khoá, không cần dấu."),
    ),
    mt.Tool(
        name="hoi_quyen",
        description="Chỉ hệ thống gọi.",
        inputSchema={
            "type": "object",
            "properties": {"tool_name": {"type": "string"}, "input": {"type": "object"}, "tool_use_id": {"type": "string"}},
        },
    ),
]
for c in CONG_CU:
    c.meta = {"anthropic/alwaysLoad": True}


def cong_cu(l: "luot.Luot") -> list[mt.Tool]:
    """Mọi công cụ của Zero cho một lượt, máy nào trả lời cũng như nhau."""
    return [*CONG_CU, *mang.cong_cu_cho(bool(l.nguoi["la_chu"]))]


async def _goi(l: "luot.Luot", ten: str, a: dict) -> str:
    if ten == "hoi_quyen":
        ly_do, tham_so = await quyen.xin_cua(l, a.get("tool_name", ""), a.get("input") or {}, a.get("tool_use_id"))
        ra = {"behavior": "deny", "message": ly_do} if ly_do else {"behavior": "allow", "updatedInput": tham_so}
        return json.dumps(ra, ensure_ascii=False)
    if ten.endswith("_viec"):
        return _viec(l, ten, a)
    if ten == "sent_log":
        return await asyncio.to_thread(gan_harness.xem_so, l, a.get("query") or "")
    if ten == "tim_hoi_thoai_cu":
        return hoi_thoai.tim_cho_model(l.bo_nao, l.nguoi["ma"], a.get("tu_khoa", ""), a.get("ma_hoi_thoai", ""), tru=l.hoi_thoai)
    if ten in mang.cong_cu():
        return await mang.goi(l, ten, a)
    raise Loi(f"Không có công cụ {ten}.")


def _viec(l: "luot.Luot", ten: str, a: dict) -> str:
    bo, nguoi = l.bo_nao, l.nguoi["ma"]
    if ten == "xem_viec":
        ds = [v for v in theo_lich.danh_sach(bo, nguoi) if v["bat"] or not v["gan_nhat"] or not lich.mot_lan(v["lich"])]
        return (
            "\n".join(
                theo_lich.mot_dong({**v, "lich": json.dumps(v["lich"])})
                + f" Lời giao: {v['loi_giao'][:300]}"
                + (
                    f" Lần gần nhất {v['gan_nhat']['luc'][:16].replace('T', ' ')}: {v['gan_nhat']['trang_thai']}, {v['gan_nhat']['chu'][:200]}"
                    if v["gan_nhat"]
                    else ""
                )
                for v in ds
            )
            + (
                '\nCông tắc "Zero tự làm việc nền" đang Tắt nên chưa việc nào chạy. Bật lại ở đầu [trang Việc](#/viec).'
                if ds and bang_viec.dang_tat(bo)
                else ""
            )
            or "Chưa có việc nào."
        )
    if l.goc.nen and not (l.lan and ten == "bo_viec" and a["ma"] == theo_lich.cua_lan(bo, l.lan)["ma"]):
        raise Loi("Đang chạy nền nên không đặt, không sửa việc khác. Chỉ bỏ được chính việc này khi nó đã xong hẳn.")
    if ten == "bo_viec":
        theo_lich.dat_xoa(bo, nguoi, a["ma"], True)
        return "Đã bỏ việc này. Người dùng lấy lại được ở trang Việc."
    if a.get("kieu") == "nhac":  # cuộc mở từ bản cũ còn nhớ khuôn cũ: đừng để lời nhắc thành việc Zero đi làm
        raise Loi("Lời nhắc thì dùng viec_cua_toi, công cụ này chỉ giao việc cho Zero tự làm.")
    cot = {k: v for k, v in a.items() if k in _VIEC or k == "bat"}  # cho tự gửi hay không thì chỉ người bấm ở trang Việc
    v = theo_lich.dat(bo, nguoi, l.hoi_thoai, **cot) if ten == "dat_viec" else theo_lich.sua(bo, nguoi, a["ma"], **cot)
    ngay, co = v["bat"] and json.loads(v["lich"])["kieu"] == "lam_ngay", telegram.chat_cua(bo, nguoi)
    noi_bao = " Kết quả hiện ở chuông trên trang Zero" + (
        " và gửi qua Telegram."
        if v["qua_telegram"] and co
        else ". Muốn nhận qua Telegram thì phải gắn Telegram trước, ở trang Ứng dụng: nói rõ điều này."
        if v["qua_telegram"]
        else ", không gửi Telegram."
    )
    cong_tac = bang_viec.loi_cong_tac(bo, v)
    if ngay and cong_tac:
        return f'Đã nhận việc "{v["ten"]}".{cong_tac}'
    if ngay:
        return f'Đã giao việc "{v["ten"]}" chạy ở phía sau. Kết quả tự hiện ở chuông và trong chính cuộc trò chuyện này. Nói ngắn cho người dùng: đã giao, họ cứ làm việc khác, xem tiến độ ở [trang Việc](#/viec/{v["ma"]}). Đừng tự làm việc đó nữa, đừng đoán kết quả.'
    return f"{'Đã đặt' if ten == 'dat_viec' else 'Đã sửa'} việc {theo_lich.mot_dong(v)}{noi_bao}{cong_tac} Nói lại cho người dùng đúng lịch này và thứ, ngày, giờ của lần tới. Mã trong ngoặc vuông chỉ để gọi công cụ, đừng nói ra."


async def goi(l: "luot.Luot", ten: str, a: dict) -> tuple[list, bool]:
    """Chạy một công cụ của Zero, lỗi nào cũng thành lời cho model. Trả về (các khối chữ và ảnh, có lỗi không)."""
    khoi = lambda chu: [mt.TextContent(type="text", text=chu)]
    try:
        if quyen.cam_zero(l, ten, a):
            return khoi(quyen.CAM_GHI), True
        kq = await _goi(l, ten, a)
        return kq if isinstance(kq, list) else khoi(kq), False
    except KeyError as e:
        return khoi(f"Thiếu tham số {e}."), True
    except Loi as e:
        return khoi(f"{e.loi} {e.cach_sua or ''}".strip()), True
