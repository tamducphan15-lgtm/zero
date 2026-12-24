@echo off
title Zero
chcp 65001 >nul
cd /d "%~dp0"
set ZERO_CMD=1
rem 75: Zero xin mo lai sau khi cap nhat. Tat vi loi ma con ve-ban-cu.cmd: ban moi khong mo duoc, ve ban cu roi mo lai. Tep nay chi viet chu khong dau, va xuong dong kieu Windows.
:chay
uv run --locked python -m zero %*
if %errorlevel%==75 goto lai
if errorlevel 1 if exist ve-ban-cu.cmd goto ve
if errorlevel 1 pause
exit /b
:ve
call "%~dp0ve-ban-cu.cmd"
del ve-ban-cu.cmd
:lai
set ZERO_MO_LAI=1
goto chay
