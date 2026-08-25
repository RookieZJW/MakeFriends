@echo off
chcp 65001 >nul
echo ====================================
echo  搭伴 AI 服务（Windows 一键启动 - Flask版）
echo ====================================
cd /d %~dp0

if not exist .venv (
    echo [首次启动] 正在使用 D:\Python314 创建虚拟环境 .venv ...
    D:\Python314\python.exe -m venv .venv || goto :err
)

call .venv\Scripts\activate.bat || goto :err

python -m pip install --upgrade pip >nul
pip install flask requests pydantic==1.10.18 python-dotenv redis || goto :err

echo.
echo [启动] python app.py
echo      Health Check: http://localhost:5000/health
echo      Soul Match  : POST http://localhost:5000/ai/soul-match
echo.

python app.py
goto :eof

:err
echo.
echo [错误] 启动失败，请查看上方日志。
pause