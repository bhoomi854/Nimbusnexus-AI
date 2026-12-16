param([switch]$Sample,[switch]$Full,[switch]$Resume,[string]$City,[string]$Start,[string]$End)
. "$PSScriptRoot/common.ps1"
if ($Sample -and $Full) {throw 'Choose either Sample or Full'}
$options=@()
if (!$Full){$options+='--sample'}
if ($Resume){$options+='--resume'}
if ($City){$options+=@('--city',$City)}
if ($Start){$options+=@('--start',$Start)}
if ($End){$options+=@('--end',$End)}
Push-Location $backend
try {
 Invoke-CheckedCommand $py -m scripts.init_database
 if ($Full) {
  Invoke-CheckedCommand $py -m scripts.collect_data --sample --resume
  Invoke-CheckedCommand $py -m scripts.import_data --sample
  Invoke-CheckedCommand $py -m scripts.validate_data --sample
 }
 foreach ($step in 'collect_data','import_data','validate_data') {
  Invoke-CheckedCommand $py -m "scripts.$step" @options
 }
 Invoke-CheckedCommand $py -m scripts.generate_summaries
} finally {Pop-Location}