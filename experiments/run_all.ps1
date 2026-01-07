# Paper Strengthening Experiments - Run All
# Windows PowerShell script to execute all experiments sequentially

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Paper Strengthening Experiments" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (Test-Path ".venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & .venv\Scripts\Activate.ps1
} else {
    Write-Host "Virtual environment not found. Using system Python." -ForegroundColor Yellow
}

# Create reports directory if it doesn't exist
if (-not (Test-Path "reports")) {
    New-Item -ItemType Directory -Path "reports" | Out-Null
}

# Initialize log file
$LogFile = "reports\run_all.log"
$StartTime = Get-Date

"=" * 80 | Tee-Object -FilePath $LogFile
"Paper Strengthening Experiments - Started at $StartTime" | Tee-Object -FilePath $LogFile -Append
"=" * 80 | Tee-Object -FilePath $LogFile -Append
"" | Tee-Object -FilePath $LogFile -Append

# Function to run a script and log output
function Run-Experiment {
    param (
        [string]$Name,
        [string]$Script,
        [string[]]$Args = @()
    )
    
    Write-Host ""
    Write-Host "[$Name]" -ForegroundColor Green
    Write-Host "Running: python $Script $Args" -ForegroundColor Gray
    Write-Host ""
    
    "" | Tee-Object -FilePath $LogFile -Append
    "[$Name]" | Tee-Object -FilePath $LogFile -Append
    "Command: python $Script $Args" | Tee-Object -FilePath $LogFile -Append
    "" | Tee-Object -FilePath $LogFile -Append
    
    $ExperimentStart = Get-Date
    
    try {
        $Output = & python $Script @Args 2>&1
        $Output | Tee-Object -FilePath $LogFile -Append
        
        $ExperimentEnd = Get-Date
        $Duration = ($ExperimentEnd - $ExperimentStart).TotalSeconds
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "[$Name] COMPLETED in $Duration seconds" -ForegroundColor Green
            "[$Name] COMPLETED in $Duration seconds" | Tee-Object -FilePath $LogFile -Append
        } else {
            Write-Host "[$Name] FAILED with exit code $LASTEXITCODE" -ForegroundColor Red
            "[$Name] FAILED with exit code $LASTEXITCODE" | Tee-Object -FilePath $LogFile -Append
        }
    } catch {
        Write-Host "[$Name] ERROR: $_" -ForegroundColor Red
        "[$Name] ERROR: $_" | Tee-Object -FilePath $LogFile -Append
    }
}

# Experiment 1: Domain-disjoint split evaluation
Run-Experiment -Name "Domain Split Evaluation" `
               -Script "experiments\domain_split_eval.py" `
               -Args @("--seed", "42", "--n_estimators", "80")

# Experiment 2: Baseline model comparison
Run-Experiment -Name "Baseline Comparison" `
               -Script "experiments\baselines.py" `
               -Args @("--seed", "42", "--n_estimators", "80")

# Experiment 3: Robustness evaluation
Run-Experiment -Name "Robustness Evaluation" `
               -Script "experiments\robustness.py" `
               -Args @("--seed", "42", "--sample_size", "50")

# Experiment 4: Feature ablation study
Run-Experiment -Name "Feature Ablation" `
               -Script "experiments\ablation.py" `
               -Args @("--seed", "42", "--n_estimators", "80")

# Summary
$EndTime = Get-Date
$TotalDuration = ($EndTime - $StartTime).TotalSeconds

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "All experiments completed!" -ForegroundColor Cyan
Write-Host "Total runtime: $TotalDuration seconds" -ForegroundColor Cyan
Write-Host "Results saved to: reports/" -ForegroundColor Cyan
Write-Host "Log file: $LogFile" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

"" | Tee-Object -FilePath $LogFile -Append
"=" * 80 | Tee-Object -FilePath $LogFile -Append
"All experiments completed at $EndTime" | Tee-Object -FilePath $LogFile -Append
"Total runtime: $TotalDuration seconds" | Tee-Object -FilePath $LogFile -Append
"=" * 80 | Tee-Object -FilePath $LogFile -Append
