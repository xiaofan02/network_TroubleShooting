@echo off
chcp 65001 >nul
echo ========================================
echo AI网络诊断平台 - 启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo [信息] 正在启动平台...
echo.

REM 运行主程序
python main.py

pause