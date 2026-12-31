@echo off
title Cai Zero
rem Tep nay chi viet chu khong dau: cua so lenh cua Windows doc sai chu co dau.
if not exist "%~dp0cai.ps1" (
  echo Hay giai nen ca tep ZIP ra truoc, roi bam dup lai tep nay trong thu muc vua giai nen.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-Content -Raw -Encoding utf8 -LiteralPath '%~dp0cai.ps1' | Invoke-Expression"
pause
