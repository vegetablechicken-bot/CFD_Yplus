@echo off
REM -*- coding: utf-8 -*-
REM CFD y+ 計算器啟動腳本

REM 設置 UTF-8 編碼環境
set PYTHONIOENCODING=utf-8
chcp 65001 > nul

REM 設置環境
cd /d %~dp0

REM 檢查虛擬環境
if not exist ".venv314" (
    echo 虛擬環境不存在，請先運行 uv venv .venv314
    pause
    exit /b 1
)

REM 啟動應用
echo 啟動 CFD y+ 計算器...
.venv314\Scripts\python src\main.py

pause
