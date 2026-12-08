@echo off
cd /d "%~dp0"
where flutter >nul 2>&1
if errorlevel 1 (
  echo Flutter SDK was not found. Install Flutter and add it to PATH.
  pause
  exit /b 1
)
call flutter pub get
if errorlevel 1 (
  pause
  exit /b 1
)
call flutter run -d chrome
pause
