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

REM 检查端口是否被占用
netstat -ano | findstr :%PORT% | findstr LISTENING >nul
if not errorlevel 1 (
    echo ⚠️  端口 %PORT% 被占用
    echo.
    
    REM 查找占用端口的进程
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%PORT% ^| findstr LISTENING') do (
        set PID=%%a
        goto found_pid
    )
    :found_pid
    
    if defined PID (
        echo 🔍 发现占用端口的进程: PID !PID!
        echo.
        set /p choice="是否终止占用端口的进程并启动服务? (y/n): "
        
        if /i "%choice%"=="y" (
            echo 🔄 正在终止进程 !PID!...
            taskkill /F /PID !PID! >nul 2>&1
            if errorlevel 1 (
                echo ❌ 无法终止进程，请手动处理
                pause
                exit /b 1
            )
            echo ✅ 进程已终止
            timeout /t 2 /nobreak >nul
        ) else (
            echo ❌ 用户取消操作
            pause
            exit /b 1
        )
    ) else (
        echo ❌ 无法找到占用端口 %PORT% 的进程
        echo 请手动检查并处理端口占用问题
        pause
        exit /b 1
    )
)

echo ✅ 端口 %PORT% 可用
echo.

REM 启动服务
set PORT=%PORT%
python main.py

echo.
echo ✅ Markdown转换器服务已停止
pause