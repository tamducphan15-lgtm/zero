# Cài Zero trên Windows. Mở PowerShell rồi dán một dòng:
#   irm https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.ps1 | iex
# Tự cài Git và uv nếu máy chưa có, lấy Zero về, tạo biểu tượng trên màn hình rồi mở. Không cần quyền quản trị. Chạy lại lúc nào cũng được, dữ liệu giữ nguyên.
# Mọi thứ nằm trong một thư mục Zero: ngoài cùng là tài liệu, phần của máy ở he-thong. Đặt sẵn biến ZERO_NHA là thư mục đó thì không hỏi.
& {
  $ErrorActionPreference = 'Stop'
  $Kho = if ($env:ZERO_KHO) { $env:ZERO_KHO } else { 'https://github.com/tamducphan15-lgtm/zero.git' }
  function Noi($chu) { Write-Host "  $chu" -ForegroundColor DarkYellow }
  function Lam-Moi-Path { $env:Path = (@([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'), "$env:USERPROFILE\.local\bin", "$env:ProgramFiles\Git\cmd", "$env:LOCALAPPDATA\Programs\Git\cmd", $env:Path) -join ';' -split ';' | Where-Object { $_ } | Select-Object -Unique) -join ';' }
  function Kiem($viec) { if ($LASTEXITCODE -ne 0) { throw "$viec không xong (mã $LASTEXITCODE). Kiểm tra mạng rồi chạy lại dòng lệnh vừa rồi." } }
  function Tren-Mang($p) { foreach ($g in $env:OneDrive, $env:OneDriveConsumer, $env:OneDriveCommercial) { if ($g -and "$p\".StartsWith("$($g.TrimEnd('\'))\", 'OrdinalIgnoreCase')) { return $true } }; "$p\" -match '\\(OneDrive( - [^\\]+)?|Dropbox( \([^\\]+\))?|Google ?Drive[^\\]*|My Drive|Drive của tôi|iCloud ?Drive)\\' }
  function Vi-Sao-Khong($p) {
    if ($p -notmatch '^[A-Za-z]:\\') { return 'Cần đường dẫn đầy đủ, bắt đầu bằng tên ổ như D:\' }
    $o = [IO.DriveInfo]$p.Substring(0, 1)
    if (-not $o.IsReady) { return "Không thấy ổ $($o.Name)" }
    if ($o.DriveType -eq 'Network' -or $o.DriveFormat -notin 'NTFS', 'ReFS') { return "Ổ $($o.Name) không để Zero được. Chọn một ổ trong máy." }
    if (Tren-Mang $p) { return 'Chỗ này đang tự tải lên mạng, sổ của Zero để đó dễ hỏng. Chọn chỗ khác.' }
    if ($p.Length -gt 80) { return 'Đường dẫn dài quá, Windows không mở được tệp nằm sâu. Chọn chỗ ngắn hơn.' }
    foreach ($x in $env:SystemRoot, $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramData) { if ($x -and "$p\".StartsWith("$x\", 'OrdinalIgnoreCase')) { return 'Chỗ này là của Windows. Chọn chỗ khác.' } }
  }
  function Zero-Da-Cai {  # nơi biểu tượng Zero đang trỏ tới, rồi chỗ quen của bản cài trước ngày 31/12/2026
    if ($env:ZERO_NHA) { if (Test-Path -LiteralPath "$env:ZERO_NHA\ma\.git") { return Join-Path $env:ZERO_NHA 'ma' } else { return } }
    $o = if ($env:ZERO_BIEU_TUONG) { $env:ZERO_BIEU_TUONG } else { [Environment]::GetFolderPath('Programs') }
    $tat = (New-Object -ComObject Shell.Application).NameSpace($o)
    $muc = if ($tat) { $tat.ParseName('Zero.lnk') }
    foreach ($m in @($(if ($muc) { Split-Path $muc.GetLink.Path }), (Join-Path $env:LOCALAPPDATA 'Zero\ma'))) { if ($m -and (Split-Path $m -Leaf) -eq 'ma' -and (Test-Path -LiteralPath (Join-Path $m '.git'))) { return $m } }
  }
  function Hoi-Cho {
    $tl = [Environment]::GetFolderPath('MyDocuments')
    $san = @($tl, $env:USERPROFILE) | Where-Object { $_ } | ForEach-Object { Join-Path $_ 'Zero' } | Where-Object { -not (Vi-Sao-Khong $_) } | Select-Object -First 1
    if (-not $san) { $san = "$env:SystemDrive\Zero" }
    Write-Host "  Zero và tài liệu của bạn sẽ nằm trong một thư mục: $san"
    while ($true) {
      $chon = (Read-Host '  Bấm Enter để dùng chỗ này, hoặc gõ chỗ khác như D:\').Trim().Trim('"')
      if (-not $chon) { return $san }
      if ($chon -match '^[A-Za-z]:?$') { $chon = $chon.Substring(0, 1) + ':\' }
      $p = if ((Split-Path $chon -Leaf) -eq 'Zero') { $chon.TrimEnd('\') } else { Join-Path $chon 'Zero' }
      if ($vi = Vi-Sao-Khong $p) { Write-Host "  $vi" -ForegroundColor Red } else { return $p }
    }
  }
  try {
    Write-Host "`n  Cài Zero, trợ lý AI chạy trên máy của bạn`n" -ForegroundColor Yellow
    $cu = Zero-Da-Cai
    if ($cu) { $Ma = $cu; Noi "Máy này đã có Zero ở $(Split-Path $cu)" }
    else {
      $Nha = if ($env:ZERO_NHA) { $env:ZERO_NHA } else { Hoi-Cho }
      $Ma = Join-Path $Nha 'he-thong\ma'
    }
    $Cong = Join-Path (Split-Path $Ma) 'du-lieu\cong-cu'
    if ((Split-Path (Split-Path $Ma) -Leaf) -eq 'he-thong') { $env:UV_PYTHON_INSTALL_DIR = Join-Path $Cong 'python' }
    Lam-Moi-Path
    if (Test-Path -LiteralPath (Join-Path $Cong 'uv.exe')) { $env:Path = "$Cong;$env:Path" }
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
      Noi 'Đang cài Git...'
      if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Máy này chưa có Git và cũng không có winget. Tải Git ở https://git-scm.com/download/win, cài xong thì chạy lại.' }
      winget install --id Git.Git -e --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
      Lam-Moi-Path
      if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Cài Git chưa xong. Tải ở https://git-scm.com/download/win, cài xong thì chạy lại.' }
    }
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
      Noi 'Đang cài uv, chương trình lo phần Python...'
      if ($env:UV_PYTHON_INSTALL_DIR) { $env:UV_UNMANAGED_INSTALL = $Cong }  # nằm trong Zero, không sửa PATH của máy
      powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex" | Out-Null
      Lam-Moi-Path
      $env:Path = "$Cong;$env:Path"
      if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw 'Cài uv chưa xong. Xem https://docs.astral.sh/uv rồi chạy lại.' }
    }
    New-Item -ItemType Directory -Force (Split-Path $Ma) | Out-Null
    if (Test-Path -LiteralPath (Join-Path $Ma '.git')) { Noi 'Đang lấy bản mới...'; git -C $Ma pull -q --ff-only; Kiem 'Lấy bản mới' }
    else { Noi 'Đang tải Zero...'; git clone -q $Kho $Ma; Kiem 'Tải Zero' }
    Noi 'Đang chuẩn bị thư viện, lần đầu mất vài phút...'
    Push-Location -LiteralPath $Ma
    try { uv sync --locked -q --no-dev; Kiem 'Chuẩn bị thư viện'; uv run --locked --no-dev python -m zero.cai_dat; Kiem 'Tạo biểu tượng' } finally { Pop-Location }
    Write-Host "`n  Xong. Zero đang mở trong trình duyệt. Lần sau bấm biểu tượng Zero trên màn hình.`n  Tài liệu của bạn: $(if ($Nha) { $Nha } else { 'xem trong Zero, Cài đặt, mục Tài liệu của Zero' })`n" -ForegroundColor Green
    if (-not $env:ZERO_KHONG_MO) { Start-Process -FilePath (Join-Path $Ma 'Zero.cmd') -WorkingDirectory $Ma -WindowStyle Minimized }
  } catch { Write-Host "`n  Chưa cài được Zero. $($_.Exception.Message)`n" -ForegroundColor Red }
}
