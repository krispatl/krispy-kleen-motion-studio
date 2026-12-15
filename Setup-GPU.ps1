param([string]$Python='py',[string]$RuntimeDirectory='D:/JeruMotionRuntime/gpu',[switch]$SkipWeights)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$taskEnv=[IO.Path]::GetFullPath($RuntimeDirectory)
New-Item -ItemType Directory -Force $taskEnv | Out-Null
if(-not(Test-Path -LiteralPath (Join-Path $taskEnv 'Scripts/python.exe'))) {
  if($Python -eq 'py') {& py -3.11 -m venv $taskEnv} else {& $Python -m venv $taskEnv}
  if($LASTEXITCODE -ne 0){throw 'Python 3.11 is required'}
}
$taskPython=Join-Path $taskEnv 'Scripts/python.exe'
$env:TEMP=Join-Path (Split-Path $taskEnv) 'temp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Force $env:TEMP | Out-Null
& $taskPython -m pip install --no-cache-dir torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cu128
if($LASTEXITCODE -ne 0){throw 'CUDA PyTorch install failed'}
& $taskPython -m pip install --no-cache-dir -r requirements-sam.txt
if($LASTEXITCODE -ne 0){throw 'SAM dependency install failed'}
if(-not(Test-Path -LiteralPath vendor/sam-3d-body/sam_3d_body)) {
  git clone https://github.com/facebookresearch/sam-3d-body.git vendor/sam-3d-body
  if($LASTEXITCODE -ne 0){throw 'SAM source download failed'}
  git -C vendor/sam-3d-body checkout b5c765a0d89d789985e186d396315e7590887b94
  if($LASTEXITCODE -ne 0){throw 'SAM source pin failed'}
}
& $taskPython -c "import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; x=torch.ones(4,device='cuda'); print(torch.cuda.get_device_name(),x.sum().item())"
if($LASTEXITCODE -ne 0){throw 'GPU verification failed'}
$taskModel=Join-Path (Split-Path $taskEnv) 'models/sam'
New-Item -ItemType Directory -Force $taskModel | Out-Null
if(-not $SkipWeights) {
  Write-Host 'Authenticate with your existing Hugging Face read token. It is not sent to Jeru or stored in the app.'
  & (Join-Path $taskEnv 'Scripts/huggingface-cli.exe') login
  if($LASTEXITCODE -ne 0){throw 'Hugging Face login failed'}
  & $taskPython scripts/download_weights.py --output $taskModel
  if($LASTEXITCODE -ne 0){throw 'Weights download failed'}
}
New-Item -ItemType Directory -Force data | Out-Null
@{sam_repo=(Join-Path $PSScriptRoot 'vendor/sam-3d-body');sam_checkpoint=(Join-Path $taskModel 'model.ckpt');sam_mhr=(Join-Path $taskModel 'assets/mhr_model.pt');sam_python=$taskPython} | ConvertTo-Json | Set-Content -LiteralPath data/settings.json
Write-Host 'GPU environment ready. Start the studio and select SAM 3D Body.'
