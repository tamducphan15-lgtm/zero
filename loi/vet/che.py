"""Hàm che dùng chung (lát 1.8, C8.3, C8.5, C10.4): che khoá, mật khẩu và số nhạy cảm trước khi chữ được ghi, được
trả ra, hay được gửi tới model. Vết, nhật ký, thẻ, tin báo và chữ sắp gửi model đều gọi đúng hàm `che` này.

- `che(chu, dich="luu")`: chữ ra chữ. Khoá API, token bot, JWT, thanh Bearer, mật khẩu trong chuỗi kết nối và trong
  địa chỉ, ô viết kiểu `ten=gia_tri` mang tên khoá, mật khẩu người dùng dán kèm chữ "mật khẩu", "password", "pass",
  "mk", khối khoá riêng dạng PEM: đích nào cũng che. Số nhạy cảm theo ĐÍCH của chữ (câu 236), bên gọi nói rõ đích:
  - `luu` (mặc định: vết, nhật ký, tin báo, thẻ): che số thẻ, số tài khoản ngân hàng, số căn cước, số điện thoại.
    Số điện thoại che trắng, không để lại số nào.
  - `gui_model` (chữ sắp gửi tới model, hoặc gọi `che_gui_model`): che số thẻ, số tài khoản ngân hàng, số căn cước;
    số điện thoại để nguyên, vì model cần để tìm khách, đặt lịch, nhắn tin.
  Không có đích nào bỏ che số thẻ, tài khoản, căn cước; đích lạ thì che hết cả đoạn.
- Số tài khoản ngân hàng không có phép kiểm như số thẻ, nên chỉ bắt khi đứng sau chữ báo trước ("stk", "số tài khoản",
  "số tk", "tài khoản", "account number", "chuyển khoản", có hay không dấu), cách nhiều nhất sáu chữ không mang số, dài
  6 tới 19 số. Bắt nhầm được: mã đơn, số điện thoại hay mã bất kỳ toàn số đứng sau các chữ đó ("tài khoản Zalo
  0912..."). Bắt sót: số tài khoản dán trơ trọi, hay đứng sau chữ khác ("ck", tên ngân hàng không kèm chữ báo).
- Ô mang tên khoá (`password`, `pwd`, `mat_khau`, `api_key`...) che tới HẾT DÒNG, vì mật khẩu có thể nhiều chữ (điểm
  L7). Hai chỗ giá trị có đầu mút rõ thì chỉ che giá trị: ô nằm trong địa chỉ (đứng sau `?` hay `&`, dừng ở `&`), và
  giá trị nằm trong nháy. Bắt nhầm được: phần chữ thường đứng sau ô trên cùng dòng ("token: 1200 vào, 300 ra").
- Số thẻ: 15 tới 19 số liền hay chen một dấu cách, gạch; hoặc 13 tới 19 số theo nhóm bốn số (và kiểu 4-6-5) chen
  chấm, gạch, tới ba dấu trắng. Chỉ che khi đúng phép kiểm số thẻ. Bắt nhầm được: dãy mã chia nhóm bốn số tình cờ
  đúng phép kiểm.
- Số điện thoại: `0`, `84`, `+84` rồi 9 số (số bàn: đầu 2, 10 số) viết liền; hoặc bắt đầu bằng `0` hay `+84`, chia
  nhóm từ hai số trở lên bằng một dấu cách hay một dấu chấm. Bắt nhầm được: mã bắt đầu bằng 0 chia nhóm đúng số chữ
  số đó. Bắt sót: viết có gạch, có ngoặc, `84` không dấu cộng mà chia nhóm (trông như số tiền 84 tỷ).
- Số chứng minh 9 số chỉ bắt khi đứng sau chữ báo trước ("cmnd", "cmtnd", "chứng minh", "chứng minh nhân dân",
  "chứng minh thư", có hay không dấu), cách nhiều nhất bốn chữ không mang số, viết liền. Bắt nhầm được: dãy đúng 9
  số sau chữ "chứng minh" theo nghĩa thường ("chứng minh doanh thu 150000000"). Bắt sót: 9 số dán trơ trọi (có thể
  là số tiền, mã đơn).
- `che_cay(gt)`: dữ liệu lồng nhau (kết quả của ứng dụng, lỗi lồng trong lỗi). Trả bản mới, không sửa dữ liệu gốc;
  ô mang tên khoá (`access_token`, `app_secret`, `mat_khau`...) thì che cả giá trị.
- `che_loi(loi)`: một lỗi và chuỗi lỗi gốc của nó, thành chữ đã che.
- `LocNhatKy`: bộ lọc cho `logging`, che lời, tham số và vết lỗi của từng dòng nhật ký.

Hàm che lỗi thì che hết cả đoạn (`CHE_HET`): không bao giờ trả chữ chưa che. Che hai lần ra như che một lần. Mã bản
ghi (`viec_` kèm 26 chữ), vân tay 64 chữ số và giờ mili giây không bị đụng. Mật khẩu dán trơ trọi, không có chữ nào
báo trước, thì không mẫu nào nhận ra được: đó là giới hạn của cách che theo mẫu, lọc là lớp hỗ trợ (C8.5). Cũng
vậy với mã OTP, mã PIN, số tài khoản, số chứng minh 9 số dán trơ trọi (bản sửa 5 nhận là còn hở).
"""

