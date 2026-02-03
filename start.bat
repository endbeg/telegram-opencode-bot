@echo off
cd /d "%~dp0"

REM 환경 변수 설정
set TELEGRAM_TOKEN=YOUR_BOT_TOKEN_HERE
set ALLOWED_USERS=YOUR_USER_ID_HERE
set OPENCODE_PATH=opencode
set WORK_DIR=%USERPROFILE%

python bot.py
pause
