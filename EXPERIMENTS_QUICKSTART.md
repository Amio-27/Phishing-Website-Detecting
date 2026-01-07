# Quick Start Guide - Paper Strengthening Experiments

## What Was Implemented

✅ **Complete experiment suite** for paper strengthening  
✅ **All Windows-compatible** with PowerShell scripts  
✅ **Reproducible** (seed=42) and deterministic  
✅ **Fast** (< 2 minutes per experiment)  
✅ **No network calls** (offline operation)  

## Files Created

### Experiments
- `experiments/__init__.py` - Package initialization
- `experiments/utils_metrics.py` - Metrics and bootstrap CI utilities
- `experiments/domain_split_eval.py` - Domain-disjoint split with threshold tuning
- `experiments/baselines.py` - Baseline model comparison
- `experiments/robustness.py` - Robustness evaluation on URL variants
- `experiments/ablation.py` - Feature ablation study
- `experiments/run_all.ps1` - PowerShell script to run all experiments
- `experiments/README.md` - Comprehensive documentation

### Tests
- `tests/test_experiments.py` - Unit tests for experiments

### Documentation
- Updated `FINAL.md` with experiments section

### Directories
- `data/splits/` - Will contain train/val/holdout split files
- `reports/` - Will contain all experiment results

## How to Run

### Option 1: Run All Experiments (Recommended)

```powershell
# Navigate to project directory
cd C:\Users\hemch\OneDrive\Desktop\jinia

# Activate virtual environment (if needed)
.\.venv\Scripts\Activate.ps1

# Run all experiments
.\experiments\run_all.ps1
```

**Expected Output:**
- `data/splits/train.csv`, `val.csv`, `holdout.csv` - Data splits
- `reports/domain_split.json` - Domain split results with bootstrap CI
- `reports/baselines.csv` and `baselines.md` - Baseline comparison table
- `reports/robustness.json` - Robustness stability metrics
- `reports/ablation.csv` and `ablation.md` - Ablation study results
- `reports/run_all.log` - Complete execution log

**Expected Runtime:** 5-10 minutes total

### Option 2: Run Individual Experiments

```powershell
# 1. Create domain-disjoint splits and evaluate
python experiments\domain_split_eval.py

# 2. Compare baseline models
python experiments\baselines.py

# 3. Test robustness
python experiments\robustness.py --sample_size 50

# 4. Feature ablation
python experiments\ablation.py
```

## Key Features

### 1. Domain-Disjoint Split
- **No domain overlap** between train/val/holdout (verified)
- Threshold tuning on validation set (F1 or balanced accuracy)
- Bootstrap confidence intervals (n=1000) for F1 and ROC-AUC
- Saves split CSVs for reproducibility

### 2. Baseline Comparison
- Three models: LogisticRegression, LinearSVC (calibrated), RandomForest
- Same feature extraction pipeline
- Same domain-disjoint splits
- Reports runtime for each model

### 3. Robustness Evaluation
- Tests model stability on URL variants:
  - Scheme toggle (http ↔ https)
  - www prefix add/remove
  - Query parameter reordering
  - Trailing slash toggle
- No network calls (programmatic variant generation)
- Reports mean/median stability and % fully stable

### 4. Feature Ablation
- Three configurations:
  1. Full features
  2. Exclude TLD features
  3. Exclude scheme features
- Lists which features were removed
- Fair comparison with same splits and settings

## Results for Paper

After running experiments, you'll have:

### Table 1: Domain-Disjoint Performance
**Location:** `reports/domain_split.json`

```
Metric          Value       95% CI
----------------------------------------
Accuracy        X.XXXX      -
Precision       X.XXXX      -
Recall          X.XXXX      -
F1 Score        X.XXXX      [X.XXXX, X.XXXX]
ROC-AUC         X.XXXX      [X.XXXX, X.XXXX]
```

### Table 2: Baseline Comparison
**Location:** `reports/baselines.md` or `reports/baselines.csv`

