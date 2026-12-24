"""Chuông: điều người dùng cần biết khi không ngồi trước trang. `gui` là cửa duy nhất: ghi vào chuông, thứ cần để ý ngay thì gửi cả sang Telegram."""
from . import kho, mang, telegram

LOAI = ("ket_qua", "chua_lam", "nhac", "can_quyet", "hong")  # chua_lam: lượt hết êm nhưng thẻ hỏi không được bấm Đồng ý
GIU = 100
SANG_TELEGRAM = ("nhac", "can_quyet", "hong")  # câu 24, 67: kết quả bình thường chỉ nằm ở chuông


def gui(bo_nao: str, nguoi: str, loai: str, tieu_de: str, chu: str, *, hoi_thoai: str = "", tin: str = "", viec: str = "", the: str = "", ma: str = "") -> dict:
    """Bấm vào thì mở `tin` trong `hoi_thoai`, không có thì mở `viec`: mã một việc theo lịch, hoặc `su-kien/<mã>`, `cua-toi/<mã>` để mở đúng dòng ở trang đó. `the` là thẻ đang chờ bấm, `luot.bam` nhận bấm từ bất cứ đâu.
    `ma`: nơi gọi tự đặt mã thì gọi lại bao nhiêu lần cũng chỉ một dòng, một tin Telegram."""
    assert loai in LOAI
    dong = {"ma": ma or kho.ma_moi(), "nguoi": nguoi, "loai": loai, "tieu_de": tieu_de[:200], "chu": chu.strip()[:4000 if loai == "nhac" else 600], "hoi_thoai": hoi_thoai, "tin": tin, "viec": viec,
            "the": the, "luc": kho.bay_gio()}
    moi = kho.ghi(bo_nao, f"INSERT OR IGNORE INTO bao({','.join(dong)}) VALUES({','.join('?' * len(dong))})", *dong.values())
    if loai in SANG_TELEGRAM:
        telegram.xep(bo_nao, nguoi, "the" if the else "bao", the or dong["ma"])
    if moi:
        mang.bao_moi(bo_nao, dong)
    return dong


def danh_sach(bo_nao: str, nguoi: str) -> dict:
    ds = kho.doc(bo_nao, "SELECT ma, loai, tieu_de, chu, hoi_thoai, tin, viec, the, da_doc, luc FROM bao WHERE nguoi=? ORDER BY rowid DESC LIMIT ?", nguoi, GIU)
    dem = kho.mot(bo_nao, "SELECT count(*) n FROM bao WHERE nguoi=? AND da_doc=0", nguoi)["n"]
    return {"chua_doc": dem, "ds": [{**d, "da_doc": bool(d["da_doc"])} for d in ds]}


def da_doc(bo_nao: str, nguoi: str, ma: str | None = None) -> None:
    kho.ghi(bo_nao, "UPDATE bao SET da_doc=1 WHERE nguoi=? AND da_doc=0 AND ma=ifnull(?, ma)", nguoi, ma)


def the_da_bam(bo_nao: str, the: str) -> None:
    kho.ghi(bo_nao, "UPDATE bao SET da_doc=1 WHERE the=? AND da_doc=0", the)
