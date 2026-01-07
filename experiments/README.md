# Paper Strengthening Experiments

This directory contains reproducible experiments for strengthening the phishing detection research paper. All experiments are designed to be laptop-friendly, Windows-compatible, and complete in under 2 minutes each.

## 📋 Overview

The experiments package provides:

1. **Domain-Disjoint Split Evaluation** - Ensures train/test splits have no overlapping domains
2. **Baseline Model Comparison** - Compares LogisticRegression, LinearSVC, and RandomForest
3. **Robustness Testing** - Tests model stability against URL variants
4. **Feature Ablation Study** - Evaluates impact of different feature groups

## 🚀 Quick Start (Windows PowerShell)

### Prerequisites

```powershell
# Navigate to project directory
cd C:\path\to\jinia

# Create and activate virtual environment (if not already done)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Run All Experiments

```powershell
# Run all experiments sequentially
.\experiments\run_all.ps1
```

This will:
- Create domain-disjoint splits
- Train and evaluate baseline models
- Test robustness on URL variants
- Perform feature ablation analysis
- Save all results to `reports/`

**Expected runtime:** 5-10 minutes total

### Run Individual Experiments

#### 1. Domain-Disjoint Split Evaluation

```powershell
python experiments\domain_split_eval.py --seed 42 --n_estimators 80
```

**What it does:**
- Splits dataset by domain (no domain appears in multiple sets)
- Creates 60/20/20 train/val/holdout splits
- Trains RandomForest model
- Tunes classification threshold on validation set
- Evaluates on holdout set with bootstrap confidence intervals

**Output files:**
- `data/splits/train.csv` - Training set
- `data/splits/val.csv` - Validation set
- `data/splits/holdout.csv` - Holdout set
- `reports/domain_split.json` - Full evaluation report

**Key metrics reported:**
- Accuracy, Precision, Recall, F1, ROC-AUC
- 95% Bootstrap confidence intervals for F1 and ROC-AUC
- Confusion matrix (TP, TN, FP, FN)
- Domain overlap verification (must be 0)

#### 2. Baseline Model Comparison

```powershell
python experiments\baselines.py --seed 42 --n_estimators 80
```

**What it does:**
- Uses the splits created by domain_split_eval.py
- Trains three baseline models:
  - LogisticRegression (liblinear solver)
  - LinearSVC (with probability calibration)
  - RandomForest
- Evaluates all models on holdout set

**Output files:**
- `reports/baselines.csv` - Results table (CSV format)
- `reports/baselines.md` - Results table (Markdown format)
- `reports/baselines.json` - Detailed results with timing

**Example output:**

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Runtime (s) |
|-------|----------|-----------|--------|-----|---------|-------------|
| LogisticRegression | 0.8756 | 0.8654 | 0.8812 | 0.8732 | 0.9234 | 3.45 |
| LinearSVC | 0.8723 | 0.8598 | 0.8801 | 0.8698 | 0.9187 | 12.67 |
| RandomForest | 0.9012 | 0.8967 | 0.9034 | 0.9001 | 0.9512 | 8.23 |

#### 3. Robustness Evaluation

```powershell
python experiments\robustness.py --seed 42 --sample_size 50
```

**What it does:**
- Samples 50 URLs from holdout set
- Generates URL variants without network calls:
  - Scheme toggle (http ↔ https)
  - www prefix addition/removal
  - Query parameter reordering
  - Trailing slash toggle
- Computes stability: % of variants with same prediction as original

**Output files:**
- `reports/robustness.json` - Per-URL stability scores and aggregate statistics

**Key metrics:**
- Mean stability score
- Median stability score
- Percentage of fully stable URLs (stability = 1.0)

#### 4. Feature Ablation Study

```powershell
python experiments\ablation.py --seed 42 --n_estimators 80
```

**What it does:**
- Trains and evaluates models with different feature configurations:
  1. Full features (baseline)
  2. Exclude TLD-related features
  3. Exclude scheme-related features
- Uses same splits and model settings for fair comparison

**Output files:**
- `reports/ablation.csv` - Results table (CSV format)
- `reports/ablation.md` - Results table with removed feature lists
- `reports/ablation.json` - Detailed results

**Example output:**

| Configuration | Num Features | Accuracy | Precision | Recall | F1 | ROC-AUC | Runtime (s) |
|---------------|--------------|----------|-----------|--------|-----|---------|-------------|
| Full features | 42 | 0.9012 | 0.8967 | 0.9034 | 0.9001 | 0.9512 | 8.23 |
| Exclude TLD features | 39 | 0.8945 | 0.8901 | 0.8978 | 0.8939 | 0.9456 | 7.89 |
| Exclude scheme features | 40 | 0.8890 | 0.8834 | 0.8923 | 0.8878 | 0.9401 | 8.01 |

## 📊 Results for Paper

After running all experiments, you'll have the following tables ready for your paper:

### Table 1: Domain-Disjoint Split Performance

```
Metric          Value       95% CI
----------------------------------------
Accuracy        0.9012      -
Precision       0.8967      -
Recall          0.9034      -
F1 Score        0.9001      [0.8876, 0.9123]
ROC-AUC         0.9512      [0.9398, 0.9621]
```

*From: `reports/domain_split.json`*

### Table 2: Baseline Model Comparison

```
Model                   Accuracy  F1      ROC-AUC
---------------------------------------------------
LogisticRegression      0.8756    0.8732  0.9234
LinearSVC               0.8723    0.8698  0.9187
RandomForest (ours)     0.9012    0.9001  0.9512
```

*From: `reports/baselines.csv` or `reports/baselines.md`*

### Table 3: Feature Ablation Analysis

```
Configuration           Features  Accuracy  F1      ROC-AUC
------------------------------------------------------------
Full features           42        0.9012    0.9001  0.9512
Without TLD features    39        0.8945    0.8939  0.9456
Without scheme features 40        0.8890    0.8878  0.9401
```

*From: `reports/ablation.csv` or `reports/ablation.md`*

### Table 4: Robustness Metrics

```
Metric                      Value
------------------------------------
Mean stability              0.847
Median stability            0.875
Fully stable URLs           42.0%
```

*From: `reports/robustness.json`*

## 🔬 Testing

Run the experiment tests:

```powershell
# Run all experiment tests
pytest tests/test_experiments.py -v

