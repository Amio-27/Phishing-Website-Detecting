# Baseline Model Comparison

| Model              |   Accuracy |   Precision |   Recall |       F1 |   ROC-AUC |   Runtime (s) |
|:-------------------|-----------:|------------:|---------:|---------:|----------:|--------------:|
| LogisticRegression |   0.986979 |    0.986175 | 0.990741 | 0.988453 |  0.999476 |     0.0185437 |
| LinearSVC          |   0.984375 |    0.986111 | 0.986111 | 0.986111 |  0.999504 |     0.0476971 |
| RandomForest       |   1        |    1        | 1        | 1        |  1        |     0.187751  |

**Configuration:**
- Random seed: 42
- RandomForest n_estimators: 80
- Feature extraction: include_html=False
