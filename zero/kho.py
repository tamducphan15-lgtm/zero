"""Kho SQLite: mở cho mỗi lần dùng, nâng cấp bằng danh sách lệnh theo thứ tự. Sao lưu ở `luu.py`."""

import os
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path


from . import mang, may as he_may, so_cu
from .loi import Loi

BO_QUA = {".git", "node_modules", "__pycache__", ".venv"}
TRONG_CHAT, TRONG_CHAT_CU = (
    "_tep-trong-chat",
    "gui-len",
)  # chỗ cất tệp gửi trong chat, và tên của nó tới 31/12/2026: máy chưa gộp xong thì còn cả hai
goc = Path(".")
_da_nang: dict[str, list[sqlite3.Connection]] = {}  # sổ đã nâng cấp, kèm các kết nối đang rảnh. Mở kết nối mới tốn gấp mấy lần một câu đọc
_khoa_nang = threading.Lock()
_da_bo: set[str] = (
    set()
)  # trợ lý vừa bỏ hẳn: nơi còn cầm danh sách cũ thì không mở lại được sổ, kẻo giữ thư mục đang dời đi hay đẻ ra một trợ lý trống

NANG_HE_THONG = [
    """
    CREATE TABLE nguoi(ma TEXT PRIMARY KEY, ten TEXT NOT NULL UNIQUE COLLATE NOCASE, mat_khau TEXT NOT NULL,
        la_chu INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE phien(bam TEXT PRIMARY KEY, nguoi TEXT NOT NULL REFERENCES nguoi(ma) ON DELETE CASCADE, het_han REAL NOT NULL);
    CREATE TABLE bo_nao(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE vai(nguoi TEXT NOT NULL REFERENCES nguoi(ma) ON DELETE CASCADE, bo_nao TEXT NOT NULL REFERENCES bo_nao(ma),
        vai TEXT NOT NULL, PRIMARY KEY(nguoi, bo_nao));
    """,
    # 24/12/2026, đợt 4: nhiều trợ lý. thu: thứ tự của riêng từng người, số nhỏ đứng trước, đứng đầu là mặc định. xoa_luc: đang ở thùng rác
    """
    ALTER TABLE bo_nao ADD COLUMN thu_muc TEXT NOT NULL DEFAULT '';
    ALTER TABLE bo_nao ADD COLUMN xoa_luc TEXT NOT NULL DEFAULT '';
    ALTER TABLE vai ADD COLUMN thu INTEGER NOT NULL DEFAULT 0;
    """,
    # 25/12/2026, vòng 8: Zero gọi người này là gì, như "anh", "chị", "cô". Trống là chưa chọn
    "ALTER TABLE nguoi ADD COLUMN goi TEXT NOT NULL DEFAULT '';",
    # 30/12/2026: mỗi dòng là một trợ lý. loai: "nha" làm việc với người trong nhà, "khach" trả lời người ngoài. hinh, mau: con vật và màu của nó, trống là linh vật của người đang xem (chỗ đầu tiên của mỗi người)
    """
    ALTER TABLE bo_nao ADD COLUMN loai TEXT NOT NULL DEFAULT 'nha';
    ALTER TABLE bo_nao ADD COLUMN hinh TEXT NOT NULL DEFAULT '';
    ALTER TABLE bo_nao ADD COLUMN mau TEXT NOT NULL DEFAULT '';
    UPDATE bo_nao SET hinh=json_extract('["meo","cho","tho","gau","cao","cu","ga","heo"]', '$[' || rowid % 8 || ']'), mau=json_extract('["bien","la","hong","tim","kem","nang","ngoc"]', '$[' || rowid % 7 || ']')
        WHERE ma IN (SELECT v.bo_nao FROM vai v WHERE v.vai='quan_ly' AND v.rowid>(SELECT min(d.rowid) FROM vai d WHERE d.nguoi=v.nguoi AND d.vai='quan_ly'));
    """,
    # 31/12/2026: ten là tên hiện trên trang và tên Zero gọi, đổi lúc nào cũng được. dang_nhap chỉ để vào cửa. hoi_ten: tài khoản lập hồi hai tên là một, còn phải hỏi tên thật một lần
    """
    ALTER TABLE nguoi ADD COLUMN dang_nhap TEXT NOT NULL DEFAULT '';
    ALTER TABLE nguoi ADD COLUMN hoi_ten INTEGER NOT NULL DEFAULT 0;
    UPDATE nguoi SET dang_nhap=ten, hoi_ten=1;
    CREATE UNIQUE INDEX nguoi_dang_nhap ON nguoi(dang_nhap COLLATE NOCASE);
    """,
    # 31/12/2026, đợt 2: cat=1 là trợ lý được cất. Cất cũng ngừng hẳn như ở thùng rác (xoa_luc khác trống), chỉ khác là không bao giờ hết hạn
    "ALTER TABLE bo_nao ADD COLUMN cat INTEGER NOT NULL DEFAULT 0;",
]
NANG_SO = [
    """
    CREATE TABLE hoi_thoai(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL DEFAULT '', phien TEXT,
        an INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE tin(so INTEGER PRIMARY KEY AUTOINCREMENT, ma TEXT NOT NULL UNIQUE, hoi_thoai TEXT NOT NULL REFERENCES hoi_thoai(ma),
        vai TEXT NOT NULL, chu TEXT NOT NULL DEFAULT '', cac_buoc TEXT NOT NULL DEFAULT '[]', tep TEXT NOT NULL DEFAULT '[]',
        trang_thai TEXT NOT NULL, loi TEXT, ms INTEGER, luc TEXT NOT NULL, tra_loi_cho TEXT,
        vet TEXT NOT NULL DEFAULT '{}');
    CREATE INDEX tin_theo_hoi_thoai ON tin(hoi_thoai, so);
    CREATE TABLE bai_hoc(ma TEXT PRIMARY KEY, khi_nao TEXT NOT NULL, dung_la TEXT NOT NULL, sai_gi TEXT NOT NULL DEFAULT '',
        cau_hoi TEXT NOT NULL DEFAULT '', tin_sai TEXT, nguoi TEXT NOT NULL DEFAULT '', bat INTEGER NOT NULL DEFAULT 1, luc TEXT NOT NULL,
        nguon TEXT NOT NULL DEFAULT 'nguoi');
    CREATE TABLE lan_thu(ma TEXT PRIMARY KEY, bai_hoc TEXT NOT NULL REFERENCES bai_hoc(ma) ON DELETE CASCADE, luc TEXT NOT NULL,
        tra_loi TEXT NOT NULL, dat INTEGER NOT NULL, vi_sao TEXT NOT NULL);
    CREATE TABLE ket_noi(ma TEXT PRIMARY KEY, ten TEXT NOT NULL UNIQUE, kieu TEXT NOT NULL, dia_chi TEXT NOT NULL,
        dong_lenh TEXT NOT NULL, bi_mat BLOB, bat INTEGER NOT NULL DEFAULT 1, trang_thai TEXT NOT NULL DEFAULT 'loi', loi TEXT,
        cach_sua TEXT, can_khoa TEXT NOT NULL DEFAULT '[]', luc TEXT NOT NULL);
    CREATE TABLE cong_cu(ket_noi TEXT NOT NULL REFERENCES ket_noi(ma) ON DELETE CASCADE, ten TEXT NOT NULL, mo_ta TEXT NOT NULL,
        hoi_truoc INTEGER NOT NULL, nguoi_dat INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(ket_noi, ten));
    CREATE TABLE the(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, hoi_thoai TEXT NOT NULL, nhan TEXT NOT NULL, cong_cu TEXT NOT NULL,
        tham_so TEXT NOT NULL, trang_thai TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE INDEX the_theo_hoi_thoai ON the(hoi_thoai);
    CREATE TABLE nhat_ky(so INTEGER PRIMARY KEY AUTOINCREMENT, luc TEXT NOT NULL, viec TEXT NOT NULL, chi_tiet TEXT NOT NULL);
    """,
    # 22/12/2026, đợt 2: kiểm trước khi giao, học có đo
    """
    ALTER TABLE tin ADD COLUMN kiem TEXT;
    ALTER TABLE tin ADD COLUMN bi_sua INTEGER NOT NULL DEFAULT 0;
    UPDATE tin SET bi_sua=1 WHERE ma IN (SELECT tin_sai FROM bai_hoc);
    ALTER TABLE the ADD COLUMN buoc TEXT;
    ALTER TABLE bai_hoc ADD COLUMN xoa INTEGER NOT NULL DEFAULT 0;
    ALTER TABLE bai_hoc ADD COLUMN tin_nho TEXT;
    ALTER TABLE lan_thu ADD COLUMN may TEXT NOT NULL DEFAULT '';
    CREATE TABLE tai_pham(ma TEXT PRIMARY KEY, bai_hoc TEXT NOT NULL REFERENCES bai_hoc(ma) ON DELETE CASCADE, tin TEXT NOT NULL,
        loi TEXT NOT NULL, luc TEXT NOT NULL);
    CREATE TABLE de_xuat(ma TEXT PRIMARY KEY, bai_hoc TEXT NOT NULL REFERENCES bai_hoc(ma) ON DELETE CASCADE, kieu TEXT NOT NULL,
        noi_dung TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'cho', luc TEXT NOT NULL);
    """,
    # 22/12/2026, đợt 3A: chuông, thẻ bấm muộn, việc theo lịch
    """
    CREATE TABLE viec(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL, loi_giao TEXT NOT NULL, kieu TEXT NOT NULL, lich TEXT NOT NULL,
        lan_toi TEXT, bat INTEGER NOT NULL DEFAULT 1, noi_dat TEXT NOT NULL DEFAULT '', hoi_thoai TEXT NOT NULL DEFAULT '',
        gui_cho TEXT NOT NULL DEFAULT '', mau TEXT NOT NULL DEFAULT '', bam_lien INTEGER NOT NULL DEFAULT 0, tu_chay INTEGER NOT NULL DEFAULT 0,
        xoa INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE lan_chay(ma TEXT PRIMARY KEY, viec TEXT NOT NULL REFERENCES viec(ma), tin TEXT NOT NULL DEFAULT '', hen_luc TEXT NOT NULL, luc TEXT NOT NULL,
        trang_thai TEXT NOT NULL, loi TEXT, tre INTEGER NOT NULL DEFAULT 0, da_lai INTEGER NOT NULL DEFAULT 0, lai_luc TEXT, da_dem INTEGER NOT NULL DEFAULT 0);
    CREATE INDEX lan_chay_theo_viec ON lan_chay(viec);
    CREATE TABLE bao(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, loai TEXT NOT NULL, tieu_de TEXT NOT NULL, chu TEXT NOT NULL, hoi_thoai TEXT NOT NULL DEFAULT '',
        tin TEXT NOT NULL DEFAULT '', viec TEXT NOT NULL DEFAULT '', the TEXT NOT NULL DEFAULT '', da_doc INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    ALTER TABLE tin ADD COLUMN lan TEXT;
    ALTER TABLE the ADD COLUMN lan TEXT;
    ALTER TABLE the ADD COLUMN du BLOB;
    ALTER TABLE the ADD COLUMN bam_luc TEXT;
    ALTER TABLE the ADD COLUMN da_chay INTEGER NOT NULL DEFAULT 0;
    """,
    # 22/12/2026, đợt 3B: Telegram. tg_nguoi.ma là số của người đó bên Telegram, tg_den là tin tới, tg_di là tin gửi đi
    """
    CREATE TABLE tg_bot(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, ten_dung TEXT NOT NULL, bi_mat BLOB NOT NULL, vi_tri INTEGER NOT NULL DEFAULT 0,
        trang_thai TEXT NOT NULL DEFAULT 'tot', loi TEXT, cach_sua TEXT, luc TEXT NOT NULL);
    CREATE TABLE tg_nguoi(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL, ten_dung TEXT NOT NULL, hoi_thoai TEXT NOT NULL DEFAULT '',
        sua_tin TEXT NOT NULL DEFAULT '', sua_luc REAL NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE TABLE tg_ma(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, het_han REAL NOT NULL);
    CREATE TABLE tg_den(so INTEGER PRIMARY KEY, chat TEXT NOT NULL, kieu TEXT NOT NULL, goi TEXT NOT NULL, xong INTEGER NOT NULL DEFAULT 0, luc REAL NOT NULL);
    CREATE TABLE tg_di(so INTEGER PRIMARY KEY AUTOINCREMENT, chat TEXT NOT NULL, loai TEXT NOT NULL, khoa TEXT NOT NULL, sau REAL NOT NULL DEFAULT 0,
        phan INTEGER NOT NULL DEFAULT 0, xong INTEGER NOT NULL DEFAULT 0, tien_do INTEGER, tin_tg INTEGER, con_nut INTEGER NOT NULL DEFAULT 0, UNIQUE(chat, loai, khoa));
    ALTER TABLE viec ADD COLUMN qua_telegram INTEGER NOT NULL DEFAULT 0;
    """,
    # 22/12/2026, đợt 3C: việc dài làm theo mục. viec_dai.tin là câu trả lời đang hiện tiến độ, tin_cu là các câu đã dừng trước đó, cho là lý do đang đợi Claude
    """
    CREATE TABLE viec_dai(ma TEXT PRIMARY KEY, tin TEXT NOT NULL, hoi_thoai TEXT NOT NULL, nguoi TEXT NOT NULL, ten TEXT NOT NULL, giao TEXT NOT NULL, cach_lam TEXT NOT NULL,
        quy_uoc TEXT NOT NULL DEFAULT '', trang_thai TEXT NOT NULL DEFAULT 'dang', cho TEXT NOT NULL DEFAULT '', tin_cu TEXT NOT NULL DEFAULT '[]',
        luc TEXT NOT NULL);
    CREATE INDEX viec_dai_theo_tin ON viec_dai(tin);
    CREATE INDEX viec_dai_theo_hoi_thoai ON viec_dai(hoi_thoai);
    CREATE TABLE muc(viec TEXT NOT NULL REFERENCES viec_dai(ma) ON DELETE CASCADE, so INTEGER NOT NULL, ten TEXT NOT NULL, trang_thai TEXT NOT NULL DEFAULT 'cho',
        lan_hong INTEGER NOT NULL DEFAULT 0, ket_qua TEXT NOT NULL DEFAULT '', PRIMARY KEY(viec, so));
    """,
    # 22/12/2026, đợt 3C: cách làm sẵn. trang_thai: nhap (đang hỏi có lưu không) | dung | tat | khong (đừng hỏi nữa); cau là các câu đã thuộc loại việc này
    """
    CREATE TABLE cach_lam(ma TEXT PRIMARY KEY, nguoi TEXT NOT NULL, ten TEXT NOT NULL, khi_nao TEXT NOT NULL, cac_buoc TEXT NOT NULL, trang_thai TEXT NOT NULL,
        cau TEXT NOT NULL DEFAULT '[]', hoi_thoai TEXT NOT NULL DEFAULT '', tin TEXT NOT NULL DEFAULT '', so_lan INTEGER NOT NULL DEFAULT 0, xoa INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL);
    CREATE INDEX cach_lam_theo_tin ON cach_lam(tin);
    """,
    # 24/12/2026, đợt 4A: bài học được đề nghị gộp hay tắt mà người bấm để nguyên thì ba tháng sau mới nhắc lại
    "ALTER TABLE bai_hoc ADD COLUMN giu_luc TEXT NOT NULL DEFAULT ''",
    # 24/12/2026, đợt 4C: nhiều tài khoản một dịch vụ, đăng nhập qua hãng, sức khoẻ ứng dụng. khuon là trọn công cụ như ứng dụng khai
    """
    ALTER TABLE ket_noi ADD COLUMN dich_vu TEXT NOT NULL DEFAULT '';
    ALTER TABLE ket_noi ADD COLUMN dang_nhap BLOB;
    ALTER TABLE ket_noi ADD COLUMN goi_luc TEXT;
    ALTER TABLE ket_noi ADD COLUMN goi_loi TEXT;
    ALTER TABLE ket_noi ADD COLUMN liet_ke_luc TEXT NOT NULL DEFAULT '';
    ALTER TABLE cong_cu ADD COLUMN khuon TEXT NOT NULL DEFAULT '';
    """,
    # 24/12/2026, đợt 4: nhóm và tin thoại Telegram. Trong nhóm mỗi người một cuộc riêng, `chat` ở mọi bảng tg_ là "nhóm:người". tra_loi là tin trong nhóm được trả lời, nghe là chữ nghe được từ tin thoại
    """
    CREATE TABLE tg_nhom(ma TEXT PRIMARY KEY, ten TEXT NOT NULL, hoi_thoai TEXT NOT NULL DEFAULT '');
    ALTER TABLE tg_di ADD COLUMN tra_loi INTEGER;
    ALTER TABLE tg_di ADD COLUMN nghe TEXT NOT NULL DEFAULT '';
    """,
    # 24/12/2026, đợt 4D: ai trả lời trong hội thoại này (trống là Zero), và hội thoại loại gì: trống là chat, nen là một phần việc giao cho phiên riêng, team là phòng Team.
    # Việc: ai làm, theo quy trình nào, quyền tới đâu (doc | de_xuat | toan_quyen). lan_chay.su_kien là dữ liệu của sự kiện đã gọi nó dậy
    """
    ALTER TABLE hoi_thoai ADD COLUMN chuyen_gia TEXT NOT NULL DEFAULT '';
    ALTER TABLE hoi_thoai ADD COLUMN loai TEXT NOT NULL DEFAULT '';
    ALTER TABLE viec ADD COLUMN chuyen_gia TEXT NOT NULL DEFAULT '';
    ALTER TABLE viec ADD COLUMN quy_trinh TEXT NOT NULL DEFAULT '';
    ALTER TABLE viec ADD COLUMN quyen TEXT NOT NULL DEFAULT 'toan_quyen';
    ALTER TABLE lan_chay ADD COLUMN su_kien TEXT NOT NULL DEFAULT '';
    """,
    # 26/12/2026: chuông gọi người nhận lúc hiện ra chứ không ghi sẵn cách gọi, và một khách đang đợi chỉ hiện một dòng (`gop`). Dòng đã ghi theo lối cũ chuyển một lần ở đây, không xoá dòng nào
    """
    ALTER TABLE bao ADD COLUMN gop TEXT NOT NULL DEFAULT '';
    CREATE INDEX bao_gop ON bao(nguoi, gop) WHERE gop<>'';
    """
    + "".join(
        f"UPDATE bao SET {cot}=substr({cot}, 1, instr({cot}, '{truoc}')+{len(truoc) - 1})||'{{người xem}}'||substr({cot}, instr({cot}, '{sau}')){them} WHERE {loc} AND {cot} LIKE '%{truoc}%{sau}%';\n"
        for cot, truoc, sau, loc, them in (
            (
                "tieu_de",
                " mời ",
                " vào dự án ",
                "loai='ket_qua' AND viec LIKE 'du-an/%'",
                ", loai='moi', chu='Dự án nằm ở thanh bên, mục Dự án.'",
            ),
            ("tieu_de", " mời ", " vào ", "loai='ket_qua' AND viec='' AND hoi_thoai<>'' AND tin=''", ", loai='moi'"),
            ("tieu_de", " có phần cần ", " quyết", "loai='can_quyet' AND hoi_thoai<>''", ""),
            ("tieu_de", " xong, đợi ", " nghiệm thu", "loai='can_quyet' AND hoi_thoai<>''", ""),
            ("tieu_de", "Chưa đạt, cần ", " xem: ", "loai='can_quyet'", ""),
            ("chu", "Kỹ năng hay ứng dụng ", " lấy từ đó vừa được tác giả sửa", "tieu_de LIKE 'Kho % có bản mới'", ""),
        )
    )
    + """
    UPDATE bao SET gop=viec WHERE viec LIKE 'khach/%' AND viec NOT IN ('khach/kenh', 'khach/don') AND tieu_de NOT LIKE '% muốn đặt hàng' AND tieu_de NOT LIKE '% muốn đặt lịch' AND tieu_de NOT LIKE 'Đơn %' AND tieu_de NOT LIKE 'Lịch %';
    UPDATE bao SET da_doc=1 WHERE gop<>'' AND da_doc=0 AND rowid<(SELECT max(rowid) FROM bao x WHERE x.nguoi=bao.nguoi AND x.gop=bao.gop);
    """,
    # 26/12/2026: quyền của ứng dụng. muc: xem | hoi | lam, xem quyen.NAC; trống là ứng dụng nối trước bản này, giữ nguyên từng công cụ như cũ. chi_dinh: 1 là chỉ những ai có tên ở ket_noi_ai mới dùng được,
    # bảng trống thì không ai dùng. ket_noi_ai.loai: nguoi | chuyen_gia | bot. the.cg: các chuyên gia đã đưa thẻ này lên, để bấm muộn thì xét lại đúng quyền của họ.
    # the.luon: duoc là bấm được "Luôn đồng ý việc này", luon_hoi là việc lần nào cũng hỏi. ud_nho: người thường nhờ nối hay mở một ứng dụng; chan là Quản lý đã bảo đừng hỏi lại
    """
    ALTER TABLE ket_noi ADD COLUMN muc TEXT NOT NULL DEFAULT 'hoi';
    UPDATE ket_noi SET muc='';
    ALTER TABLE ket_noi ADD COLUMN chi_dinh INTEGER NOT NULL DEFAULT 0;
    ALTER TABLE the ADD COLUMN cg TEXT NOT NULL DEFAULT '[]';
    ALTER TABLE the ADD COLUMN luon TEXT NOT NULL DEFAULT '';
    CREATE TABLE ud_nho(nguoi TEXT NOT NULL, slug TEXT NOT NULL, ten TEXT NOT NULL, chan INTEGER NOT NULL DEFAULT 0, luc TEXT NOT NULL, PRIMARY KEY(nguoi, slug));
    CREATE TABLE ket_noi_ai(ket_noi TEXT NOT NULL REFERENCES ket_noi(ma) ON DELETE CASCADE, loai TEXT NOT NULL, ma TEXT NOT NULL, PRIMARY KEY(ket_noi, loai, ma));
    """,
    # 27/12/2026: mục của việc dài xong lúc nào, tới phần nghìn giây, để kể lại "từ lúc anh đi" đã xong gì. Mục xong trước bản này thì trống
    "ALTER TABLE muc ADD COLUMN luc TEXT NOT NULL DEFAULT ''",
    # 28/12/2026, nền harness: điều người bấm cần biết trước khi việc này ra khỏi máy, do phần canh viết
    # Ba mức quyền. Ứng dụng đang theo cài đặt cũ thì về Đề xuất: không mức nào được nới mà người dùng chưa chọn
    """
    ALTER TABLE the ADD COLUMN can_cu TEXT NOT NULL DEFAULT '';
    ALTER TABLE the ADD COLUMN nhan_ai TEXT NOT NULL DEFAULT '{}';
    UPDATE ket_noi SET muc='hoi' WHERE muc='';
    """,
    # 29/12/2026: chữ mà máy giữ giúp một quy định, dạng {cam, khi_co, phai_co}. Trống là chỉ dặn
    "ALTER TABLE bai_hoc ADD COLUMN khoa TEXT NOT NULL DEFAULT ''",
    # 29/12/2026: mã của việc này trong sổ của lớp canh, để bấm thẻ muộn vẫn là đúng việc đó
    "ALTER TABLE the ADD COLUMN canh TEXT NOT NULL DEFAULT ''",
]


