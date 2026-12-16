param([switch]$SkipAtlas)
. "$PSScriptRoot/common.ps1"
Invoke-CheckedCommand node --version
Invoke-CheckedCommand npm.cmd --version
foreach ($dir in $backend,$frontend) {
 if (!(Test-Path "$dir/.env")) {Copy-Item "$dir/.env.example" "$dir/.env"}
}
Push-Location $backend
try {
 if (!(Test-Path $py)) {
  if (Get-Command py -ErrorAction SilentlyContinue) {Invoke-CheckedCommand py -3.12 -m venv .venv}
  else {Invoke-CheckedCommand python -m venv .venv}
 }
 Invoke-CheckedCommand $py --version
 Invoke-CheckedCommand $py -m pip install -r requirements.lock
 Invoke-CheckedCommand $py -m scripts.prepare_auth
 if (Test-Path "$frontend/node_modules") { Invoke-CheckedCommand npm.cmd install --prefix $frontend --no-audit }
 else { Invoke-CheckedCommand npm.cmd ci --prefix $frontend --no-audit }
 if (!$SkipAtlas) {Invoke-CheckedCommand $py -m scripts.init_database
 Invoke-CheckedCommand $py -m scripts.init_auth}
} finally {Pop-Location}
