# 🪟 Windows-এ চালানোর সহজ গাইড

## 📌 প্রথমে যা লাগবে (Prerequisites)

### Option 1: Docker দিয়ে (সবচেয়ে সহজ ✅)

1. **Docker Desktop Install করুন:**
   - যান: https://www.docker.com/products/docker-desktop
   - Download করে install করুন
   - Install হলে Docker Desktop খুলুন

2. **Project Run করুন:**
   ```powershell
   # PowerShell বা Command Prompt খুলুন
   # Project folder-এ যান
   cd C:\path\to\jinia
   
   # Docker দিয়ে run করুন
   docker-compose up
   ```

3. **Browser-এ খুলুন:**
   - যান: http://localhost:8000
   - ব্যাস! Use করা শুরু করুন 🎉

---

### Option 2: Python দিয়ে চালান (Manual)

#### Step 1: Python Install করুন
1. যান: https://www.python.org/downloads/
2. Latest Python (3.8 বা তার উপরে) download করুন
3. Install করার সময় **"Add Python to PATH"** ✅ check করবেন

#### Step 2: Project Setup করুন
```powershell
# PowerShell বা Command Prompt খুলুন
# Project folder-এ যান
cd C:\path\to\jinia

# Virtual environment তৈরি করুন
python -m venv venv

# Virtual environment activate করুন
# PowerShell এ:
.\venv\Scripts\Activate.ps1
# অথবা Command Prompt এ:
.\venv\Scripts\activate.bat

# Dependencies install করুন
pip install -r requirements.txt
```

**⚠️ PowerShell Error হলে:**
```powershell
# এটা run করুন (Admin হিসেবে PowerShell খুলে)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Step 3: Model Train করুন (Optional - Model already আছে)
```powershell
# যদি model folder empty থাকে, তাহলে train করুন
python src/train.py
```

#### Step 4: Website চালান
```powershell
# API/Website start করুন
python src/api.py

# অথবা uvicorn দিয়ে:
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
```

#### Step 5: Browser-এ খুলুন
- যান: http://localhost:8000
- ব্যাস! Use করা শুরু করুন 🎉

---

## 🧪 Test Run করুন

```powershell
# Virtual environment activate করুন (আগে করে থাকলে skip করুন)
.\venv\Scripts\activate

# সব tests run করুন
pytest tests/ -v

# শুধু একটা test file run করুন
pytest tests/test_web_ui.py -v

# Specific test run করুন
pytest tests/test_web_ui.py::test_home_page -v
```

---

## 🎯 দ্রুত Start করার জন্য (Quick Start)

### Docker দিয়ে (1 command):
```powershell
docker-compose up
```

### Python দিয়ে (3 commands):
```powershell
pip install -r requirements.txt
python src/api.py
# Browser এ যান: http://localhost:8000
```

---

## 📱 কিভাবে ব্যবহার করবেন

### Web UI:
1. Browser এ যান: http://localhost:8000
2. URL input box-এ একটা URL দিন
3. "Check URL" button-এ click করুন
4. Result দেখুন (Safe/Phishing)

### API:
```powershell
# PowerShell দিয়ে test করুন
Invoke-RestMethod -Uri "http://localhost:8000/api/predict" -Method POST -ContentType "application/json" -Body '{"url":"http://example.com"}'

# অথবা curl দিয়ে (Git Bash থাকলে)
curl -X POST "http://localhost:8000/api/predict" -H "Content-Type: application/json" -d "{\"url\":\"http://example.com\"}"
```

### Swagger API Docs:
- যান: http://localhost:8000/docs
- এখানে সব API endpoints test করতে পারবেন

---

## ⚙️ Common Issues & Solutions

### ❌ Issue 1: "Python is not recognized"
**Solution:** Python PATH-এ add করতে হবে
- Control Panel → System → Advanced → Environment Variables
- "Path" variable-এ Python folder add করুন

### ❌ Issue 2: "Port 8000 already in use"
**Solution 1:** অন্য port use করুন
```powershell
python src/api.py --port 8001
# অথবা
uvicorn src.api:app --host 0.0.0.0 --port 8001
```

**Solution 2:** Running process kill করুন
```powershell
# PowerShell এ
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process -Force
```

### ❌ Issue 3: "Module not found"
**Solution:** Virtual environment activate করুন এবং dependencies install করুন
```powershell
.\venv\Scripts\activate
pip install -r requirements.txt
```

### ❌ Issue 4: Docker Error
**Solution:** 
- Docker Desktop running আছে কিনা check করুন
- Windows WSL2 enabled আছে কিনা check করুন
- Admin privileges দিয়ে চালান

---

## 📊 System Requirements

### Minimum:
- Windows 10/11 (64-bit)
- 4GB RAM
- 2GB Free Disk Space
- Python 3.8+ অথবা Docker Desktop

### Recommended:
- Windows 11 (64-bit)
- 8GB RAM
- 5GB Free Disk Space
- SSD Storage
- Docker Desktop (latest version)

---

## 🎓 Professor-কে Demo দেওয়ার জন্য

### Demo Steps:
1. **Website খুলুন:** http://localhost:8000
2. **Known Phishing URL test করুন:**
   - `http://paypal-secure-login.tk`
   - `http://facebook-verify.ml`
3. **Legitimate URL test করুন:**
   - `https://www.google.com`
   - `https://www.github.com`
4. **API Documentation দেখান:** http://localhost:8000/docs
5. **History page দেখান:** http://localhost:8000/history
6. **Explain করুন:**
   - 99.5% accuracy
   - 27 advanced features
   - Real-time detection
   - Explainable AI

---

## 📝 Notes

- **Model already trained:** `models/` folder এ trained model আছে
- **Data ready:** `data/` folder এ dataset আছে
- **Tests available:** `tests/` folder এ সব tests আছে
- **Logs:** `logs/` folder এ API logs save হবে

---

## 🆘 Help Needed?

1. Check [FINAL.md](FINAL.md) - বিস্তারিত documentation
2. Run: `python src/api.py --help`
3. Check logs: `logs/` folder

---

## ✅ Checklist - Start করার আগে

- [ ] Python 3.8+ installed (অথবা Docker Desktop)
- [ ] Project downloaded/cloned
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Port 8000 free আছে
- [ ] Model files আছে `models/` folder এ
- [ ] Internet connection আছে (URL fetch করার জন্য)

---

## 🚀 One-Line Commands (Copy-Paste করুন)

### Setup (প্রথমবার):
```powershell
python -m venv venv && .\venv\Scripts\activate && pip install -r requirements.txt
```

### Run (প্রতিবার):
```powershell
.\venv\Scripts\activate && python src/api.py
```

### Test (Check করার জন্য):
```powershell
.\venv\Scripts\activate && pytest tests/ -v
```

---

**সবচেয়ে সহজ উপায়:** Docker Desktop install করে `docker-compose up` run করুন! 🎉