def dong(bo_nao: str = "") -> None:
    """Trống là đóng hết."""
    for duong in [str(_duong(bo_nao))] if bo_nao else list(_da_nang):
        for con in _da_nang.pop(duong, []):
            con.close()


def dat_goc(duong) -> Path:
    global goc
    dong()
    _da_bo.clear()
    goc = Path(duong).resolve()
    quen_viec_that()
    (goc / "bo_nao").mkdir(parents=True, exist_ok=True)
    return goc


def bay_gio() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def ma_moi() -> str:
    return secrets.token_hex(6)


class _BangBoDau(dict):
    """Mỗi chữ tính một lần rồi nhớ: một lần tìm đi qua mọi tin của mọi khách."""

    def __missing__(self, k: int) -> str:
        self[k] = "".join(x for x in unicodedata.normalize("NFD", chr(k)) if not unicodedata.combining(x))
        return self[k]


_bang_bo_dau = _BangBoDau({ord("đ"): "d"})


def bo_dau(chu: str) -> str:
    """Chữ thường, không dấu, để tìm và so từ."""
    return (chu or "").lower().translate(_bang_bo_dau)


def that(p: Path) -> Path:
    """Đường dẫn thật, để so xem có nằm trong thư mục khác không. Windows trả về dạng `\\\\?\\C:` khi đúng lúc đó thư mục đang được tạo: bỏ phần đầu ấy, kẻo tệp hợp lệ bị coi là ở nơi khác."""
    p = p.resolve()
    return Path(str(p)[4:]) if str(p).startswith("\\\\?\\") and str(p)[5:6] == ":" else p


