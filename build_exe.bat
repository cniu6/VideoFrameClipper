@echo off
chcp 65001
title Video Frame Clipper - 一键打包脚本

echo ==========================================
echo      Video Frame Clipper 打包工具
echo ==========================================
echo.

:: 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.x 并添加到环境变量。
    pause
    exit /b
)

:: 2. Install requirements
echo [1/3] 正在检查并安装依赖库...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败。
    pause
    exit /b
)

:: 3. Clean previous build
echo [2/3] 清理旧的构建文件...
if exist "build" rd /s /q "build"
if exist "dist" rd /s /q "dist"
if exist "*.spec" del /q "*.spec"

:: 4. Run PyInstaller
echo [3/3] 开始打包 (这可能需要几分钟)...
:: --noconsole: 不显示黑框
:: --onedir: 打包成文件夹 (启动快，易于排查问题)
:: --name: 指定程序名称
:: --clean: 清理缓存
pyinstaller --noconsole --onedir --clean --name "VideoFrameClipper" main.py

if %errorlevel% neq 0 (
    echo [错误] 打包失败。
    pause
    exit /b
)

echo.
echo ==========================================
echo [成功] 打包完成！
echo 程序位置: dist\VideoFrameClipper\VideoFrameClipper.exe
echo ==========================================
echo.
pause