# Run specific test
pytest tests/test_experiments.py::TestDomainSplit::test_domain_overlap_detection -v
```

**Test coverage:**
- Domain overlap detection (ensures 0 overlap in splits)
- Bootstrap CI determinism and validity
- URL variant generation and validity
- Metrics computation correctness

## ⚙️ Configuration Options

### Common Arguments

All experiment scripts support these arguments:

- `--seed` - Random seed for reproducibility (default: 42)
- `--report_dir` - Directory to save reports (default: `reports`)
- `--split_dir` - Directory with split files (default: `data/splits`)

### Model-specific Arguments

- `--n_estimators` - Number of trees for RandomForest (default: 80)
- `--max_depth` - Maximum tree depth (default: None)
- `--threshold_metric` - Metric for threshold tuning: `f1` or `balanced` (default: `f1`)

### Experiment-specific Arguments

**domain_split_eval.py:**
- `--data` - Path to main dataset CSV (default: `data/dataset_large.csv`)
- `--holdout` - Path to separate holdout CSV (optional)

**robustness.py:**
- `--sample_size` - Number of URLs to test (default: 50)

## 🛠️ Implementation Notes

### Design Principles

1. **No Network Calls** - All experiments run offline using pre-downloaded data
2. **Deterministic** - Fixed seed (42) ensures reproducibility
3. **Fast** - Each experiment completes in < 2 minutes on a laptop
4. **Windows-Friendly** - Uses pathlib for cross-platform paths
5. **Reuses Existing Code** - Leverages FeatureExtractor and existing utilities

### Feature Extraction

All experiments use:
- `include_host=True` - Include host-based features
- `include_html=False` - Disable HTML features (no network/crawling)
- Standard feature extraction pipeline from `src/features.py`

### Data Handling

- Domain extraction uses `src/domain_utils.py`
- Splits preserve label distribution
- Missing values are handled gracefully
- Feature sets are aligned across train/test

## 📝 Citing Results

When using these experiments in your paper, mention:

- **Domain-disjoint splitting:** "We ensured no domain appeared in both training and holdout sets (verified: 0 overlapping domains)."
- **Bootstrap confidence intervals:** "95% confidence intervals computed using 1,000 bootstrap samples."
- **Robustness testing:** "Evaluated stability across URL variants (scheme, www, query params, trailing slash) without network access."
- **Reproducibility:** "All experiments are deterministic (seed=42) and complete in < 10 minutes on a standard laptop."

## 🐛 Troubleshooting

### Split files not found

**Error:** `Split files not found. Run domain_split_eval.py first.`

**Solution:**
```powershell
# Run domain split first to create split files
python experiments\domain_split_eval.py
```

### PowerShell execution policy error

**Error:** `run_all.ps1 cannot be loaded because running scripts is disabled`

**Solution:**
```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again
.\experiments\run_all.ps1
```

### Module import errors

**Error:** `ModuleNotFoundError: No module named 'src'`

**Solution:**
```powershell
# Ensure you're in the project root directory
cd C:\path\to\jinia

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Verify Python can find modules
python -c "import src; print('OK')"
```

### Out of memory

**Solution:**
```powershell
# Reduce sample sizes
python experiments\robustness.py --sample_size 25
python experiments\domain_split_eval.py --n_estimators 40
```

## 📚 Additional Resources

- **Main training script:** `src/train.py`
- **Feature extraction:** `src/features.py`
- **Domain utilities:** `src/domain_utils.py`
- **API documentation:** See `WINDOWS_SETUP.md` for running the web interface

## 🤝 Contributing

When adding new experiments:

1. Follow the same structure as existing scripts
2. Use `experiments/utils_metrics.py` for metrics computation
3. Add tests to `tests/test_experiments.py`
4. Update this README with usage instructions
5. Keep runtime < 2 minutes on a laptop

## 📄 License

Same as the main project.