import logging
import re

DA_CHE = "[đã che]"
CHE_HET = "[đã che cả đoạn]"
TRAN_TANG = 12  # cây sâu hơn số tầng này, hay tự trỏ vào mình, thì che hết nhánh đó

_KHOA = re.compile(
    r"(?<![A-Za-z0-9_-])(?:"
    r"sk-[A-Za-z0-9_-]{10,}|xai-[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{10,}|gh[pousr]_[A-Za-z0-9]{10,}"
    r"|github_pat_[A-Za-z0-9_]{10,}|AIza[A-Za-z0-9_-]{30,}|hf_[A-Za-z0-9]{10,}|tvly-[A-Za-z0-9]{10,}"
    r"|xox[abposr]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|EAA[A-Za-z0-9]{20,}|ya29\.[A-Za-z0-9_.-]{10,}"
    r")(?![A-Za-z0-9_-])")
_JWT = re.compile(r"eyJ[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_=-]{4,}){0,2}")
_BOT = re.compile(r"(?<![0-9A-Za-z_])(?:bot)?\d{8,10}:[A-Za-z0-9_-]{30,}")
_DA = r"(?!\s*\[đã che)"  # chỗ đã che rồi thì không che chồng lên
_THANH = re.compile(r"(?i)\b(authorization[\"']?\s*[:=]\s*[\"']?)" + _DA + r"(?:[A-Za-z][\w.+-]*[ \t]+)?[^\s\"',;]+")
_BEARER = re.compile(r"(?i)\b(bearer[ \t]+)" + _DA + r"[A-Za-z0-9._~+/=-]{8,}")
_NOI = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://[^:/\s@]+:)" + _DA + r"[^@\s/]+(@)")
_TEN_O = (r"[A-Za-z0-9_-]*(?:token|secret|passwor[dt]|passwd|pwd|api[_-]?key|apikey|cookie|mat_?khau|khoa_api"
          r"|khoa_bi_mat|private[_-]?key|session[_-]?id)")
_GIA_TRI = _DA + r"(?:\"[^\"]*\"|'[^']*'|[^\n]+)"  # trong nháy thì hết nháy, không thì tới hết dòng (điểm L7)
_O = re.compile(r"(?i)(?<![A-Za-z0-9])(" + _TEN_O + r"[\"']?\s*[:=]\s*)" + _GIA_TRI)
_O_DIA_CHI = re.compile(r"(?i)(?<=[?&])(" + _TEN_O + r"=)" + _DA + r"[^\s&#\"']+")  # ô trong địa chỉ: dừng ở dấu và
_PEM = re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----.*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY-----|\Z)", re.S)
_MAT_KHAU = re.compile(
    r"(?i)(?<![A-Za-z0-9_])((?:mật khẩu|mat khau|password|passcode|pass|pwd|mk)"
    r"(?:[ \t]+(?!là\b|la\b|is\b)[^\s:=]{1,20}){0,3}"  # vài chữ chen giữa: "của em", "wifi"
    r"(?:[ \t]*[:=][ \t]*|[ \t]+(?:là|la|is)[ \t]*:?[ \t]*))" + _DA + r"[^\n]+")  # che tới hết dòng
