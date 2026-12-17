Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8 = '1'
python tools/admin.py