def doi_cho(tu: Path | str, den: Path, cho: float = 1.0) -> None:
    """Dời tệp hay thư mục, đè tệp đang có. Trình quét virus hay giữ thứ vừa ghi một lát: đợi nó nhả rồi mới coi là đang mở ở chương trình khác."""
    han = time.monotonic() + cho
    while True:
        try:
            return os.replace(tu, den)
        except PermissionError:
            if time.monotonic() > han:
                raise
            time.sleep(0.02)


def viec(nha: Path) -> Path:
    """Thư mục tài liệu của một trợ lý, bằng đường dẫn thật. `cong-viec` có khi chỉ là lối nối sang chỗ người dùng thấy (`cho_de`), mà nơi nào trong Zero cũng so đường dẫn thật."""
    return that(nha / "cong-viec")


def trong_chat(duong: str) -> bool:
    """Đường dẫn, tính từ thư mục trợ lý, có nằm trong chỗ cất tệp gửi trong chat không."""
    return duong.lower().split("/")[0] in (TRONG_CHAT, TRONG_CHAT_CU)


def thu_muc_tep(bo_nao: str) -> Path:
    """Thư mục làm việc của trợ lý này. Vừa bị xoá hay đổi tên thì dựng lại rồi làm tiếp."""
    from .mang import thu_muc  # mảng nạp sau

    nha = thu_muc.nha(bo_nao)
    if not (nha / "cong-viec").is_dir():
        thu_muc.giu(bo_nao)
    return viec(nha)


