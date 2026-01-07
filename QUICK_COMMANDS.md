# 🚀 Jinia - Quick Start Commands

## সবচেয়ে সহজ উপায় (Recommended ⭐)

### Helper Script ব্যবহার করুন:

```powershell
# Help দেখুন
.\run.ps1

# Web Interface চালান
.\run.ps1 web

# URL Predict করুন
.\run.ps1 predict

# Model Train করুন
.\run.ps1 train

# Tests চালান
.\run.ps1 test

# Paper Experiments চালান
.\run.ps1 experiments

# API Health Check
.\run.ps1 health
```

---

## Manual Commands (বিস্তারিত)

### 1️⃣ Web Interface চালান:

```powershell
# Virtual environment activate করুন
.\.venv\Scripts\Activate.ps1

# API চালান
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```

**Access করুন:**
- Home: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

---

### 2️⃣ CLI Prediction:

```powershell
# Single URL
$env:PYTHONPATH = "$PWD"
python src/predict.py --url "http://example.com"

# Batch URLs
python src/predict.py --batch urls.txt

# Module format (better)
python -m src.predict --url "http://example.com"
```

---

### 3️⃣ Model Training:

```powershell
# Train করুন
$env:PYTHONPATH = "$PWD"
python src/train.py

# অথবা module format
python -m src.train

# Custom dataset দিয়ে
python -m src.train --data data/dataset_large.csv --holdout data/holdout.csv
```

**Output:**
- Model: `models/model.joblib`
- Features: `models/feature_names.json`
- Metadata: `models/metadata.json`

---

### 4️⃣ Run Tests:

```powershell
# সব tests
pytest tests/ -v

# Specific test file
pytest tests/test_api.py -v

# With coverage report
pytest tests/ -v --cov=src --cov-report=html

# Specific test
pytest tests/test_api.py::test_health_endpoint -v
```

---

### 5️⃣ Paper Experiments:

```powershell
# সব experiments একসাথে (5-10 minutes)
.\experiments\run_all.ps1

# Individual experiments:

# Domain-disjoint split evaluation
python experiments\domain_split_eval.py --seed 42

# Baseline model comparison
python experiments\baselines.py --seed 42

# Robustness testing
python experiments\robustness.py --sample_size 50

# Feature ablation study
python experiments\ablation.py --seed 42
```

**Results Location:**
- `reports/` - All JSON/CSV/MD reports
- `data/splits/` - Train/val/holdout splits

---

## 🔧 Troubleshooting

### ❌ "ModuleNotFoundError: No module named 'src'"

**Solution 1:** Set PYTHONPATH
```powershell
$env:PYTHONPATH = "$PWD"
python src/script.py
```

**Solution 2:** Use Python -m flag
```powershell
python -m src.script
```

**Solution 3:** Use helper script
```powershell
.\run.ps1 <command>
```

---

### ❌ "No module named 'uvicorn'"

```powershell
# Install in virtual environment
.\.venv\Scripts\pip.exe install uvicorn
```

---

### ❌ PowerShell execution policy error

```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📦 First Time Setup

```powershell
# 1. Create virtual environment
python -m venv .venv

# 2. Activate it
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install additional packages
pip install tabulate psutil

# 5. Run tests to verify
pytest tests/ -v

# 6. Start API
.\run.ps1 web
```

---

## 🎯 Common Use Cases

### Use Case 1: Check if URL is phishing
```powershell
.\run.ps1 predict
# Enter URL when prompted
```

### Use Case 2: Start web interface for demo
```powershell
.\run.ps1 web
# Open browser: http://127.0.0.1:8000
```

### Use Case 3: Generate paper results
```powershell
.\run.ps1 experiments
# Results saved in reports/
```

### Use Case 4: Retrain model with new data
```powershell
.\run.ps1 train
# Model saved in models/
```

### Use Case 5: Run all tests before deployment
```powershell
.\run.ps1 test
```

---

## 📊 Expected Output Examples

### Successful API Start:
```
INFO: Uvicorn running on http://127.0.0.1:8000
INFO: Model loaded from models\model.joblib
INFO: Application startup complete.
```

### Successful Prediction:
```
URL: http://example.com
Prediction: LEGITIMATE
Confidence: 99.87%
```

### Successful Tests:
```
tests/test_api.py::test_health_endpoint PASSED
tests/test_features.py::test_feature_extraction PASSED
================================ 60 passed in 12.34s =================================
```

---

## 🚀 Pro Tips

1. **Always activate virtual environment first**
2. **Use `.\run.ps1` for simplicity**
3. **Check `.\run.ps1 health` to verify API is running**
4. **Set PYTHONPATH if you get import errors**
5. **Use `--reload` flag during development for auto-restart**

---

## 📚 More Information

- **Full Documentation:** `FINAL.md`
- **Windows Setup:** `WINDOWS_SETUP.md`
- **Experiments Guide:** `experiments/README.md`
- **Quick Start:** `EXPERIMENTS_QUICKSTART.md`

---

## ⚡ Quick Reference Card

```powershell
# Start everything
.\run.ps1 web                    # Web interface
.\run.ps1 predict                # CLI prediction
.\run.ps1 train                  # Train model
.\run.ps1 test                   # Run tests
.\run.ps1 experiments            # Paper experiments
.\run.ps1 health                 # Check API status

# Manual mode
$env:PYTHONPATH = "$PWD"         # Set path
python -m uvicorn src.api:app    # Start API
python -m src.predict --url X    # Predict URL
python -m src.train              # Train model
pytest tests/ -v                 # Run tests
.\experiments\run_all.ps1        # Experiments
```

**That's it! You're ready to go! 🎉**
