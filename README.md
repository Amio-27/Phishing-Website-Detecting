# Phishing Website Detection System

A machine-learning project that analyzes a URL and estimates whether it is **legitimate** or **phishing**. The repository includes a browser-based scanner, a FastAPI REST API, a command-line interface, a saved Random Forest model, prediction history, explainability, security checks, and reproducible evaluation experiments.

> [!IMPORTANT]
> This is a research and educational project, not a replacement for a browser security service, threat-intelligence platform, or professional security review. The included datasets contain generated URLs, and the recorded evaluation results should not be treated as guaranteed real-world performance.

## What Has Been Implemented

- **Web scanner** for submitting a URL and viewing its prediction, phishing score, confidence, threshold, and important features
- **REST API** built with FastAPI for single and batch URL predictions
- **Command-line prediction** for one URL or a text file of URLs
- **Random Forest detection model** trained from URL and hostname features
- **27-feature extraction pipeline** covering URL structure, suspicious patterns, entropy, TLD information, and hostname properties
- **Probability calibration** using isotonic or sigmoid calibration
- **Custom decision threshold** optimized from validation predictions instead of always using `0.5`
- **Prediction explanations** based on feature values and saved permutation importance
- **SQLite history database** for saved scans, statistics, filtering, and record cleanup
- **Parallel batch prediction** using a thread pool, with a maximum of 100 URLs per API request
- **SSRF protection** that rejects localhost, private, loopback, link-local, reserved, and otherwise unsafe targets
- **In-memory TTL caches** for DNS, SSL, and HTTP operations
- **Domain-disjoint evaluation** to prevent the same registrable domain from appearing across train, validation, and holdout splits
- **Baseline comparison**, **feature ablation**, and **URL-variant robustness** experiments
- **Docker Compose**, Windows PowerShell helpers, and a GitHub Actions workflow

## How the System Works

```text
URL submitted by user
        │
        ▼
Safety validation and URL normalization
        │
        ▼
27 lexical and hostname features are extracted
        │
        ▼
Calibrated Random Forest produces class probabilities
        │
        ▼
Saved decision threshold converts the phishing score into a label
        │
        ├──► Result and feature explanation
        └──► Prediction saved in SQLite history
```

The saved model uses URL-based analysis only. HTML-content extraction exists in the feature extractor, but it is disabled in the current model metadata (`include_html: false`).

## Extracted Features

The saved model expects 27 features:

| Group | Examples |
| --- | --- |
| URL size and structure | URL, domain, path, and query length; dots; slashes; parameters; subdomains |
| Suspicious characters | Hyphens, underscores, digits, `@`, ports, and double-slash redirects |
| Security and syntax | HTTPS usage, IP-address URLs, dash in domain, and special-character ratio |
| Suspicious patterns | Suspicious words, suspicious TLDs, URL entropy, and shortened URLs |
| Host information | Known suffix/TLD, hostname length, and `www` presence |

The optional HTML feature set can inspect forms, password fields, hidden inputs, links, scripts, images, iframes, popups, titles, favicons, and external-link ratios. It is not used by the included trained model.

## Recorded Model Results

The following numbers come from the committed model metadata and experiment reports. They were recorded on **January 4, 2026** and were not independently reproduced as part of this README update.

### Saved model evaluation

| Evaluation set | Samples | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Internal test set | 408 | 99.51% | 99.53% | 99.53% | 99.53% | 99.99% |
| Separate holdout set | 210 | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

The saved model uses isotonic calibration and an F1-optimized phishing threshold of approximately `0.6711`.

### Domain-disjoint experiment

The stricter domain-disjoint experiment contains 1,231 training, 445 validation, and 384 holdout rows across non-overlapping registrable domains.

| Metric | Recorded value |
| --- | ---: |
| Domain overlap | 0 |
| Holdout accuracy | 99.22% |
| Holdout precision | 98.63% |
| Holdout recall | 100.00% |
| Holdout F1 | 99.31% |
| Holdout ROC-AUC | 100.00% |

The committed robustness experiment tested 50 URLs and recorded `0.96` mean prediction stability, with 90% of the tested URLs fully stable under its generated URL variations.

These results are unusually high because the dataset includes synthetic phishing patterns and generated legitimate URL variations. Real-world performance may be lower, especially for new attack styles, compromised legitimate domains, URL shorteners, internationalized domains, and attacks that require page-content or behavioral analysis.

