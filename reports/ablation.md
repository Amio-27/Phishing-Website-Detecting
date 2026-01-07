# Feature Ablation Study

| Configuration           |   Num Features |   Accuracy |   Precision |   Recall |       F1 |   ROC-AUC |   Runtime (s) |
|:------------------------|---------------:|-----------:|------------:|---------:|---------:|----------:|--------------:|
| Full features           |             27 |   1        |    1        | 1        | 1        |  1        |      0.200228 |
| Exclude TLD features    |             24 |   0.973958 |    0.990476 | 0.962963 | 0.976526 |  0.995549 |      0.198465 |
| Exclude scheme features |             25 |   0.997396 |    0.995392 | 1        | 0.997691 |  0.999835 |      0.199432 |

## Removed Features

**TLD-related features:** domain_has_suffix, domain_is_known_tld, suspicious_tld

**Scheme-related features:** has_port, is_https

**Configuration:**
- Random seed: 42
- RandomForest n_estimators: 80
- Feature extraction: include_html=False
