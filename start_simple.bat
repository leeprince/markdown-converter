@echo off
chcp 65001 >nul
title Markdown转换器启动脚本

echo.
echo ========================================
echo    Markdown转换器一键启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，请先安装Python
    pause
    exit /b 1
)

REM 检查main.py是否存在
if not exist "main.py" (
    echo ❌ 找不到main.py文件
    echo 请确保在项目根目录下运行此脚本
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo 🔍 检查依赖...
python -c "import flask, win32clipboard, html2text" >nul 2>&1
if errorlevel 1 (
    echo ❌ 缺少依赖，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ 依赖安装失败
        pause
        exit /b 1
    )
)

REM 设置默认端口
set PORT=8080
if not "%1"=="" set PORT=%1

echo.
echo 🚀 启动Markdown转换器服务...
echo 📍 端口: %PORT%
echo 🌐 访问地址: http://localhost:%PORT%
echo ⚠️  按 Ctrl+C 停止服务
echo.

REM 启动服务
set PORT=%PORT%
python main.py

echo.
echo ✅ Markdown转换器服务已停止
pause