## Technology Stack

- Python 3.11 recommended
- FastAPI and Uvicorn
- scikit-learn
- pandas and NumPy
- Jinja2 templates
- SQLite
- joblib
- requests, Beautiful Soup, and tldextract
- pytest
- Docker and Docker Compose

## Project Structure

```text
.
├── src/
│   ├── api.py                 # FastAPI endpoints and web routes
│   ├── predict.py             # CLI and prediction service
│   ├── train.py               # Training, calibration, thresholding, and saving
│   ├── features.py            # URL, host, and optional HTML feature extraction
│   ├── explainability.py      # Global importance and local explanations
│   ├── database.py            # SQLite prediction history
│   ├── utils.py               # URL validation, normalization, and safe fetching
│   ├── cache.py               # TTL caches
│   ├── domain_split.py        # Domain-disjoint dataset splitting
│   └── robustness_eval.py     # Extended robustness pipeline
├── experiments/               # Domain split, baselines, ablation, and robustness
├── scripts/                   # Dataset expansion and synthetic URL generation
├── models/                    # Saved model, metadata, feature list, and importance
├── data/                      # Datasets, saved splits, and SQLite database
├── reports/                   # Committed experiment results
├── templates/                 # Web interface templates
├── static/                    # Web interface styles
├── tests/                     # Unit, API, UI, security, and experiment tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── run.ps1                    # Windows command helper
```

## Getting Started

### Prerequisites

- Python 3.11 is recommended because it matches the Docker image and CI configuration.
- Git is needed only if you are cloning the repository.
- Docker Desktop is optional.

### 1. Clone the repository

```bash
git clone https://github.com/amio27/Phishing-Website-Detecting.git
cd Phishing-Website-Detecting
```

### 2. Create a virtual environment

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install psutil
```

`psutil` is listed separately because the `/health` endpoint imports it, but it is not currently present in `requirements.txt`.

### 4. Start the application

```bash
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```

Open the following pages:

- Web scanner: <http://127.0.0.1:8000/>
- Scan history: <http://127.0.0.1:8000/history-page>
- Project information: <http://127.0.0.1:8000/about>
- Swagger API documentation: <http://127.0.0.1:8000/docs>
- ReDoc API documentation: <http://127.0.0.1:8000/redoc>
- Health status: <http://127.0.0.1:8000/health>

The application loads the committed files in `models/` during startup, so training is not required before the first scan.

## Using the Command Line

Check one URL:

```bash
python -m src.predict --url "https://example.com"
```

Check URLs from a text file, one URL per line:

```bash
python -m src.predict --file urls.txt --output predictions.json
```

The CLI stores successful predictions in `data/predictions.db` by default.

Windows users can also use the PowerShell helper:

```powershell
.\run.ps1 web
.\run.ps1 predict
.\run.ps1 train
.\run.ps1 test
.\run.ps1 experiments
```

## REST API

### Main endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Model, database, cache, and system health |
| `POST` | `/predict` | Analyze one URL |
| `POST` | `/predict/batch` | Analyze up to 100 URLs |
| `POST` | `/explain` | Return a prediction and its important features |
| `GET` | `/history` | Return recent or URL-filtered prediction history |
| `GET` | `/statistics` | Return scan and model statistics |
| `GET` | `/model/info` | Return saved model metadata |
| `DELETE` | `/history/cleanup` | Delete records older than a selected number of days |
| `GET` | `/cache/stats` | Return DNS, SSL, and HTTP cache statistics |
| `POST` | `/cache/clear` | Clear all in-memory caches |

### Single prediction example

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

Example response shape:

```json
{
  "url": "https://example.com",
  "prediction": 0,
  "label": "LEGITIMATE",
  "confidence": 1.0,
  "probabilities": {
    "legitimate": 1.0,
    "phishing": 0.0
  },
  "execution_time": 0.04
}
```

The exact values depend on the saved model. A prediction of `0` means legitimate and `1` means phishing.

### Batch prediction example

```bash
curl -X POST "http://127.0.0.1:8000/predict/batch?parallel=true" \
  -H "Content-Type: application/json" \
  -d '{
    "urls": [
      "https://example.com",
      "http://verify-account.example/login"
    ]
  }'
