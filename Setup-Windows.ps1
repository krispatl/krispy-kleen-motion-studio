param([string]$Python='py',[string]$RuntimeDirectory='')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
if($RuntimeDirectory) { $taskEnv=$RuntimeDirectory } else { $taskEnv=Join-Path $PSScriptRoot '.venv' }
if($Python -eq 'py') { & py -3.11 -m venv $taskEnv } else { & $Python -m venv $taskEnv }
if($LASTEXITCODE -ne 0) {throw 'Install Python 3.11, then run setup again.'}
$taskPython=Join-Path $taskEnv 'Scripts/python.exe'
& $taskPython -m pip install -r requirements.txt
if($LASTEXITCODE -ne 0) {throw 'Dependency installation failed.'}
& $taskPython scripts/download_face.py
if($LASTEXITCODE -ne 0) {throw 'Face model download failed.'}
if($RuntimeDirectory) {Set-Content -LiteralPath runtime-path.txt -Value $taskPython}
Write-Host 'CPU studio installed. Use Setup-GPU.ps1 for SAM, then Start-KrispyKleen.cmd.'
