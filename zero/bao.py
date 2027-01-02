"""Chuông: điều người dùng cần biết khi không ngồi trước trang. `gui` là cửa duy nhất: ghi vào chuông, thứ cần để ý ngay thì gửi cả sang Telegram."""

import re

from . import kho, mang, telegram
from .xung_ho import anh

NGUOI_XEM = "{người xem}"  # đứng trong câu ở chỗ gọi người nhận. Sổ giữ nguyên dấu này, `viet` thay bằng cách gọi đang dùng lúc hiện ra
LOAI = ("ket_qua", "moi", "chua_lam", "nhac", "can_quyet", "hong")  # chua_lam: lượt hết êm nhưng thẻ hỏi không được bấm Đồng ý
GIU = 100
CUA_KHACH = "viec LIKE 'khach/%' AND viec NOT IN ('khach/kenh', 'khach/don')"  # dòng về một khách: vẫn nằm ở chuông, nhưng con số thì đã có ở mục Khách và thẻ Đơn và lịch, đếm thêm ở đây là một thứ đếm hai lần
SANG_TELEGRAM = ("nhac", "can_quyet", "hong")  # câu 24, 67: kết quả bình thường chỉ nằm ở chuông


def gui(
    bo_nao: str,
    nguoi: str,
    loai: str,
    tieu_de: str,
    chu: str,
    *,
    hoi_thoai: str = "",
    tin: str = "",
    viec: str = "",
    the: str = "",
    ma: str = "",
    gop: str = "",
) -> dict:
    """Bấm vào thì mở `tin` trong `hoi_thoai`, không có thì mở `viec`: mã một việc theo lịch, hoặc `su-kien/<mã>`, `cua-toi/<mã>` để mở đúng dòng ở trang đó. `the` là thẻ đang chờ bấm, `luot.bam` nhận bấm từ bất cứ đâu.
    `ma`: nơi gọi tự đặt mã thì gọi lại bao nhiêu lần cũng chỉ một dòng, một tin Telegram.
    `gop`: các dòng cùng một chuyện kéo dài, như một khách đang đợi. Chuông chỉ hiện dòng mới nhất, dòng trước coi như đã đọc."""
    assert loai in LOAI
    dong = {
        "ma": ma or kho.ma_moi(),
        "nguoi": nguoi,
        "loai": loai,
        "tieu_de": tieu_de[:200],
        "chu": chu.strip()[: 4000 if loai == "nhac" else 600],
        "hoi_thoai": hoi_thoai,
        "tin": tin,
        "viec": viec,
        "the": the,
        "luc": kho.bay_gio(),
        "gop": gop,
    }
    moi = kho.ghi(bo_nao, f"INSERT OR IGNORE INTO bao({','.join(dong)}) VALUES({','.join('?' * len(dong))})", *dong.values())
    if loai in SANG_TELEGRAM:
        telegram.xep(bo_nao, nguoi, "the" if the else "bao", the or dong["ma"])
    if moi:
        if gop:
            kho.ghi(bo_nao, "UPDATE bao SET da_doc=1 WHERE nguoi=? AND gop=? AND ma<>? AND da_doc=0", nguoi, gop, dong["ma"])
        mang.bao_moi(bo_nao, viet(dong))
    return dong


def viet(dong: dict) -> dict:
    """Câu của một dòng chuông, gọi người nhận đúng cách họ đang chọn, không còn dấu Markdown. Nơi nào cho người xem dòng chuông cũng đi qua đây."""
    goi = anh(dong["nguoi"])
    return {**dong, **{k: _bo_dau_md(dong[k]).replace(NGUOI_XEM, goi) for k in ("tieu_de", "chu")}}


def _bo_dau_md(chu: str) -> str:
    """Chuông, thông báo đẩy và lời báo Telegram là chữ trơn. Chỉ bỏ dấu đi thành cặp, và dấu mở đậm đứng đầu chữ mà nửa sau đã bị cắt: "abc**12" có thể là một mã."""
    chu = re.sub(r"(\*\*|(?<!\w)__)(?=\S)(.+?)(?<=\S)\1", r"\2", chu, flags=re.S)
    chu = re.sub(r"(?<!\S)\*\*(?=\S)|^#{1,6} +", "", chu, flags=re.M)
    return re.sub(r"`([^`\n]+)`|\[([^\]\n]+)\]\([^)\s]+\)", lambda m: m[1] or m[2], chu)


def danh_sach(bo_nao: str, nguoi: str) -> dict:
    ds = kho.doc(
        bo_nao,
        """SELECT ma, nguoi, loai, tieu_de, chu, hoi_thoai, tin, viec, the, da_doc, luc, gop FROM bao b WHERE nguoi=?
        AND (gop='' OR rowid=(SELECT max(rowid) FROM bao x WHERE x.nguoi=b.nguoi AND x.gop=b.gop)) ORDER BY rowid DESC LIMIT ?""",
        nguoi,
        GIU,
    )
    ds = [{**viet(d), "da_doc": bool(d["da_doc"])} for d in ds]
    for _, ham in mang.gop(
        "chuong_hien"
    ):  # (trợ lý, các dòng): mảng nào có dòng nói về thứ còn đang đổi thì sửa câu theo lúc này, sổ giữ nguyên
        ham(bo_nao, ds)
    dem = kho.mot(bo_nao, f"SELECT count(*) n FROM bao WHERE nguoi=? AND da_doc=0 AND NOT ({CUA_KHACH})", nguoi)["n"]
    return {"chua_doc": dem, "ds": ds}


def da_doc(bo_nao: str, nguoi: str, ma: str | None = None) -> None:
    kho.ghi(bo_nao, "UPDATE bao SET da_doc=1 WHERE nguoi=? AND da_doc=0 AND ma=ifnull(?, ma)", nguoi, ma)


def the_da_bam(bo_nao: str, the: str) -> None:
    kho.ghi(bo_nao, "UPDATE bao SET da_doc=1 WHERE the=? AND da_doc=0", the)
