param([int]$Port=8766)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path -LiteralPath 'pubspec.yaml')) { throw 'Extract the ZIP first.' }
if (!(Get-Command flutter -ErrorAction SilentlyContinue) -and (Test-Path 'C:\src\flutter\bin\flutter.bat')) { $env:Path += ';C:\src\flutter\bin' }
if (!(Get-Command flutter -ErrorAction SilentlyContinue)) { throw 'Flutter is not on PATH.' }
flutter pub get
if ($LASTEXITCODE -ne 0) { throw 'flutter pub get failed.' }
flutter run -d chrome --web-port=$Port
