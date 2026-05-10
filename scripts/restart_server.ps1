$connections = Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue
if ($connections) {
    Write-Host "Found active connections on port 5000. Stopping processes..."
    foreach ($c in $connections) {
        Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Seconds 2
} else {
    Write-Host "No active connections on port 5000."
}

Write-Host "Opening browser..."
Start-Process "http://localhost:5000"
Write-Host "Starting App.py..."
.\venv\Scripts\python.exe App.py