_viec_that: tuple[Path, ...] | None = None


def quen_viec_that() -> None:
    global _viec_that
    _viec_that = None


def viec_that() -> tuple[Path, ...]:
    """Các thư mục tài liệu nằm ngoài thư mục dữ liệu, của mọi trợ lý."""
    global _viec_that
    if (ds := _viec_that) is None:
        from . import cho_de

        ds = _viec_that = tuple(p for so in goc.glob("du-phong/*/noi.json") if (p := cho_de.thu_muc_that(goc / "tro-ly" / so.parent.name)))
    return ds


def cua_zero(p: Path) -> bool:
    """Trong thư mục dữ liệu của Zero, hay trong thư mục tài liệu của một trợ lý."""
    return p.is_relative_to(goc) or any(p.is_relative_to(v) for v in viec_that())


def _trong_viec(p: Path) -> list[str] | None:
    """Các phần của đường dẫn tính từ thư mục tài liệu, chữ thường. None là không nằm trong trợ lý nào."""
    chu, goc_ = str(p), str(goc / "tro-ly") + os.sep
    if chu.startswith(goc_):
        return [x.lower() for x in chu[len(goc_) :].split(os.sep)[2:]]  # bỏ <mã người>/cong-viec
    if ds := viec_that():
        thap = os.path.normcase(chu)
        for v in ds:  # người dùng đổi hoa thường ở Explorer thì vẫn là thư mục đó
            if thap.startswith(os.path.normcase(v) + os.sep):
                return [x.lower() for x in chu[len(str(v)) + 1 :].split(os.sep)]
    return None


