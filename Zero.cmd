@echo off
title Zero
chcp 65001 >nul
cd /d "%~dp0"
uv run --locked python -m zero %*
if errorlevel 1 pause
