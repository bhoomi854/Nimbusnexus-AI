. "$PSScriptRoot/common.ps1"
function Test-NimbusUrl($url) {
 try {return (Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 2).StatusCode -eq 200} catch {return $false}
}
$health='http://127.0.0.1:8000/health'
$ui='http://localhost:5173'
if (!(Test-NimbusUrl $health)) {
 Start-Process -FilePath $py -ArgumentList '-m uvicorn app.main:app --port 8000' -WorkingDirectory $backend -WindowStyle Hidden -RedirectStandardError "$backend/api.log" -RedirectStandardOutput "$backend/access.log"
}
if (!(Test-NimbusUrl $ui)) {
 Start-Process -FilePath node -ArgumentList 'node_modules/vite/bin/vite.js' -WorkingDirectory $frontend -WindowStyle Hidden -RedirectStandardError "$frontend/vite.log" -RedirectStandardOutput "$frontend/dev.log"
}
foreach($url in $health,$ui) {
 for($n=0;$n -lt 25;$n++){if(Test-NimbusUrl $url){break};Start-Sleep -Seconds 1}
 if ($n -eq 25){throw "Startup failed at $url. Check api.log or vite.log"}
}
Write-Output "$ui http://127.0.0.1:8000 http://127.0.0.1:8000/docs"
if (!(Test-NimbusUrl "$health/db")){Write-Warning 'Atlas unavailable. Configure backend/.env and restart FastAPI.'}
