@echo off
title Zero
chcp 65001 >nul
cd /d "%~dp0"
set ZERO_CMD=1
rem 75: Zero xin mo lai sau khi cap nhat. Tat vi loi ma con ve-ban-cu.cmd: ban moi khong mo duoc, ve ban cu roi mo lai. Tep nay chi viet chu khong dau, va xuong dong kieu Windows.
:chay
uv run --locked python -m zero %*
if %errorlevel%==75 goto lai
rem Sap ngang (ma am, vi du loi bo nho) cung la loi: "if errorlevel 1" bo sot ma am nen cua so tung tu dong ma khong noi gi.
if not %errorlevel%==0 if exist ve-ban-cu.cmd goto ve
if not %errorlevel%==0 (
  echo.
  echo Zero vua tat vi loi, ma %errorlevel%. Chi tiet nam trong zero.log o thu muc du lieu.
  pause
)
exit /b
:ve
call "%~dp0ve-ban-cu.cmd"
del ve-ban-cu.cmd
:lai
set ZERO_MO_LAI=1
goto chay
