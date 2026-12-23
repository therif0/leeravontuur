# De uitgave op Windows: powershell -ExecutionPolicy Bypass -File tools\uitgave.ps1 [--proef] [--takken]
# De uitleg staat in uitgave.py.
Set-Location (Join-Path $PSScriptRoot "..")
if (Get-Command py -ErrorAction SilentlyContinue) { py tools\uitgave.py @args } else { python tools\uitgave.py @args }
exit $LASTEXITCODE
