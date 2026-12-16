. "$PSScriptRoot/common.ps1"
Push-Location $backend
try {
 Invoke-CheckedCommand $py -m scripts.init_database
 $raw=Join-Path $root 'data/raw'
 New-Item -ItemType Directory -Force -Path $raw | Out-Null
 foreach ($city in 'Bengaluru','Chennai','Hyderabad') {
  foreach ($ext in 'csv','json') {
   $name = "${city}_2016-01-01_2016-01-07.$ext"
   if (!(Test-Path "$raw/$name")) {Copy-Item "$root/samples/$name" "$raw/$name"}
  }
  Invoke-CheckedCommand $py -m scripts.collect_data --city $city --sample --resume
  Invoke-CheckedCommand $py -m scripts.import_data --city $city --sample
  Invoke-CheckedCommand $py -m scripts.validate_data --city $city --sample
 }
 Invoke-CheckedCommand $py -m scripts.generate_summaries
 Invoke-CheckedCommand $py -m scripts.verify_minor
} finally {Pop-Location}