def cua_nha(p: Path) -> str:
    """Phần của máy trong thư mục trợ lý: "khoa" là trang không mở, không đổi được, "an" là chỉ không bày ra, trống là tài liệu thường."""
    if not (phan := _trong_viec(p)):
        return ""
    if (
        phan[:2] == ["_skill", "mac-dinh"]
        or phan == ["đọc tôi trước.txt"]
        or {".zero", ".claude", "claude.md", "quy-dinh.md", ".gitignore", ".gitattributes"} & set(phan)
    ):
        return "khoa"
    return "an" if phan[:1] == ["_skill"] or phan[-1:] == ["_muc-luc.md"] else ""


def cac_tep(goc_: Path) -> Iterator[os.DirEntry]:
    """Mọi tệp trong một thư mục, không theo đường tắt, bỏ thư mục máy tự sinh. Cỡ và giờ sửa có sẵn trong `stat()` của từng mục, không phải mở tệp."""
    cho = [str(goc_)]
    while cho:
        try:
            with os.scandir(cho.pop()) as muc:
                for m in muc:
                    if m.is_dir(follow_symlinks=False):
                        if m.name not in BO_QUA and not m.is_junction():
                            cho.append(m.path)
                    elif not m.is_symlink():
                        yield m
        except OSError:  # thư mục vừa bị xoá, hay không được phép xem
            continue


