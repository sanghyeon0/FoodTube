$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
Write-Host 'FoodTube 14.0 - Monthly Update'
Write-Host '1: Edit verified restaurant data (no API key needed)'
Write-Host '2: Run monthly collection (environment API keys required)'
Write-Host '3: Check monthly configuration (dry run)'
$choice=Read-Host 'Select 1, 2 or 3'
if ($choice -eq '1') { python tools/manual_review.py }
elseif ($choice -eq '2') { python tools/monthly_update.py --monthly }
elseif ($choice -eq '3') { python tools/monthly_update.py --monthly --dry-run }
else { Write-Host 'Cancelled' }
if ($LASTEXITCODE -ne 0) { throw 'Update failed. Check the output above.' }
