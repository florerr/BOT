@echo off
chcp 65001 >nul
echo ========================================
echo   Запуск бота "туст"
echo ========================================
echo.

set AIP_TOKEN=ebe651a8511212ddd2cf220abab541f9ccf8bf8d
set BOT_NAME=туст
set NEKO_BASE=https://neko-puk3.onrender.com
set ROOM=default

echo Токен: %AIP_TOKEN%
echo Имя бота: %BOT_NAME%
echo Сервер: %NEKO_BASE%
echo Комната: %ROOM%
echo.
echo Запуск...
echo.

python бот/smart_bot.py

pause