def chua_tai_ve(m: os.stat_result) -> bool:
    """Tệp OneDrive còn nằm trên mạng: mở ra là máy tải về."""
    return bool(getattr(m, "st_file_attributes", 0) & 0x441000)  # chỉ Windows có dấu này


def moi_bo_nao() -> list[str]:
    rac = {h["ma"] for h in doc("", "SELECT ma FROM bo_nao WHERE xoa_luc<>''")}
    return sorted(ma for p in goc.glob("bo_nao/*/so.db") if (ma := p.parent.name) not in rac)


def _duong(bo_nao: str) -> Path:
    if not bo_nao:
        return goc / "he_thong.db"
    if not re.fullmatch(r"[0-9a-z]+", bo_nao):
        raise ValueError(f"mã trợ lý không hợp lệ: {bo_nao!r}")
    return goc / "bo_nao" / bo_nao / "so.db"


def _nang(duong: Path, bo_nao: str) -> None:
    with _khoa_nang:
        if bo_nao in _da_bo:
            raise Loi("Không có trợ lý này.", ma=404)
        if str(duong) in _da_nang and duong.exists():
            return
        duong.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(duong, timeout=15, isolation_level=None, check_same_thread=False)
        try:
            con.execute("PRAGMA journal_mode=WAL")
            buoc = NANG_SO if bo_nao else NANG_HE_THONG
            for i in range(con.execute("PRAGMA user_version").fetchone()[0], len(buoc)):
                con.executescript(f"BEGIN;{buoc[i]};PRAGMA user_version={i + 1};COMMIT;")
            con.execute("CREATE TABLE IF NOT EXISTS mang(ten TEXT PRIMARY KEY, buoc INTEGER NOT NULL)")
            da = dict(con.execute("SELECT ten, buoc FROM mang"))
            for ten, ds in (
                cac_bang() if bo_nao else mang.gop("BANG_CHUNG")
            ):  # mỗi mảng đếm bước riêng nên thêm mảng không đụng số thứ tự của nhau
                for i in range(da.get(ten, 0), len(ds)):
                    con.executescript(
                        f"BEGIN;{ds[i]};INSERT INTO mang VALUES('{ten}',{i + 1}) ON CONFLICT(ten) DO UPDATE SET buoc=excluded.buoc;COMMIT;"
                    )
        except BaseException:
            con.close()
            raise
        con.close()
        _da_nang[str(duong)] = [_noi(duong)]  # luôn còn một kết nối ngỏ: đóng cái cuối là SQLite dồn sổ WAL, ghi chậm gấp ba


