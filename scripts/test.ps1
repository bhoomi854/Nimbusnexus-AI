param([switch]$Browser)
. "$PSScriptRoot/common.ps1"
Push-Location $backend
try {
 Invoke-CheckedCommand $py -m pytest -q
 Invoke-CheckedCommand npm.cmd run build --prefix $frontend
 if ($Browser) {
  Set-Location $root
  Invoke-CheckedCommand npm.cmd install --prefix .local playwright --no-audit
  Invoke-CheckedCommand node scripts/atlas-browser.cjs
  Invoke-CheckedCommand node scripts/browser.cjs
  Invoke-CheckedCommand node scripts/live-chart.cjs
 }
} finally {Pop-Location}