```

## Training a New Model

To train with the committed main and holdout datasets:

```bash
python -m src.train \
  --data data/dataset_large.csv \
  --holdout data/holdout.csv \
  --output models
```

Training performs the following steps:

1. Loads and validates the dataset.
2. Normalizes URLs for deduplication.
3. Extracts model features.
4. Creates train, validation, and test partitions.
5. Trains a class-balanced Random Forest.
6. Selects a calibration method.
7. Optimizes the classification threshold.
8. Evaluates the model and saves its artifacts.

Training writes or replaces files inside `models/`. Back up an existing model first if you need to preserve it.

## Reproducing the Experiments

Run the experiments in this order from the repository root:

```bash
python -m experiments.domain_split_eval \
  --data data/dataset_large.csv \
  --report_dir reports \
  --split_dir data/splits

python -m experiments.baselines \
  --split_dir data/splits \
  --report_dir reports

python -m experiments.ablation \
  --split_dir data/splits \
  --report_dir reports

python -m experiments.robustness \
  --split_dir data/splits \
  --report_dir reports
```

Windows users can run all four with:

```powershell
.\experiments\run_all.ps1
```

Generated JSON, CSV, and Markdown summaries are saved in `reports/`.

## Running with Docker Compose

```bash
docker compose up --build
```

Then open <http://127.0.0.1:8000/>. Stop the service with:

```bash
docker compose down
```

The Compose configuration mounts `src/`, `models/`, `data/`, `templates/`, `static/`, and `logs/` into the container. At present, the image may be marked unhealthy unless `psutil` is added to the installed dependencies, because `/health` imports that package.

## Tests and Current Verification Status

Run the complete test suite with:

```bash
python -m pytest tests -q
```

During the README update on **August 31, 2026**, the following checks were run in the current environment:

- Saved model loaded successfully.
- CLI prediction completed successfully for `https://example.com`.
- The Uvicorn application started successfully.
- `/`, `/health`, `/model/info`, and `/history-page` returned HTTP 200 while the real server was running.
- Test suite result: **124 passed and 16 failed**.

The failing tests currently include outdated root/UI expectations, calibration API mismatches, one threshold-metadata key mismatch, small-dataset calibration behavior, and feature-importance expectations for the calibrated model wrapper. Therefore, the repository should not currently be described as having a fully passing test suite.

## Data Notes

- `data/dataset_large.csv` contains 2,060 rows: 1,000 legitimate and 1,060 phishing examples.
- `data/holdout.csv` contains 210 rows: 100 legitimate and 110 phishing examples.
- Legitimate examples are generated from a maintained list of well-known domains and URL path variations.
- Phishing examples include synthetically generated brand impersonation, suspicious TLDs, IP-based URLs, misleading `@` syntax, typosquatting, suspicious paths, and query parameters.
- The dataset expansion script can also request verified phishing URLs from the public PhishTank feed, but the exact provenance of every committed row is not stored in a row-level manifest.

Because much of the included data is pattern-generated, use a larger, recent, independently sourced, and carefully labeled dataset before making real security claims.

## Security and Limitations

- The API checks URL safety before prediction and blocks private or local network targets.
- The detector mainly examines URL text and hostname properties; it does not perform full browser rendering, JavaScript execution, reputation lookup, page screenshot analysis, or credential-form behavior analysis.
- A legitimate result does not prove that a site is safe. A legitimate domain can be compromised, redirect to a malicious destination, or serve different content later.
- A phishing result is a model estimate and may be a false positive.
- The API has no authentication layer. Do not expose it directly to the public internet without authentication, HTTPS, request limits, monitoring, and deployment hardening.
- Prediction history contains submitted URLs. Review retention and privacy requirements before using real user data.

## Additional Documentation

- [`FINAL.md`](FINAL.md) — detailed project and presentation guide
- [`QUICK_COMMANDS.md`](QUICK_COMMANDS.md) — common commands
- [`WINDOWS_SETUP.md`](WINDOWS_SETUP.md) — Windows setup instructions
- [`EXPERIMENTS_QUICKSTART.md`](EXPERIMENTS_QUICKSTART.md) — experiment quick start
- [`experiments/README.md`](experiments/README.md) — experiment design and outputs

## License

No license file is currently included in this repository. Unless the owner adds a license, normal copyright restrictions apply to reuse, modification, and redistribution.