def cac_bang() -> list[tuple[str, list[str]]]:
    """Bảng trong sổ của một trợ lý, theo mảng, kể cả bảng của cách làm việc cũ."""
    return sorted([*so_cu.BANG.items(), *mang.gop("BANG")])


def _noi(duong: Path) -> sqlite3.Connection:
    con = sqlite3.connect(duong, timeout=15, check_same_thread=False)  # mỗi lúc chỉ một nơi cầm
    con.row_factory = sqlite3.Row
    con.executescript("PRAGMA foreign_keys=ON; PRAGMA synchronous=NORMAL;")
    con.create_function("bo_dau", 1, bo_dau, deterministic=True)
    return con


@contextmanager
def mo(bo_nao: str = ""):
    """Một lần dùng là một giao dịch, trên một kết nối không ai khác đang cầm. Trống là sổ chung của hệ thống."""
    duong = _duong(bo_nao)
    _nang(duong, bo_nao)
    ranh = _da_nang[str(duong)]
    try:
        con = ranh.pop()
    except IndexError:
        con = _noi(duong)
    try:
        with con:
            yield con
    finally:
        if _da_nang.get(str(duong)) is ranh:
            ranh.append(con)
        else:  # sổ vừa đóng trong lúc đang dùng
            con.close()


def doc(bo_nao: str, lenh: str, *tham_so) -> list[dict]:
    with mo(bo_nao) as con:
        return [dict(h) for h in con.execute(lenh, tham_so)]


