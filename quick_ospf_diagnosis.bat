@echo off
chcp 65001 >nul
title 快速OSPF诊断工具

echo ========================================
echo    快速OSPF诊断工具
echo    (从 devices_config.json 读取配置)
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

REM 检查配置文件
if not exist "devices_config.json" (
    echo ❌ 错误: devices_config.json 配置文件不存在
    echo.
    echo 请先编辑 devices_config.json 文件，填入设备信息
    echo.
    pause
    exit /b 1
)

REM 运行快速诊断工具
python quick_ospf_diagnosis.py

echo.
pause