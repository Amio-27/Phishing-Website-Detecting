param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

# Activate virtual environment
$venvPath = ".\.venv\Scripts\Activate.ps1"
if (Test-Path $venvPath) {
    & $venvPath
}

# Set PYTHONPATH
$env:PYTHONPATH = $PWD

Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host "  Jinia Phishing Detection System" -ForegroundColor Cyan
Write-Host "======================================`n" -ForegroundColor Cyan

switch ($Command.ToLower()) {
    "web" {
        Write-Host "Starting Web Interface..." -ForegroundColor Green
        Write-Host "Access at: http://127.0.0.1:8000" -ForegroundColor Yellow
        Write-Host "Press Ctrl+C to stop`n" -ForegroundColor Gray
        python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
    }
    
    "predict" {
        Write-Host "URL Prediction" -ForegroundColor Green
        $url = Read-Host "Enter URL to check"
        python -m src.predict --url $url
    }
    
    "train" {
        Write-Host "Training Model..." -ForegroundColor Green
        python -m src.train --data data/dataset_large.csv --holdout data/holdout.csv
    }
    
    "test" {
        Write-Host "Running Tests..." -ForegroundColor Green
        pytest tests/ -v
    }
    
    "experiments" {
        Write-Host "Running Paper Experiments..." -ForegroundColor Green
        .\experiments\run_all.ps1
    }
    
    "health" {
        Write-Host "Checking API Health..." -ForegroundColor Green
        Start-Sleep -Seconds 1
        try {
            $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -Method Get -ErrorAction Stop
            Write-Host "`nAPI is healthy!" -ForegroundColor Green
            $response | ConvertTo-Json -Depth 4
        } catch {
            Write-Host "`nAPI is not running. Start it with: .\run.ps1 web" -ForegroundColor Red
        }
    }
    
    "install" {
        Write-Host "Installing Dependencies..." -ForegroundColor Green
        python -m pip install -r requirements.txt
    }
    
    default {
        Write-Host "Available Commands:" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "  .\run.ps1 web" -ForegroundColor Cyan
        Write-Host "    Start Web Interface (API + UI)" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 predict" -ForegroundColor Cyan
        Write-Host "    Predict single URL" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 train" -ForegroundColor Cyan
        Write-Host "    Train new model" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 test" -ForegroundColor Cyan
        Write-Host "    Run all tests" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 experiments" -ForegroundColor Cyan
        Write-Host "    Run paper experiments" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 health" -ForegroundColor Cyan
        Write-Host "    Check API health" -ForegroundColor Gray
        Write-Host ""
        Write-Host "  .\run.ps1 install" -ForegroundColor Cyan
        Write-Host "    Install dependencies" -ForegroundColor Gray
        Write-Host ""
    }
}
