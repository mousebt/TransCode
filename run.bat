@echo off
chcp 65001 >nul
cls
echo ========================================
echo   NVENC 视频转码工具
echo ========================================
echo.
echo [1/3] 检查依赖...

pip show customtkinter >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未安装依赖，正在安装...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ 依赖安装失败！
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖已安装
)

echo.
echo [2/3] 检查 FFmpeg...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到 FFmpeg！请先安装 FFmpeg。
    pause
    exit /b 1
) else (
    echo ✅ FFmpeg 已安装
)

echo.
echo [3/3] 启动应用程序...
echo.
python gui.py

pause