_COOKIE = re.compile(r"(?i)\b((?:set-)?cookie[\"']?[ \t]*[:=][ \t]*)" + _DA + r"[^\n]+")  # cả dòng cookie
_SO_THE = re.compile(r"(?<![0-9A-Za-z_])\d(?:[ -]?\d){14,18}(?![0-9A-Za-z_])")
_NGAT = r"(?:[ \t]{1,3}|[.\-])"  # dấu chen giữa các nhóm số của số thẻ: chấm, gạch, tới ba dấu trắng
_SO_THE_NHOM = re.compile(r"(?<![0-9A-Za-z_])(?:\d{4}(?:" + _NGAT + r"\d{4}){2,3}(?:" + _NGAT + r"\d{1,3})?"
                          r"|\d{4}" + _NGAT + r"\d{6}" + _NGAT + r"\d{5})(?![0-9A-Za-z_])")
_CAN_CUOC = re.compile(r"(?<![0-9A-Za-z_+])\d{12}(?![0-9A-Za-z_])")  # sau dấu cộng là số điện thoại có mã nước
_CHUNG_MINH = re.compile(
    r"(?i)(?<![A-Za-z0-9_])((?:cmnd|cmtnd|ch(?:ứng minh|ung minh)(?: nhân dân| nhan dan| thư| thu)?)"
    r"(?:[ \t]+[^\s\d]{1,20}){0,4}[ \t]*[:=\-]?[ \t]*)"
    r"\d{9}(?![0-9A-Za-z_])")
_DIEN_THOAI = re.compile(r"(?<![0-9A-Za-z_+])(?:\+84[ .]?|84|0)(?:2\d{9}|\d{9})(?![0-9A-Za-z_])")
_DIEN_THOAI_NHOM = re.compile(  # viết chia nhóm bằng dấu cách hay dấu chấm; `_dien_thoai_nhom` đếm số chữ số
    r"(?<![0-9A-Za-z_+.,:/\-])(?:\+84[ .]?|0)(\d{2,4}(?:[ .]\d{2,7}){1,4})(?![0-9A-Za-z_])")
DT_DA_CHE = "[đã che: số điện thoại]"
_TAI_KHOAN = re.compile(
    r"(?i)(?<![A-Za-z0-9_])((?:stk|số tài khoản|so tai khoan|số tk|so tk|tài khoản|tai khoan|account(?: number| no\.?)?"
    r"|chuyển khoản|chuyen khoan)(?:[ \t]+[^\s\d]{1,20}){0,6}[ \t]*[:=\-]?[ \t]*)\d(?:[ .\-]?\d){5,18}(?![0-9A-Za-z_])")
DICH = ("luu", "gui_model")  # đích của chữ: cất lại (vết, nhật ký, tin báo, thẻ), hay gửi tới model
_O_LA_KHOA = re.compile(r"(?i)^(?:" + _TEN_O + r"|authorization|mat[ _]?khau|mật khẩu|password|pass|mk)$")


def _dung_luhn(so: str) -> bool:
    tong = 0
    for i, c in enumerate(reversed(so)):
        n = int(c) * (2 if i % 2 else 1)
        tong += n - 9 if n > 9 else n
    return tong % 10 == 0


def _the(m: re.Match) -> str:
    so = re.sub(r"\D", "", m.group(0))
    return "[đã che: số thẻ]" if 13 <= len(so) <= 19 and _dung_luhn(so) else m.group(0)


def _dien_thoai_nhom(m: re.Match) -> str:
    """Các nhóm đầu gộp đủ 9 số (số bàn, đầu 2: 10 số) thì che phần đó, nhóm thừa phía sau để nguyên."""
    manh = re.split(r"([ .])", m.group(1))  # nhóm số, dấu chen, nhóm số...
    can, co = (10 if manh[0][0] == "2" else 9), 0
    for i in range(0, len(manh), 2):
        co += len(manh[i])
        if i and co == can:
            return DT_DA_CHE + "".join(manh[i + 1:])
        if co >= can:
            break
    return m.group(0)


