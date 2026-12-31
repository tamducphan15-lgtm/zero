@echo off
title Zero
cd /d "%~dp0"
goto mo
rem Zero.cmd truoc 25/12/2026 la mot vong lap. Cap nhat thay tep nay luc vong lap do dang doi, roi cmd doc tiep o byte 294:
rem ....................................................................................................................
set ZERO_MO_LAI=1
:mo
rem Tep nay chi viet chu khong dau, xuong dong kieu Windows. Lenh duoi tha nguoi canh (zero/canh.py) chay an roi thoat ngay.
echo Dang mo Zero...
rem PATH dai qua 8191 chu thi cmd khong tim duoc chuong trinh nao, nen goi uv va powershell bang duong dan du. Khong noi them vao PATH.
rem Zero gom trong mot thu muc: tep tam va Python tai ve cung nam trong he-thong, khong rai ra may.
for %%h in ("%~dp0..") do if /i "%%~nxh"=="he-thong" (
  if not exist "%%~fh\tam" mkdir "%%~fh\tam"
  set "TEMP=%%~fh\tam"
  set "TMP=%%~fh\tam"
  set "UV_PYTHON_INSTALL_DIR=%%~fh\du-lieu\cong-cu\python"
)
set ZERO_UV=
for %%u in ("%~dp0..\du-lieu\cong-cu\uv.exe" "%LOCALAPPDATA%\Microsoft\WinGet\Links\uv.exe" "%USERPROFILE%\.local\bin\uv.exe") do if exist %%u set "ZERO_UV=%%~u"
if not defined ZERO_UV for /f "delims=" %%u in ('%SystemRoot%\System32\where.exe uv 2^>nul') do if not defined ZERO_UV set "ZERO_UV=%%u"
if not defined ZERO_UV goto thieu
set UV_NO_DEV=1
"%ZERO_UV%" run --locked python -m zero.canh %*
if %errorlevel%==0 exit /b 0
rem Ban vua cap nhat khong tha duoc nguoi canh: ve ban cu roi chay Zero.cmd cua ban do. Nam tren mot dong vi tep nay bi thay ngay trong luc chay.
if exist ve-ban-cu.cmd set ZERO_MO_LAI=1& call "%~dp0ve-ban-cu.cmd" & del "%~dp0ve-ban-cu.cmd" & "%~f0" %*
"%ZERO_UV%" run --locked python -m zero.canh %* >"%TEMP%\zero-khong-mo-duoc.txt" 2>&1
start "" "%SystemRoot%\System32\notepad.exe" "%TEMP%\zero-khong-mo-duoc.txt"
set LOI=zero\khong-mo-duoc.txt
goto bao
:thieu
set LOI=zero\thieu-uv.txt
:bao
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [void][Windows.Forms.MessageBox]::Show((New-Object Windows.Forms.Form -Property @{TopMost=$true}), [IO.File]::ReadAllText('%LOI%'), 'Zero', 'OK', 'Error')"
exit /b 1
