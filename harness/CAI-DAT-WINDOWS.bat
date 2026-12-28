@echo off
chcp 65001 >nul
if not exist "%~dp0mac-dinh\cai-dat-windows.ps1" (
  echo Hay GIAI NEN file ZIP truoc: bam chuot phai vao file ZIP, chon Extract All, roi chay lai.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0mac-dinh\cai-dat-windows.ps1"
pause