def _che_chu(chu: str, dich: str) -> str:
    chu = _PEM.sub("[đã che: khoá riêng]", chu)
    chu = _NOI.sub(lambda m: m.group(1) + DA_CHE + m.group(2), chu)
    chu = _THANH.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _BEARER.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _JWT.sub(DA_CHE, chu)
    chu = _KHOA.sub(DA_CHE, chu)
    chu = _BOT.sub(DA_CHE, chu)
    chu = _COOKIE.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _O_DIA_CHI.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _O.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _MAT_KHAU.sub(lambda m: m.group(1) + DA_CHE, chu)
    chu = _SO_THE.sub(_the, chu)
    chu = _SO_THE_NHOM.sub(_the, chu)
    chu = _TAI_KHOAN.sub(lambda m: m.group(1) + "[đã che: số tài khoản]", chu)
    chu = _CAN_CUOC.sub("[đã che: số định danh]", chu)
    chu = _CHUNG_MINH.sub(lambda m: m.group(1) + "[đã che: số định danh]", chu)
    if dich != "gui_model":  # câu 236: chỉ số điện thoại được tới model; đích luu che trắng, không để lại số nào
        chu = _DIEN_THOAI.sub(DT_DA_CHE, chu)
        chu = _DIEN_THOAI_NHOM.sub(_dien_thoai_nhom, chu)
    return chu


def che(chu, *, dich: str = "luu") -> str:
    """Chữ đã che cho một đích trong `DICH`. Đầu vào không phải chữ, đích lạ, hay bộ che hỏng thì trả `CHE_HET`."""
    try:
        if type(chu) is not str or type(dich) is not str or dich not in DICH:
            return CHE_HET
        return _che_chu(chu, dich)
    except Exception:  # bộ che hỏng vì bất cứ lý do gì: che trắng, không để lọt chữ chưa che
        return CHE_HET


def che_gui_model(chu) -> str:
    """Chữ sắp gửi tới model: khoá, mật khẩu, số thẻ, số tài khoản, số căn cước bị che; số điện thoại còn nguyên."""
    return che(chu, dich="gui_model")


def _cay(gt, dich: str, tang: int, dang_di: tuple):
    if gt is None or type(gt) in (bool, int, float):
        return gt
    if isinstance(gt, str):
        return che(gt, dich=dich)
    if tang >= TRAN_TANG or id(gt) in dang_di:
        return CHE_HET
    di = dang_di + (id(gt),)
    if isinstance(gt, dict):
        return {k if type(k) in (bool, int, float) else che(str(k), dich=dich):
                DA_CHE if isinstance(k, str) and _O_LA_KHOA.match(k.strip()) and v is not None
                else _cay(v, dich, tang + 1, di) for k, v in gt.items()}
    if isinstance(gt, (list, tuple)):
        return type(gt)(_cay(x, dich, tang + 1, di) for x in gt) if type(gt) in (list, tuple) else [
            _cay(x, dich, tang + 1, di) for x in gt]
    if isinstance(gt, BaseException):
        return che_loi(gt, dich=dich)
    return che(str(gt), dich=dich)


def che_cay(gt, *, dich: str = "luu"):
    """Bản đã che của một cây dữ liệu (từ điển, danh sách, chữ, số, lỗi). Không sửa dữ liệu gốc."""
    try:
        return _cay(gt, dich, 0, ())
    except Exception:
        return CHE_HET


def che_loi(loi: BaseException, *, dich: str = "luu") -> str:
    """Một lỗi thành chữ đã che, kèm các lỗi gốc lồng bên trong (`raise ... from ...`), nhiều nhất 8 tầng."""
    try:
        doan, dang_xet, da_qua = [], loi, set()
        while isinstance(dang_xet, BaseException) and id(dang_xet) not in da_qua and len(doan) < 8:
            da_qua.add(id(dang_xet))
            doan.append(f"{type(dang_xet).__name__}: {dang_xet}")
            dang_xet = dang_xet.__cause__ or dang_xet.__context__
        return che(" <- ".join(doan), dich=dich)
    except Exception:
        return CHE_HET


class LocNhatKy(logging.Filter):
    """Gắn vào bộ ghi nhật ký (`handler.addFilter(LocNhatKy())`): dòng nào cũng qua `che` trước khi rời tiến trình.
    Lời và tham số được ghép rồi che thành một chữ; vết lỗi và vết ngăn xếp cũng che."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            loi = record.getMessage()
        except Exception:
            loi = None  # lời và tham số không ghép được: `che` trả che hết
        record.msg, record.args = che(loi), None
        if record.exc_info:
            record.exc_text = che(logging.Formatter().formatException(record.exc_info))
        elif record.exc_text:
            record.exc_text = che(record.exc_text)
        if record.stack_info:
            record.stack_info = che(record.stack_info)
        return True
