"""Một lệnh máy xoá thứ gì ở ngoài thư mục làm việc và thư mục tạm. Đọc lệnh như máy đọc: tách từng lệnh con, theo `cd` và biến, rồi chỉ xét đường dẫn mà lệnh xoá nhận.
Xét cả câu lệnh như một chuỗi chữ thì `tr '\\n' ' '`, `sed 's/a/b/'`, `awk '$1 ~ /x/'` đều trông như đường dẫn gốc."""

import ntpath
import os
import re
import shlex
import tempfile
from pathlib import Path

from . import kho

_CO_XOA = re.compile(
    r"(?:^|[\s;&|(){}`\"'/])(?:rm|rmdir|rd|del|erase|unlink|shred|remove-item|ri|format)(?:\.exe)?\s|(?:rmtree|os\.(?:remove|removedirs)|(?<!\w)(?:unlink|rm|rmdir)(?:Sync)?|::delete)\(|\s-delete\b|[\"'](?:rm|rmdir|del|rd)[\"']\s*,",
    re.I,
)
_TU_XOA = {"rm", "rmdir", "rd", "del", "erase", "unlink", "shred", "remove-item", "ri"}
_CHI_CHU = {
    "echo",
    "printf",
    "grep",
    "egrep",
    "rg",
    "sed",
    "awk",
    "gawk",
    "tr",
    "cut",
    "cat",
    "head",
    "tail",
    "sort",
    "uniq",
    "wc",
    "ls",
    "#",
}  # chỉ đọc hay in chữ: có chữ `rm` trong đó cũng không xoá gì
_MAU_DAU = {"grep", "egrep", "rg", "sed", "awk", "gawk", "tr"}  # tham số đầu là mẫu tìm, không phải đường dẫn
_CMD = {"cmd", "powershell", "pwsh"}
_VO = {"bash", "sh", "zsh", "eval", "trap", "xargs", "wsl", *_CMD}
_BOC = {"timeout", "env", "nice", "winpty", "start"}  # chạy hộ một lệnh khác
_BIEN = re.compile(r"\$\{?(?:env:)?(\w+)(?::?[-=?+][^}]*)?\}?|%(\w{4,})%", re.I)
_CHU = re.compile(r"[rbf]*(\"\"\"|'''|[\"'`])((?:\\.|(?!\1).)*)\1", re.S | re.I)  # một chuỗi chữ trong mã
_GOI_XOA = re.compile(r"(?:rmtree|os\.(?:remove|removedirs)|(?<!\w)(?:unlink|rm|rmdir)(?:Sync)?|::delete)\(", re.I)
_XOA_CHU = re.compile(
    _GOI_XOA.pattern + r"\s*r?([\"'])([^\"'{}]+)\1|Path\(\s*r?([\"'])([^\"'{}]+)\3\s*\)\.(?:unlink|rmdir)\(", re.I
)  # tên ghi thẳng ngay trong lời gọi
_TUYET_DOI = re.compile(
    r"[a-z]:[\\/]|~(?:[\\/]|$)|\.\.(?:[\\/]|$)|/[a-z](?:/|$)|/(?:users|home|windows|program|etc|usr|var|opt|mnt|root)\b", re.I
)
_HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*([\"']?)(\w+)\1([^\n]*)\n(.*?)\n[ \t]*\2(?=\n|$)", re.S)


def ngoai(lenh: str, cwd: Path) -> list[str]:
    """Các đường dẫn ở ngoài mà lệnh này xoá. Trống là không xoá gì ngoài."""
    if not _CO_XOA.search(lenh + " "):
        return []
    x = _Xet(cwd)
    x.xem(lenh)
    return list(dict.fromkeys(x.thay))


class _Xet:
    def __init__(self, cwd: Path):
        tam = [tempfile.gettempdir(), *(os.environ.get(k, "") for k in ("TEMP", "TMP"))]
        self.trong = {ntpath.normpath(str(p)).lower() for goc in (cwd, *tam) if str(goc) for p in (goc, kho.that(Path(goc)))}
        self.dang, self.truoc = str(cwd), str(cwd)  # `cd` tới đâu rồi
        self.bien: dict[str, list[str]] = {}
        self.thay: list[str] = []

    # ---------- một đường dẫn ----------
    def that(self, d: str) -> str:
        d = d.replace("\\", "/")
        if d.startswith("~"):
            d = str(Path.home()) + d[1:] if d[1:2] in ("", "/") else d
        elif m := re.match(r"/([a-z])(?=/|$)", d, re.I):
            d = f"{m[1].upper()}:/{d[3:]}"
        elif re.match(r"/tmp(?=/|$)", d):
            d = tempfile.gettempdir() + d[4:]
        elif d.startswith("/"):
            return ntpath.normpath(d)
        elif re.match(r"[a-z]:(?!/)", d, re.I):
            d = d[:2] + "/" + d[2:]
        return ntpath.normpath(ntpath.join(self.dang, d))

    def xet(self, d: str) -> None:
        that = self.that(d)
        try:
            cac = (that, str(kho.that(Path(that)))) if re.match(r"[a-z]:", that, re.I) else (that,)  # OneDrive hay nằm sau một lối tắt
        except OSError:
            cac = (that,)
        if not any(c.lower() == g or c.lower().startswith(g + "\\") for c in cac for g in self.trong):
            self.thay.append(that)

    def mo_bien(self, chu: str, sau: int = 0) -> list[str]:
        """Chữ này sau khi thay biến. Biến lặp `for` thì ra từng giá trị."""
        for m in _BIEN.finditer(chu):
            ten = m[1] or m[2]
            gia = (
                self.bien.get(ten.lower())
                or ({"pwd": [self.dang], "home": [str(Path.home())]}.get(ten.lower()))
                or ([os.environ[ten.upper()]] if ten.upper() in os.environ else None)
            )
            if gia and sau < 4:
                return [r for g in gia[:20] for r in self.mo_bien(chu[: m.start()] + g + chu[m.end() :], sau + 1)]
        return [chu]

    def xet_chu(self, chu: str) -> None:
        """Một tham số của lệnh xoá. Có lệnh lồng thì xét từng mẩu của nó."""
        for c in self.mo_bien(chu):
            for mau in re.split(r"[\s\"'`(){};|&$]+", c) if re.search(r"\$\(|`", c) else [c]:
                if mau := mau.split("=", 1)[-1] if mau.startswith("-") and "=" in mau else "" if mau.startswith("-") else mau:
                    self.xet(mau)

    # ---------- mã nằm trong lệnh ----------
    def xem_ma(self, ma: str) -> None:
        """Python, node: lệnh xoá nào cũng ghi thẳng tên thì chỉ xét các tên đó, không thì mọi đường dẫn tuyệt đối trong mã đều đáng ngờ."""
        chu = [m[2].replace("\\\\", "\\") for m in _CHU.finditer(ma)]
        for c in chu:
            if " " in c and _CO_XOA.search(c):  # os.system("rm -rf ...")
                self.xem(c)
        ten, goi = (
            [m[2] or m[4] for m in _XOA_CHU.finditer(ma)],
            len(_GOI_XOA.findall(ma)) + len(re.findall(r"[\"'](?:rm|rmdir|del|rd|unlink)[\"']\s*,|\bunlink\s", ma)),
        )
        if len(ten) < goi or goi and "chdir" in ma:
            ten += [c for c in chu if _TUYET_DOI.match(c)]
            if re.search(r"path\.home|homedir|environ\W+(?:get\W+)?(?!te?mp)\w", ma, re.I):
                ten.append("~")
        for t in ten:
            self.xet_chu(t.replace("\\\\", "\\"))

    # ---------- lệnh vỏ ----------
    def xem(self, lenh: str, cmd: bool = False) -> None:
        def lay_ra(m: re.Match) -> str:
            dong = lenh[lenh.rfind("\n", 0, m.start()) + 1 : m.start()] + m[3]
            if re.search(r"\.(?:sh|ps1|bat|cmd)\b|\b(?:bash|sh|powershell|pwsh|cmd)\b", dong, re.I):
                self.xem(m[4])
            elif not re.search(r"\.(?:md|txt|html?|css|svg|csv|json)\b", dong, re.I):
                self.xem_ma(m[4])
            return m[3]

        lenh = _HEREDOC.sub(lay_ra, lenh)
        if cmd:
            lenh = lenh.replace("\\", "/")
            if "::delete(" in lenh.lower():
                self.xem_ma(lenh)
        try:
            tach = shlex.shlex(re.sub(r"\\\r?\n", " ", lenh.replace("\r\n", "\n")), posix=True, punctuation_chars=";|&()<>\n")
            tach.whitespace, tach.whitespace_split, tach.commenters = " \t", True, ""
            tu = list(tach)
        except ValueError:  # ngoặc kép lẻ, không tách được: mọi đường dẫn tuyệt đối trong lệnh đều đáng ngờ
            for t in re.findall(r"[^\s\"'=;|&()<>]+", lenh):
                if _TUYET_DOI.match(t) or _TUYET_DOI.match(self.mo_bien(t)[0]):
                    self.xet_chu(t)
            return
        lenh_nay, ong, cho_vo, i = [], [], [], 0
        while i < len(tu):
            t = tu[i]
            i += 1
            if t.endswith("$") and tu[i : i + 1] and tu[i][0] == "(":  # $( ... ) là một phần của tham số
                sau, t = 0, t
                while i < len(tu):
                    sau += tu[i].count("(") - tu[i].count(")") if set(tu[i]) <= set("();|&<>\n") else 0
                    t += " " + tu[i] if t[-1] != "$" else tu[i]
                    i += 1
                    if sau <= 0:
                        break
                lenh_nay.append(t)
            elif set(t) <= set("<>&") and set(t) & set("<>"):
                i += 1  # chỗ ghi ra, đọc vào của lệnh, không phải tham số
            elif set(t) <= set(";|&()\n"):
                self.mot_lenh(lenh_nay, ong, cmd)
                ong = [*ong, lenh_nay] if t == "|" else []
                lenh_nay = []
                for k in t:
                    if k == "(":
                        cho_vo.append(self.dang)
                    elif k == ")" and cho_vo:
                        self.dang = cho_vo.pop()
            else:
                lenh_nay.append(t)
        self.mot_lenh(lenh_nay, ong, cmd)

    def mot_lenh(self, tu: list[str], ong: list[list[str]], cmd: bool) -> None:
        """`ong`: các lệnh đứng trước trong cùng một đường ống."""
        while tu and (m := re.match(r"(\w+)=(.*)", tu[0], re.S)):
            self.bien[m[1].lower()] = self.mo_bien(m[2])
            tu = tu[1:]
        while tu and tu[0].lower() in {
            "{",
            "}",
            "do",
            "then",
            "else",
            "if",
            "elif",
            "while",
            "until",
            "!",
            "time",
            "sudo",
            "exec",
            "command",
            "nohup",
            "&",
            "export",
            "local",
            "set",
        }:
            tu = tu[1:]
            if tu and (m := re.match(r"(\w+)=(.*)", tu[0], re.S)):
                return self.mot_lenh(tu, ong, cmd)
        tu = tu[: tu.index("#")] if "#" in tu else tu  # lời ghi chú ở cuối dòng
        if not tu:
            return
        ten = re.sub(r"\.exe$", "", tu[0].replace("\\", "/").rsplit("/", 1)[-1].lower())
        if ten in _BOC and (
            con := next((i for i, t in enumerate(tu[1:], 1) if t.lower() in _CHI_CHU | _VO | _TU_XOA | {"find"} or _GOI_XOA.search(t)), 0)
        ):
            self.mot_lenh(tu[con:], ong, cmd)
        elif m := cmd and re.match(r"\$(\w+) ?= ?(.*)", " ".join(tu), re.S):
            self.bien[m[1].lower()] = self.mo_bien(m[2])
        elif ten in ("for", "foreach") and "in" in tu:
            self.bien[tu[1].strip("$").lower()] = [r for t in tu[tu.index("in") + 1 :] for r in self.mo_bien(t)]
        elif "read" in tu[:2]:
            for t in tu[tu.index("read") + 1 :]:
                self.bien[t.lower()] = self.vao_ong(ong) or ["."]
        elif ten in ("cd", "chdir", "pushd", "popd", "set-location", "sl"):
            toi = [t for t in tu[1:] if not re.fullmatch(r"-\w+|/d", t, re.I) or t.lower() == "/d" and len(tu) == 2]
            self.truoc, self.dang = (
                self.dang,
                self.truoc if tu[1:] == ["-"] or ten == "popd" else self.that(self.mo_bien(toi[0])[0] if toi else "~"),
            )
        elif ten in _CHI_CHU or ten.startswith("#"):
            return
        elif ten in _CMD and len(tu) > 1:
            self.xem(
                " ".join(t for t in tu[1:] if not re.fullmatch(r"-\w+|/{1,2}[a-z]", t, re.I) or t.lower() in ("-recurse", "-force")),
                cmd=True,
            )
        elif ten in _VO and any(" " in t and _CO_XOA.search(t) for t in tu):
            for t in tu[1:]:
                self.xem(t)
            for t in self.vao_ong(ong):
                self.xet_chu(t)
        elif ten in ("mv", "move"):  # dời vào đây rồi xoá cũng là mất ở chỗ cũ
            for t in tu[1:-1]:
                self.xet_chu(t)
        elif ten != "find" and any(_GOI_XOA.search(t) or " " in t and _CO_XOA.search(t) for t in tu):
            for t in tu:
                self.xem_ma(self.mo_bien(t)[0])
        elif (
            _TU_XOA & {re.sub(r"\.exe$", "", t.lower().rsplit("/", 1)[-1]) for t in tu}
            or "-delete" in tu
            or ten == "format"
            or ten == "find"
            and _CO_XOA.search(" ".join(tu))
        ):
            for t in [*tu[1:], *self.vao_ong(ong)]:
                if (
                    not (re.fullmatch(r"/{1,2}[a-z]", t, re.I) and (cmd or ten in ("del", "rd", "erase")))
                    and t.lower() not in _TU_XOA
                    and not re.fullmatch(r"[{}+;]+|\$_(?:\.\w+)?", t)
                ):
                    self.xet_chu(t)

    def vao_ong(self, ong: list[list[str]]) -> list[str]:
        ra = []
        for tu in ong:
            thuong, ten = [t for t in tu[1:] if not t.startswith("-")], tu[0].lower() if tu else ""
            ra += [r for t in thuong[1 if ten in _MAU_DAU else 0 :] for r in self.mo_bien(t)]
        return ra
