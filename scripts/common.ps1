$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$backend=Join-Path $root 'backend'
$frontend=Join-Path $root 'frontend'
$py=Join-Path $backend '.venv\Scripts\python.exe'
$env:PYTHONUTF8='1'
function Invoke-CheckedCommand {
  $exe=$args[0]
  $arguments=@($args | Select-Object -Skip 1)
  & $exe @arguments
  if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE) $exe" }
}