Ready-to-use Markdown table comparing all three models.

### Table 3: Feature Ablation
**Location:** `reports/ablation.md` or `reports/ablation.csv`

Shows performance with different feature configurations.

### Table 4: Robustness
**Location:** `reports/robustness.json`

Statistics on model stability across URL variants.

## Testing

```powershell
# Run experiment tests
.\.venv\Scripts\python.exe -m pytest tests/test_experiments.py -v

# Or with system Python
python -m pytest tests/test_experiments.py -v
```

**Tests included:**
- ✅ Domain overlap detection (ensures 0 overlap)
- ✅ Bootstrap CI determinism and validity
- ✅ URL variant generation and validity
- ✅ Metrics computation correctness

## Troubleshooting

### "Split files not found"
**Solution:** Run domain_split_eval.py first:
```powershell
python experiments\domain_split_eval.py
```

### PowerShell execution policy error
**Solution:**
```powershell
# Run as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Module import errors
**Solution:** Ensure you're in project root and venv is activated:
```powershell
cd C:\Users\hemch\OneDrive\Desktop\jinia
.\.venv\Scripts\Activate.ps1
```

## Configuration Options

All scripts support:
- `--seed` - Random seed (default: 42)
- `--report_dir` - Report output directory (default: reports)
- `--split_dir` - Split files directory (default: data/splits)
- `--n_estimators` - Number of trees for RF (default: 80)

Example:
```powershell
python experiments\domain_split_eval.py --seed 42 --n_estimators 100
```

## What Makes This Special

1. **No manual splitting** - Domain-disjoint splits are automatic
2. **No network delays** - All experiments run offline
3. **Reproducible** - Fixed seed ensures same results every time
4. **Fast** - Optimized for laptop execution
5. **Windows-friendly** - PowerShell scripts and pathlib
6. **Reuses code** - Leverages existing FeatureExtractor and utilities
7. **Well-tested** - Comprehensive unit tests included
8. **Documented** - Detailed README and inline comments

## Implementation Details

- **No HTML features** (`include_html=False`) to avoid network calls
- **Domain extraction** uses `src/domain_utils.py`
- **Feature extraction** reuses `src/features.py`
- **RandomForest** with 80 trees (n_jobs=-1 for parallelization)
- **Bootstrap CI** with 1000 samples for stable estimates
- **Deterministic** everywhere (numpy, random, sklearn seeded)

## Next Steps

1. ✅ Run all experiments: `.\experiments\run_all.ps1`
2. ✅ Check results in `reports/` folder
3. ✅ Copy tables to paper from Markdown/CSV files
4. ✅ Run tests: `pytest tests/test_experiments.py -v`
5. ✅ Cite methodology in paper (see `experiments/README.md`)

## Paper Writing Tips

When describing in your paper:

**Domain Split:**
> "We ensured domain disjointness by splitting the dataset such that no registrable domain appeared in both training and holdout sets. This was verified programmatically (0 overlapping domains). We report 95% bootstrap confidence intervals computed from 1,000 resamples."

**Robustness:**
> "We evaluated model robustness by generating URL variants (scheme toggling, www prefix changes, query parameter reordering, and trailing slash modifications) and measuring prediction stability. All variants were generated programmatically without network access."

**Reproducibility:**
> "All experiments are deterministic (seed=42) and complete in under 10 minutes on a standard laptop, requiring no external API calls or network access."

## Documentation

- **Comprehensive guide:** `experiments/README.md`
- **Main documentation:** `FINAL.md` (updated with experiments section)
- **Windows setup:** `WINDOWS_SETUP.md`

## Support

All code is self-documenting with inline comments. For issues:
1. Check `experiments/README.md` for detailed documentation
2. Check `reports/run_all.log` for execution logs
3. Run with verbose output to debug specific experiments

---

**Ready to strengthen your paper! 🚀📊**
