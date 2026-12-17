@echo off
cd /d "%~dp0"
call flutter pub get || exit /b 1
call flutter build web --release || exit /b 1
echo Output: build\web
