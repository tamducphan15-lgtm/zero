"""Gỡ Zero khỏi máy: người dùng chọn giữ hay bỏ tài liệu, phần còn lại xoá hết. Zero không tự xoá được chính nó khi đang chạy nên một lệnh đứng ngoài làm phần đó."""

import base64
import json
import os
import subprocess
from pathlib import Path

from . import cach_ly, cai_dat, cho_de, goc_zero, khoi_dong, kho, may, nhat_ky
from .loi import Loi

# Đợi Zero tắt hẳn rồi xoá theo danh sách. `rd` không đi theo lối nối, còn Remove-Item của Windows PowerShell thì có khi xoá cả thư mục ở đầu kia.
_GO_WIN = r"""
$ErrorActionPreference = 'SilentlyContinue'
$d = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([Console]::In.ReadToEnd())) | ConvertFrom-Json
foreach ($p in $d.doi) { Wait-Process -Id $p -Timeout 60 }
Add-Type -AssemblyName Microsoft.VisualBasic
function Con($p) { [IO.Directory]::Exists($p) -or [IO.File]::Exists($p) }
for ($i = 0; $i -lt 60; $i++) {
  foreach ($p in $d.noi) { if ([IO.Directory]::Exists($p)) { [IO.Directory]::Delete($p) } }
  foreach ($p in $d.rac) { if ([IO.Directory]::Exists($p)) { [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($p, 'OnlyErrorDialogs', 'SendToRecycleBin') } }
  foreach ($p in $d.xoa) {
    if ([IO.Directory]::Exists($p)) { cmd /d /c "rd /s /q `"\\?\$p`"" 2>$null | Out-Null }
    elseif ([IO.File]::Exists($p)) { [IO.File]::SetAttributes($p, 'Normal'); [IO.File]::Delete($p) }
  }
  if (-not (@($d.xoa) + @($d.rac) | Where-Object { $_ -and (Con $_) })) { break }
  Start-Sleep 1
}
foreach ($p in $d.hien) { if ([IO.Directory]::Exists($p)) { [IO.File]::SetAttributes($p, 'Directory') } }
foreach ($p in $d.trong) { if ([IO.Directory]::Exists($p)) { [IO.Directory]::Delete($p) } }
$con = @(@($d.xoa) + @($d.rac) | Where-Object { $_ -and (Con $_) })
$chu = if ($con) { $d.sot + "`n`n" + ($con -join "`n") } else { $d.xong }
if ($d.bao) { [IO.File]::WriteAllText($d.bao, $chu) } else { Add-Type -AssemblyName System.Windows.Forms; [void][Windows.Forms.MessageBox]::Show((New-Object Windows.Forms.Form -Property @{TopMost=$true}), $chu, 'Zero') }
"""
_GO_KHAC = r"""
import base64, json, os, shutil, sys, time
d = json.loads(base64.b64decode(sys.stdin.read()))
for _ in range(60):
    for p in d["noi"]:
        if os.path.islink(p): os.unlink(p)
    for p in d["xoa"] + d["rac"]:
        shutil.rmtree(p, True) if os.path.isdir(p) else os.path.exists(p) and os.unlink(p)
    if not any(map(os.path.exists, d["xoa"] + d["rac"])): break
    time.sleep(1)
for p in d["trong"]:
    try: os.rmdir(p)
    except OSError: pass
"""


DA_THU = False  # nút Gỡ Zero chỉ mở khi `ZERO_THU_GO=1 pytest bai/test_nha_zero.py` đã chạy đạt trên bản cài giả


