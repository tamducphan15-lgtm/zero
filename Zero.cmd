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
set "PATH=%PATH%;%USERPROFILE%\.local\bin"
where uv >nul 2>nul || goto thieu
set UV_NO_DEV=1
uv run --locked python -m zero.canh %*
if %errorlevel%==0 exit /b 0
rem Ban vua cap nhat khong tha duoc nguoi canh: ve ban cu roi chay Zero.cmd cua ban do. Nam tren mot dong vi tep nay bi thay ngay trong luc chay.
if exist ve-ban-cu.cmd set ZERO_MO_LAI=1& call "%~dp0ve-ban-cu.cmd" & del "%~dp0ve-ban-cu.cmd" & "%~f0" %*
uv run --locked python -m zero.canh %* >"%TEMP%\zero-khong-mo-duoc.txt" 2>&1
start "" notepad "%TEMP%\zero-khong-mo-duoc.txt"
set LOI=zero\khong-mo-duoc.txt
goto bao
:thieu
set LOI=zero\thieu-uv.txt
:bao
powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [void][Windows.Forms.MessageBox]::Show((New-Object Windows.Forms.Form -Property @{TopMost=$true}), [IO.File]::ReadAllText('%LOI%'), 'Zero', 'OK', 'Error')"
exit /b 1
