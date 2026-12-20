$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8='1'
$uv = Join-Path $PSScriptRoot 'uv.exe'
if (!(Test-Path $uv)) { $uv = (Get-Command uv.exe).Source }
function RunUv {
  & $uv @args
  if ($LASTEXITCODE -ne 0) { throw "uv failed ($LASTEXITCODE)" }
}
RunUv venv --allow-existing --python 3.12 .venv
$py='.venv\Scripts\python.exe'
$backend = 'cpu'
if ($env:PIZARRA_DEVICE -ne 'cpu' -and (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue)) {
  $backend = 'auto'
}
try {
  RunUv pip install --python $py torch torchvision --torch-backend $backend
} catch {
  if ($backend -eq 'cpu') { throw }
  Write-Warning 'GPU installation failed. Retrying on CPU.'
  RunUv pip install --python $py torch torchvision --torch-backend cpu
}
RunUv pip install --python $py -r windows/requirements.txt
RunUv pip install --python $py --no-deps https://github.com/roboflow/sports/archive/42c80c06b6b65a7f89455b89fe31cdf4c38ba227.zip
& $py analyze.py --help | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Could not load the analyser' }
Set-Content .venv\windows-ready '1'
