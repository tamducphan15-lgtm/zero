# Bộ cài cho Windows, do CAI-DAT-WINDOWS.bat gọi. Chạy lại để cập nhật phần mặc định, dữ liệu giữ nguyên.
$env:WSL_UTF8 = "1"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$Repo = Split-Path -Parent $PSScriptRoot
$Bo = "./CAI-DAT-MAC-LINUX.command"

function Dung($s) { Write-Host "`nCHƯA CÀI ĐƯỢC: $s" -ForegroundColor Yellow; exit 1 }
function Tim-Ubuntu { @(wsl.exe -l -q 2>$null | ForEach-Object { $_.Trim() } | Where-Object { $_ -like "Ubuntu*" })[0] }

Write-Host "=== CÀI TRỢ LÝ ==="
if (-not (Get-Command wsl.exe -ErrorAction SilentlyContinue)) { Dung "Windows này chưa có WSL. Cần Windows 10 bản 2004 trở lên hoặc Windows 11, hãy chạy Windows Update." }

$May = Tim-Ubuntu
if (-not $May) {
    Write-Host "Cài Ubuntu (WSL 2). Bấm Yes khi Windows hỏi quyền, rồi chờ vài phút..."
    try { Start-Process wsl.exe -ArgumentList "--install", "-d", "Ubuntu", "--no-launch" -Verb RunAs -Wait } catch { Dung "bạn chưa bấm Yes khi Windows hỏi quyền." }
    $May = Tim-Ubuntu
}
if ($May) { wsl.exe -d $May -u root -- true }
if (-not $May -or $LASTEXITCODE -ne 0) {
    Dung "Ubuntu chưa chạy được. Hãy KHỞI ĐỘNG LẠI MÁY rồi nháy đúp CAI-DAT-WINDOWS.bat lần nữa. Nếu đã khởi động lại mà vẫn vậy, máy có thể đang tắt ảo hoá (Virtualization) trong BIOS."
}

if ((wsl.exe -d $May -u root -- uname -r) -notmatch "WSL2") {
    Write-Host "Chuyển Ubuntu sang WSL 2..."
    wsl.exe --set-version $May 2
    if ($LASTEXITCODE -ne 0) { Dung "không chuyển được sang WSL 2." }
}

wsl.exe -d $May -u root --cd $Repo -- bash $Bo --chuan-bi
if ($LASTEXITCODE -ne 0) { Dung "bước chuẩn bị trong Ubuntu bị lỗi, xem dòng phía trên." }
$Nguoi = "$(wsl.exe -d $May -u root -- id -nu 1000)".Trim()
if (-not $Nguoi) { Dung "không tìm thấy người dùng trong Ubuntu." }
wsl.exe --terminate $May | Out-Null    # để người dùng mặc định mới có hiệu lực

wsl.exe -d $May -u $Nguoi --cd $Repo -- env TRONG_WINDOWS=1 bash $Bo
if ($LASTEXITCODE -ne 0) { Dung "xem dòng báo lỗi phía trên." }

$Nha = "$(wsl.exe -d $May -u $Nguoi -- printenv HOME)".Trim()
if (-not $Nha) { Dung "không tìm thấy folder của trợ lý trong Ubuntu." }
$Sh = New-Object -ComObject WScript.Shell
$Man = [Environment]::GetFolderPath("Desktop")
$L = $Sh.CreateShortcut((Join-Path $Man "Tro ly.lnk"))
$L.TargetPath = "$env:SystemRoot\System32\wsl.exe"
$L.Arguments = "-d $May -u $Nguoi --cd ~ -- $Nha/tro-ly-ai/canh-giu/mo"
$L.Save()
$L = $Sh.CreateShortcut((Join-Path $Man "Tai lieu tro ly.lnk"))
$L.TargetPath = "\\wsl.localhost\$May" + ($Nha -replace "/", "\") + "\tro-ly-ai\cong-viec"
$L.Save()
$L = $Sh.CreateShortcut((Join-Path $Man "Tha tai lieu vao day.lnk"))
$L.TargetPath = "\\wsl.localhost\$May" + ($Nha -replace "/", "\") + "\tro-ly-ai\cong-viec\_tha-vao-day"
$L.Save()
Write-Host "`nXONG. Ngoài màn hình có ba biểu tượng: 'Tro ly' để mở, 'Tha tai lieu vao day' để đưa tài liệu cho trợ lý, 'Tai lieu tro ly' để xem tệp." -ForegroundColor Green
