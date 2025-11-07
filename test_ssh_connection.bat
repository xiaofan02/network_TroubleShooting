@echo off
chcp 65001 >nul
title SSH连接测试工具

echo ========================================
echo    SSH连接测试工具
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

REM 运行测试工具
python test_ssh_connection.py

pause