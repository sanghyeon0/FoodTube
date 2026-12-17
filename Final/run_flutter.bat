@echo off
setlocal
cd /d "%~dp0"
if not exist pubspec.yaml goto fail
if exist "C:\src\flutter\bin\flutter.bat" set "PATH=%PATH%;C:\src\flutter\bin"
where flutter >nul 2>&1 || goto fail
call flutter pub get || goto fail
call flutter run -d chrome --web-port=8766 || goto fail
exit /b 0
:fail
echo Check Flutter PATH and project extraction. Copy the error above.
pause
exit /b 1