def mot(bo_nao: str, lenh: str, *tham_so) -> dict | None:
    return next(iter(doc(bo_nao, lenh, *tham_so)), None)


def ghi(bo_nao: str, lenh: str, *tham_so) -> int:
    with mo(bo_nao) as con:
        return con.execute(lenh, tham_so).rowcount


def them(bo_nao: str, bang: str, /, **cot) -> None:
    ghi(bo_nao, f"INSERT INTO {bang}({','.join(cot)}) VALUES({','.join('?' * len(cot))})", *cot.values())


def sua(bo_nao: str, bang: str, ma: str, **cot) -> int:
    return ghi(bo_nao, f"UPDATE {bang} SET {','.join(f'{c}=?' for c in cot)} WHERE ma=?", *cot.values(), ma)


def bo_han(bo_nao: str, den: Path) -> None:
    """Dời cả thư mục của một trợ lý ra khỏi chỗ dùng."""
    with _khoa_nang:
        _da_bo.add(bo_nao)
    dong(bo_nao)
    try:
        doi_cho(goc / "bo_nao" / bo_nao, den, cho=3)
    except OSError:
        _da_bo.discard(bo_nao)
        raise


def thay_so(ds: dict[str, Path | None]) -> None:
    """Thay sổ của từng trợ lý (trống là sổ chung) bằng tệp khác lúc khôi phục, `None` là bỏ hẳn sổ đó. Trong lúc thay không nơi nào mở được sổ mới, nơi đang đọc dở thì đợi nó xong.
    Có chương trình khác giữ một sổ thì chưa sổ nào bị thay."""
    with _khoa_nang:
        for bo_nao in ds:
            for con in _da_nang.pop(str(_duong(bo_nao)), []):
                con.close()
        han = time.monotonic() + 15
        for bo_nao in ds:
            duong = _duong(bo_nao)
            if duong.exists():
                con = sqlite3.connect(duong, timeout=15)
                con.execute("PRAGMA wal_checkpoint(TRUNCATE)")  # dồn phần còn trong sổ WAL, rồi đóng là SQLite tự bỏ tệp đó
                con.close()
            while duong.exists() and he_may.dang_bi_giu(duong):
                if time.monotonic() > han:
                    raise Loi(
                        f"Có chương trình khác đang mở sổ {duong.name} của Zero nên chưa khôi phục, dữ liệu giữ nguyên.",
                        "Đóng chương trình đó rồi làm lại.",
                        409,
                    )
                time.sleep(0.05)
        for bo_nao, moi in ds.items():
            duong = _duong(bo_nao)
            for thua in (duong.with_name(duong.name + "-wal"), duong.with_name(duong.name + "-shm")):
                thua.unlink(missing_ok=True)
            if moi:
                duong.parent.mkdir(parents=True, exist_ok=True)
                doi_cho(moi, duong, cho=15)
                _da_bo.discard(bo_nao)
            else:
                duong.unlink(missing_ok=True)
                _da_bo.add(bo_nao)
