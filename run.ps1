#!/usr/bin/env pwsh
# -*- coding: utf-8 -*-
# CFD y+ 計算器啟動腳本

# 設置 UTF-8 編碼環境
$env:PYTHONIOENCODING = "utf-8"

# 設置環境
Push-Location $PSScriptRoot

# 檢查虛擬環境
if (-not (Test-Path ".venv314")) {
    Write-Host "虛擬環境不存在，請先運行: .\uv.exe venv .venv314"
    exit 1
}

# 啟動應用
Write-Host "啟動 CFD y+ 計算器..."
& ".\.venv314\Scripts\python.exe" "src\main.py"

Pop-Location
