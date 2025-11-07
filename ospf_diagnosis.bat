@echo off
chcp 65001 >nul
title OSPF自动诊断工具

echo ========================================
echo    OSPF自动诊断工具
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    echo.
    pause
    exit /b 1
)

REM 运行诊断工具
python ospf_diagnosis.py

echo.
pause