def ke_hoach_go(bo_tai_lieu: bool) -> dict:
    """Gỡ thì đụng tới đâu: `noi` lối nối, `rac` vào Thùng rác, `xoa` xoá hẳn, `hien` thôi ẩn, `trong` thư mục rỗng thì bỏ. Chỉ gồm thứ mang đúng dấu của Zero."""
    goc, cac = may.goc_zero(), [(p, that) for p, that in goc_zero.tai_lieu() if cho_de.ma_o(that) == p.name]
    may_giu = [
        x
        for _, that in cac
        for x in (that / cho_de.DAU, that / ".claude", that / "CLAUDE.md", that / "_skill" / "mac-dinh", that / cho_de.DOC_TRUOC)
    ]
    bo = [t for _, t in cac]
    return {
        "noi": [p / "cong-viec" for p in (kho.goc / "tro-ly").glob("*") if may.la_loi_noi(p / "cong-viec")],
        "rac": bo if bo_tai_lieu else [],
        "xoa": [
            *([] if bo_tai_lieu else may_giu),
            may.MA,
            kho.goc,
            *([goc / may.HE_THONG / "tam", goc / goc_zero.DOC_TRUOC] if goc else []),
        ],
        "hien": [] if bo_tai_lieu else [t / "_skill" for t in bo],
        "trong": [*([goc / may.HE_THONG, goc] if goc else [may.MA.parent]), *dict.fromkeys(t.parent for t in bo if t.parent != goc)],
    }


def go_sach(bo_tai_lieu: bool) -> None:
    """Gỡ Zero khỏi máy. Lối tắt và vùng khoá kín gỡ ngay ở đây, còn thư mục thì một lệnh đứng ngoài xoá sau khi Zero tắt."""
    if not goc_zero.ban_cai():
        raise Loi("Zero này đang chạy thẳng từ kho mã nên không có nút gỡ.", "Xoá thư mục mã bằng tay.", 409)
    if not bo_tai_lieu and (
        con := [
            b["ten"]
            for p in (kho.goc / "tro-ly").glob("*")
            if not cho_de.thu_muc_that(p)
            and (b := kho.mot("", "SELECT b.ten FROM tl_nha n JOIN bo_nao b ON b.ma=n.bo_nao WHERE n.cho=? AND b.xoa_luc=''", p.name))
        ]
    ):
        raise Loi(
            f"Tài liệu của {con[0]} còn nằm trong phần của máy, gỡ là mất theo.",
            "Vào Cài đặt, mục Tài liệu của Zero, bấm Dời ra đây. Xong rồi gỡ.",
            409,
        )
    ke = ke_hoach_go(bo_tai_lieu)
    if any(p in (Path(p.anchor), Path.home()) for p in (*ke["rac"], *ke["xoa"])):
        raise Loi("Zero đang nằm ở chỗ không tự xoá được.", "Xoá thư mục he-thong bằng tay.", 409)
    for p in cai_dat.bieu_tuong(may.MA):
        cho_de.xoa_cay(p) if p.is_dir() else p.unlink(missing_ok=True)
    may.dat_mo_cung(False, 0, kho.goc)
    for nha in (kho.goc / "tro-ly").glob("*"):
        cach_ly.bo(cho_de.thu_muc_that(nha) or nha / "cong-viec")
    nhat_ky.ghi("", "Gỡ Zero", "bỏ cả tài liệu" if bo_tai_lieu else "giữ tài liệu")
    con = list(dict.fromkeys(str(t.parent) for _, t in goc_zero.tai_lieu()))
    viec = {k: [str(p) for p in v] for k, v in ke.items()} | {
        "doi": [os.getpid()],
        "bao": os.environ.get("ZERO_HIEN_CHU", ""),
        "sot": "Zero đã gỡ gần hết. Còn mấy thứ sau đang có chương trình giữ, khởi động lại máy rồi xoá tay:",
        "xong": "Đã gỡ Zero."
        + (" Tài liệu đang ở Thùng rác." if bo_tai_lieu else f" Tài liệu của bạn vẫn ở {', '.join(con)}." if con else ""),
    }
    lenh = (
        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-EncodedCommand", base64.b64encode(_GO_WIN.encode("utf-16-le")).decode()]
        if may.WIN
        else ["/usr/bin/env", "python3", "-c", _GO_KHAC]
    )
    tam = str(Path(os.environ["LOCALAPPDATA"]) / "Temp") if may.WIN else "/tmp"  # chỗ tạm của Zero cũng sắp bị xoá
    p = subprocess.Popen(
        lenh,
        cwd=Path.home().anchor,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=may.AN,
        env=os.environ | dict.fromkeys(("TEMP", "TMP", "TMPDIR"), tam),
        **may.NHOM,
    )
    p.stdin.write(base64.b64encode(json.dumps(viec).encode()))
    p.stdin.close()
    khoi_dong.tat()
