# Cài Zero trên Windows. Mở PowerShell rồi dán một dòng:
#   irm https://raw.githubusercontent.com/tamducphan15-lgtm/zero/main/cai.ps1 | iex
# Tự cài Git và uv nếu máy chưa có, lấy Zero về, tạo biểu tượng trên màn hình rồi mở. Không cần quyền quản trị. Chạy lại lúc nào cũng được, dữ liệu giữ nguyên.
& {
  $ErrorActionPreference = 'Stop'
  $Kho = if ($env:ZERO_KHO) { $env:ZERO_KHO } else { 'https://github.com/tamducphan15-lgtm/zero.git' }
  $Nha = if ($env:ZERO_NHA) { $env:ZERO_NHA } else { Join-Path $env:LOCALAPPDATA 'Zero' }
  $Ma = Join-Path $Nha 'ma'; $DuLieu = Join-Path $Nha 'du-lieu'
  function Noi($chu) { Write-Host "  $chu" -ForegroundColor DarkYellow }
  function Lam-Moi-Path { $env:Path = (@([Environment]::GetEnvironmentVariable('Path', 'Machine'), [Environment]::GetEnvironmentVariable('Path', 'User'), "$env:USERPROFILE\.local\bin", "$env:ProgramFiles\Git\cmd", "$env:LOCALAPPDATA\Programs\Git\cmd", $env:Path) -join ';' -split ';' | Where-Object { $_ } | Select-Object -Unique) -join ';' }
  function Kiem($viec) { if ($LASTEXITCODE -ne 0) { throw "$viec không xong (mã $LASTEXITCODE). Kiểm tra mạng rồi chạy lại dòng lệnh vừa rồi." } }
  try {
    Write-Host "`n  Cài Zero, trợ lý AI chạy trên máy của bạn`n" -ForegroundColor Yellow
    Lam-Moi-Path
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
      Noi 'Đang cài Git...'
      if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Máy này chưa có Git và cũng không có winget. Tải Git ở https://git-scm.com/download/win, cài xong thì chạy lại.' }
      winget install --id Git.Git -e --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
      Lam-Moi-Path
      if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Cài Git chưa xong. Tải ở https://git-scm.com/download/win, cài xong thì chạy lại.' }
    }
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
      Noi 'Đang cài uv, chương trình lo phần Python...'
      powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex" | Out-Null
      Lam-Moi-Path
      if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { throw 'Cài uv chưa xong. Xem https://docs.astral.sh/uv rồi chạy lại.' }
    }
    New-Item -ItemType Directory -Force $Nha | Out-Null
    if (Test-Path (Join-Path $Ma '.git')) { Noi 'Đang lấy bản mới...'; git -C $Ma pull -q --ff-only; Kiem 'Lấy bản mới' }
    else { Noi 'Đang tải Zero...'; git clone -q $Kho $Ma; Kiem 'Tải Zero' }
    if (-not $env:ZERO_GOC -and -not (Test-Path (Join-Path $Ma 'cho-du-lieu.txt'))) { [IO.File]::WriteAllText((Join-Path $Ma 'cho-du-lieu.txt'), $DuLieu) }
    Noi 'Đang chuẩn bị thư viện, lần đầu mất vài phút...'
    Push-Location $Ma
    try { uv sync --locked -q --no-dev; Kiem 'Chuẩn bị thư viện'; uv run --locked --no-dev python -m zero.cai_dat; Kiem 'Tạo biểu tượng' } finally { Pop-Location }
    Write-Host "`n  Xong. Zero đang mở trong trình duyệt. Lần sau bấm biểu tượng Zero trên màn hình.`n" -ForegroundColor Green
    if (-not $env:ZERO_KHONG_MO) { Start-Process -FilePath (Join-Path $Ma 'Zero.cmd') -WorkingDirectory $Ma -WindowStyle Minimized }
  } catch { Write-Host "`n  Chưa cài được Zero. $($_.Exception.Message)`n" -ForegroundColor Red }
}
