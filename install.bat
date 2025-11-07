@echo off
chcp 65001 >nul
echo ========================================
echo AI网络诊断平台 - 依赖安装脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    echo.
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [信息] 检测到Python版本：
python --version
echo.

echo [信息] 正在安装依赖包...
echo.

REM 升级pip
echo [步骤1/2] 升级pip...
python -m pip install --upgrade pip
echo.

REM 安装依赖
echo [步骤2/2] 安装项目依赖...
pip install -r requirements.txt
echo.

if errorlevel 1 (
    echo [错误] 依赖安装失败！
    echo.
    pause
    exit /b 1
)

echo ========================================
echo ✅ 依赖安装完成！
echo ========================================
echo.
echo 下一步：
echo   1. 运行 setup.py 配置API信息
echo   2. 运行 start.bat 启动平台
echo.
pause