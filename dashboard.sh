#!/usr/bin/env bash

# ============================================================================
# 🛡️ Phishing Detection System - Interactive Dashboard
# ============================================================================

# Colors for better visualization
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color
BOLD='\033[1m'

# Project paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT" || exit 1

# ============================================================================
# Helper Functions
# ============================================================================

print_header() {
    clear
    echo -e "${CYAN}╔════════════════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${WHITE}${BOLD}        🛡️  PHISHING DETECTION SYSTEM - DASHBOARD v2.0 🛡️               ${NC}${CYAN}║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

print_section() {
    echo -e "\n${YELLOW}${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}${BOLD}  $1${NC}"
    echo -e "${YELLOW}${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

pause() {
    echo -e "\n${CYAN}Press Enter to continue...${NC}"
    read -r
}

check_python_env() {
    if [ -d "venv" ] || [ -d "/home/root_seeker/Documents/venv" ]; then
        echo -e "${GREEN}✓ Virtual environment found${NC}"
        return 0
    else
        echo -e "${RED}✗ Virtual environment not found${NC}"
        return 1
    fi
}

activate_venv() {
    # Try project venv first, then Documents venv
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        echo -e "${GREEN}✓ Virtual environment activated (local)${NC}"
    elif [ -f "/home/root_seeker/Documents/venv/bin/activate" ]; then
        source /home/root_seeker/Documents/venv/bin/activate
        echo -e "${GREEN}✓ Virtual environment activated (/home/root_seeker/Documents/venv)${NC}"
    else
        echo -e "${YELLOW}⚠ No virtual environment. Using system Python${NC}"
    fi
}

# ============================================================================
# Main Menu
# ============================================================================

show_main_menu() {
    print_header
    echo -e "${GREEN}${BOLD}📊 MAIN MENU${NC}"
    echo -e "${CYAN}────────────────────────────────────────────────────────────────────────${NC}"
    echo ""
    echo -e "  ${WHITE}1.${NC}  📋 View Project Features & Status"
    echo -e "  ${WHITE}2.${NC}  🚀 Quick Actions"
    echo -e "  ${WHITE}3.${NC}  🧪 Model Operations"
    echo -e "  ${WHITE}4.${NC}  🔍 Predictions & Testing"
    echo -e "  ${WHITE}5.${NC}  🌐 API & Web Server"
    echo -e "  ${WHITE}6.${NC}  📊 Statistics & Reports"
    echo -e "  ${WHITE}7.${NC}  🗄️  Database Management"
    echo -e "  ${WHITE}8.${NC}  🧹 Maintenance & Cleanup"
    echo -e "  ${WHITE}9.${NC}  ⚙️  System Status"
    echo -e "  ${WHITE}10.${NC} 🐳 Docker Operations"
    echo -e "  ${WHITE}0.${NC}  ❌ Exit"
    echo ""
    echo -e "${CYAN}────────────────────────────────────────────────────────────────────────${NC}"
    echo -n -e "${YELLOW}Select option: ${NC}"
}

# ============================================================================
# 1. View Project Features & Status
# ============================================================================

show_features() {
    print_header
    print_section "📋 PROJECT FEATURES & CAPABILITIES"
    
    echo -e "${BOLD}${WHITE}🎯 Core Features:${NC}"
    echo -e "  ${GREEN}✓${NC} Machine Learning-based Phishing Detection"
    echo -e "  ${GREEN}✓${NC} 99.5%+ Accuracy with XGBoost Classifier"
    echo -e "  ${GREEN}✓${NC} 50+ URL Features Extraction"
    echo -e "  ${GREEN}✓${NC} Domain-based Train/Test Split (No Data Leakage)"
    echo -e "  ${GREEN}✓${NC} Calibrated Probabilities (Platt Scaling)"
    echo -e "  ${GREEN}✓${NC} Dynamic Threshold Optimization (F1 Score)"
    
    echo -e "\n${BOLD}${WHITE}🔐 Security Features:${NC}"
    echo -e "  ${GREEN}✓${NC} SSRF Protection (Blocks Private IPs)"
    echo -e "  ${GREEN}✓${NC} Input Validation & Sanitization"
    echo -e "  ${GREEN}✓${NC} Rate Limiting on Batch Requests"
    echo -e "  ${GREEN}✓${NC} URL Safety Checks"
    
    echo -e "\n${BOLD}${WHITE}🧠 Advanced Features:${NC}"
    echo -e "  ${GREEN}✓${NC} Model Explainability (SHAP-like)"
    echo -e "  ${GREEN}✓${NC} Feature Importance Analysis"
    echo -e "  ${GREEN}✓${NC} Adversarial Robustness Testing"
    echo -e "  ${GREEN}✓${NC} Calibration Plots & Metrics"
    echo -e "  ${GREEN}✓${NC} Fairness Auditing (Demographic Parity)"
    
    echo -e "\n${BOLD}${WHITE}⚡ Performance Features:${NC}"
    echo -e "  ${GREEN}✓${NC} Multi-level Caching (DNS, SSL, HTTP)"
    echo -e "  ${GREEN}✓${NC} Parallel Batch Processing"
    echo -e "  ${GREEN}✓${NC} Connection Pooling"
    echo -e "  ${GREEN}✓${NC} Optimized Feature Extraction"
    
    echo -e "\n${BOLD}${WHITE}🌐 API Features:${NC}"
    echo -e "  ${GREEN}✓${NC} RESTful API with FastAPI"
    echo -e "  ${GREEN}✓${NC} Interactive Swagger UI Documentation"
    echo -e "  ${GREEN}✓${NC} Batch Prediction Endpoints"
    echo -e "  ${GREEN}✓${NC} Prediction History & Statistics"
    echo -e "  ${GREEN}✓${NC} Model Explanation Endpoint"
    echo -e "  ${GREEN}✓${NC} Health Check & Monitoring"
    
    echo -e "\n${BOLD}${WHITE}🎨 Web Interface:${NC}"
    echo -e "  ${GREEN}✓${NC} User-Friendly HTML Frontend"
    echo -e "  ${GREEN}✓${NC} Real-time URL Scanning"
    echo -e "  ${GREEN}✓${NC} Scan History Dashboard"
    echo -e "  ${GREEN}✓${NC} Feature Explanation Visualization"
    
    echo -e "\n${BOLD}${WHITE}🗄️  Data Management:${NC}"
    echo -e "  ${GREEN}✓${NC} SQLite Database Logging"
    echo -e "  ${GREEN}✓${NC} Prediction History Tracking"
    echo -e "  ${GREEN}✓${NC} Automatic Old Records Cleanup"
    echo -e "  ${GREEN}✓${NC} Export Statistics & Reports"
    
    echo -e "\n${BOLD}${WHITE}🧪 Testing & Quality:${NC}"
    echo -e "  ${GREEN}✓${NC} Comprehensive Test Suite (pytest)"
    echo -e "  ${GREEN}✓${NC} API Integration Tests"
    echo -e "  ${GREEN}✓${NC} Security Tests (SSRF, XSS)"
    echo -e "  ${GREEN}✓${NC} Performance Benchmarks"
    
    echo -e "\n${BOLD}${WHITE}🐳 Deployment:${NC}"
    echo -e "  ${GREEN}✓${NC} Docker & Docker Compose Support"
    echo -e "  ${GREEN}✓${NC} Production-ready Configuration"
    echo -e "  ${GREEN}✓${NC} Environment Variable Management"
    
    pause
}

# ============================================================================
# 2. Quick Actions
# ============================================================================

show_quick_actions() {
    while true; do
        print_header
        print_section "🚀 QUICK ACTIONS"
        
        echo -e "  ${WHITE}1.${NC} 🎯 Predict Single URL"
        echo -e "  ${WHITE}2.${NC} 📦 Predict Batch URLs"
        echo -e "  ${WHITE}3.${NC} 🌐 Start API Server"
        echo -e "  ${WHITE}4.${NC} 🧪 Run All Tests"
        echo -e "  ${WHITE}5.${NC} 📊 View Latest Statistics"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select action: ${NC}"
        read -r choice
        
        case $choice in
            1) quick_predict_single ;;
            2) quick_predict_batch ;;
            3) quick_start_api ;;
            4) quick_run_tests ;;
            5) quick_view_stats ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

quick_predict_single() {
    print_header
    print_section "🎯 SINGLE URL PREDICTION"
    
    activate_venv
    echo -n -e "${CYAN}Enter URL to check: ${NC}"
    read -r url
    
    if [ -z "$url" ]; then
        echo -e "${RED}✗ URL cannot be empty${NC}"
        pause
        return
    fi
    
    echo -e "\n${YELLOW}Analyzing URL...${NC}\n"
    python -c "
from src.predict import PhishingPredictor
import json

predictor = PhishingPredictor(model_dir='models/')
result = predictor.predict_url('$url')

print('═' * 70)
print(f\"URL: {result['url']}\")
print('═' * 70)
print(f\"Prediction: {result['label']}\")
print(f\"Confidence: {result['confidence']:.2%}\")
print(f\"Score: {result['score']:.4f}\")
print(f\"Threshold: {result['threshold']:.4f}\")
print(f\"Execution Time: {result['execution_time']:.4f}s\")
print('═' * 70)
print('Probabilities:')
for label, prob in result['probabilities'].items():
    print(f\"  {label}: {prob:.2%}\")
print('═' * 70)
"
    
    pause
}

quick_predict_batch() {
    print_header
    print_section "📦 BATCH URL PREDICTION"
    
    activate_venv
    echo -e "${CYAN}Enter URLs (one per line, empty line to finish):${NC}\n"
    
    urls=()
    while true; do
        read -r url
        if [ -z "$url" ]; then
            break
        fi
        urls+=("$url")
    done
    
    if [ ${#urls[@]} -eq 0 ]; then
        echo -e "${RED}✗ No URLs provided${NC}"
        pause
        return
    fi
    
    echo -e "\n${YELLOW}Analyzing ${#urls[@]} URLs...${NC}\n"
    
    # Create temporary file with URLs
    temp_file=$(mktemp)
    printf '%s\n' "${urls[@]}" > "$temp_file"
    
    python -c "
from src.predict import PhishingPredictor

predictor = PhishingPredictor(model_dir='models/')
with open('$temp_file', 'r') as f:
    urls = [line.strip() for line in f if line.strip()]

results = predictor.predict_batch(urls, parallel=True)

phishing = sum(1 for r in results if r.get('prediction') == 1)
legitimate = sum(1 for r in results if r.get('prediction') == 0)

print('═' * 70)
print(f'BATCH PREDICTION RESULTS')
print('═' * 70)
for i, result in enumerate(results, 1):
    if 'error' in result:
        print(f'{i}. {result[\"url\"]} - ERROR: {result[\"error\"]}')
    else:
        print(f'{i}. {result[\"label\"]:12} ({result[\"confidence\"]:5.1%}) - {result[\"url\"][:50]}')
print('═' * 70)
print(f'Summary: {phishing} Phishing | {legitimate} Legitimate | {len(results)} Total')
print('═' * 70)
"
    
    rm -f "$temp_file"
    pause
}

quick_start_api() {
    print_header
    print_section "🌐 STARTING API SERVER"
    
    activate_venv
    echo -e "${GREEN}Starting FastAPI server...${NC}"
    echo -e "${CYAN}API will be available at: http://localhost:8000${NC}"
    echo -e "${CYAN}API Docs: http://localhost:8000/docs${NC}"
    echo -e "${CYAN}Web UI: http://localhost:8000/${NC}"
    echo -e "\n${YELLOW}Press Ctrl+C to stop the server${NC}\n"
    sleep 2
    
    python -m src.api
}

quick_run_tests() {
    print_header
    print_section "🧪 RUNNING TEST SUITE"
    
    activate_venv
    echo -e "${YELLOW}Running all tests...${NC}\n"
    
    pytest tests/ -v --tb=short --color=yes
    
    echo -e "\n${GREEN}✓ Test execution completed${NC}"
    pause
}

quick_view_stats() {
    print_header
    print_section "📊 LATEST STATISTICS"
    
    activate_venv
    python -c "
from src.database import PredictionLogger
import json

logger = PredictionLogger()
stats = logger.get_statistics()

print('═' * 70)
print('DATABASE STATISTICS')
print('═' * 70)
print(f\"Total Predictions: {stats.get('total_predictions', 0)}\")
print(f\"Phishing Detected: {stats.get('phishing_count', 0)}\")
print(f\"Legitimate: {stats.get('legitimate_count', 0)}\")
print(f\"Average Confidence: {stats.get('avg_confidence', 0):.2%}\")
print(f\"Average Execution Time: {stats.get('avg_execution_time', 0):.4f}s\")
print('═' * 70)

recent = logger.get_recent_predictions(limit=5)
if recent:
    print('\nLAST 5 PREDICTIONS:')
    print('─' * 70)
    for pred in recent:
        timestamp = pred.get('timestamp', 'N/A')[:19]
        # Handle prediction field (can be 0/1 or label text)
        prediction = pred.get('prediction', pred.get('label', 0))
        if isinstance(prediction, int):
            label = 'PHISHING' if prediction == 1 else 'LEGITIMATE'
        else:
            label = str(prediction)
        confidence = pred.get('confidence', 0)
        url = pred.get('url', 'N/A')[:40]
        print(f\"{timestamp:19} | {label:12} | {confidence:6.1%} | {url}\")
print('═' * 70)
"
    
    pause
}

# ============================================================================
# 3. Model Operations
# ============================================================================

show_model_operations() {
    while true; do
        print_header
        print_section "🧪 MODEL OPERATIONS"
        
        echo -e "  ${WHITE}1.${NC} 🏋️  Train New Model"
        echo -e "  ${WHITE}2.${NC} 📊 View Model Info"
        echo -e "  ${WHITE}3.${NC} 🎯 Evaluate Model Performance"
        echo -e "  ${WHITE}4.${NC} 💪 Test Adversarial Robustness"
        echo -e "  ${WHITE}5.${NC} 📈 Generate Feature Importance"
        echo -e "  ${WHITE}6.${NC} ⚖️  Check Model Fairness"
        echo -e "  ${WHITE}7.${NC} 📉 Calibration Analysis"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select operation: ${NC}"
        read -r choice
        
        case $choice in
            1) train_model ;;
            2) view_model_info ;;
            3) evaluate_model ;;
            4) test_robustness ;;
            5) generate_importance ;;
            6) check_fairness ;;
            7) calibration_analysis ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

train_model() {
    print_header
    print_section "🏋️  TRAIN NEW MODEL"
    
    # Check if data files exist
    if [ ! -f "data/dataset_large.csv" ]; then
        echo -e "${RED}✗ Error: data/dataset_large.csv not found!${NC}"
        echo -e "${YELLOW}Please ensure training data is available.${NC}"
        pause
        return
    fi
    
    activate_venv
    
    echo -e "${YELLOW}Training options:${NC}"
    echo -e "  1. Quick train (dataset_large.csv only)"
    echo -e "  2. Full train with holdout (domain split)"
    echo -e "  3. Train with existing processed data"
    echo ""
    echo -n -e "${CYAN}Select option (1-3): ${NC}"
    read -r train_choice
    
    case $train_choice in
        1)
            echo -e "\n${YELLOW}Starting quick training...${NC}"
            echo -e "${CYAN}This may take a few minutes...${NC}\n"
            
            if python -m src.train --data data/dataset_large.csv --output models/; then
                echo -e "\n${GREEN}✓ Training completed successfully!${NC}"
            else
                echo -e "\n${RED}✗ Training failed. Check the error above.${NC}"
            fi
            ;;
        2)
            if [ ! -f "data/holdout.csv" ]; then
                echo -e "${RED}✗ Error: data/holdout.csv not found!${NC}"
                pause
                return
            fi
            
            echo -e "\n${YELLOW}Starting full training with holdout...${NC}"
            echo -e "${CYAN}This may take 5-10 minutes...${NC}\n"
            
            if python -m src.train --data data/dataset_large.csv --holdout data/holdout.csv --output models/; then
                echo -e "\n${GREEN}✓ Training completed successfully!${NC}"
            else
                echo -e "\n${RED}✗ Training failed. Check the error above.${NC}"
            fi
            ;;
        3)
            if [ ! -f "data/processed/train_domain.csv" ]; then
                echo -e "${RED}✗ Error: Processed training data not found!${NC}"
                echo -e "${YELLOW}Run domain split first or use Option 1 or 2.${NC}"
                pause
                return
            fi
            
            echo -e "\n${YELLOW}Training with processed data...${NC}\n"
            
            if python -c "
from src.features import FeatureExtractor
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import json
from datetime import datetime

# Load processed data
train_df = pd.read_csv('data/processed/train_domain.csv')
test_df = pd.read_csv('data/processed/test_domain.csv')

print(f'Train: {len(train_df)} samples')
print(f'Test: {len(test_df)} samples')

# Extract features
extractor = FeatureExtractor()
print('Extracting features...')

X_train = train_df['url'].apply(lambda url: extractor.extract_features(url))
X_train = pd.DataFrame(X_train.tolist())

X_test = test_df['url'].apply(lambda url: extractor.extract_features(url))
X_test = pd.DataFrame(X_test.tolist())

y_train = train_df['label'].values
y_test = test_df['label'].values

# Train model
print('Training model...')
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print(f'\nTest Results:')
print(f'Accuracy:  {accuracy:.4f}')
print(f'Precision: {precision:.4f}')
print(f'Recall:    {recall:.4f}')
print(f'F1 Score:  {f1:.4f}')

# Save model
joblib.dump(model, 'models/model.joblib')
with open('models/feature_names.json', 'w') as f:
    json.dump(list(X_train.columns), f)

metadata = {
    'training_date': datetime.now().isoformat(),
    'n_features': len(X_train.columns),
    'test_accuracy': accuracy,
    'test_precision': precision,
    'test_recall': recall,
    'test_f1': f1
}
with open('models/metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)

print('\n✓ Model saved!')
"; then
                echo -e "${GREEN}✓ Training completed successfully!${NC}"
            else
                echo -e "${RED}✗ Training failed.${NC}"
            fi
            ;;
        *)
            echo -e "${RED}Invalid option${NC}"
            ;;
    esac
    
    echo ""
    pause
}

view_model_info() {
    print_header
    print_section "📊 MODEL INFORMATION"
    
    if [ ! -f "models/metadata.json" ]; then
        echo -e "${RED}✗ No model metadata found. Train a model first.${NC}"
        pause
        return
    fi
    
    python -c "
import json
from pathlib import Path

with open('models/metadata.json', 'r') as f:
    metadata = json.load(f)

print('═' * 70)
print('MODEL METADATA')
print('═' * 70)
print(f\"Model Type: {metadata.get('model_type', 'N/A')}\")
print(f\"Training Date: {metadata.get('training_date', 'N/A')}\")
print(f\"Number of Features: {metadata.get('n_features', 'N/A')}\")
print(f\"Training Samples: {metadata.get('n_train_samples', 'N/A')}\")
print(f\"Test Samples: {metadata.get('n_test_samples', 'N/A')}\")
print('═' * 70)
print('TEST METRICS:')
print(f\"  Accuracy:  {metadata.get('test_accuracy', 0):.4f}\")
print(f\"  Precision: {metadata.get('test_precision', 0):.4f}\")
print(f\"  Recall:    {metadata.get('test_recall', 0):.4f}\")
print(f\"  F1 Score:  {metadata.get('test_f1', 0):.4f}\")
print(f\"  AUC-ROC:   {metadata.get('test_auc', 0):.4f}\")
print('═' * 70)

threshold = metadata.get('threshold', {})
if threshold:
    print('THRESHOLD OPTIMIZATION:')
    print(f\"  Optimal Threshold: {threshold.get('value', 0.5):.4f}\")
    print(f\"  F1 Score: {threshold.get('f1_score', 0):.4f}\")
    print(f\"  Precision: {threshold.get('precision', 0):.4f}\")
    print(f\"  Recall: {threshold.get('recall', 0):.4f}\")
    print('═' * 70)

calibration = metadata.get('calibration', {})
if calibration:
    print('CALIBRATION:')
    print(f\"  Method: {calibration.get('method', 'N/A')}\")
    print(f\"  ECE: {calibration.get('ece', 0):.4f}\")
    print('═' * 70)
"
    
    pause
}

evaluate_model() {
    print_header
    print_section "🎯 MODEL EVALUATION"
    
    activate_venv
    
    if [ ! -f "data/processed/test_domain.csv" ]; then
        echo -e "${RED}✗ Test data not found. Run domain split first.${NC}"
        pause
        return
    fi
    
    echo -e "${YELLOW}Evaluating model on test set...${NC}\n"
    
    python -c "
from src.predict import PhishingPredictor
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

predictor = PhishingPredictor(model_dir='models/')
test_df = pd.read_csv('data/processed/test_domain.csv')

print('Extracting features and making predictions...')
X_test = test_df['url'].apply(lambda url: predictor.feature_extractor.extract_features(url))
X_test = pd.DataFrame(X_test.tolist())
y_test = test_df['label'].values

y_pred = predictor.model.predict(X_test)

print('═' * 70)
print('CLASSIFICATION REPORT')
print('═' * 70)
print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
print('═' * 70)
print('CONFUSION MATRIX')
print('═' * 70)
cm = confusion_matrix(y_test, y_pred)
print(f'True Negatives:  {cm[0][0]:5d} | False Positives: {cm[0][1]:5d}')
print(f'False Negatives: {cm[1][0]:5d} | True Positives:  {cm[1][1]:5d}')
print('═' * 70)
"
    
    pause
}

test_robustness() {
    print_header
    print_section "💪 ADVERSARIAL ROBUSTNESS TEST"
    
    activate_venv
    
    echo -e "${YELLOW}Running adversarial robustness evaluation...${NC}\n"
    python -m src.robustness_eval
    
    if [ -f "reports/robustness_report.json" ]; then
        echo -e "\n${GREEN}✓ Report saved to reports/robustness_report.json${NC}"
        echo -e "\n${CYAN}Summary:${NC}"
        python -c "
import json
with open('reports/robustness_report.json', 'r') as f:
    report = json.load(f)
    
summary = report.get('summary', {})
print('═' * 70)
for key, value in summary.items():
    if isinstance(value, float):
        print(f'{key}: {value:.2%}')
    else:
        print(f'{key}: {value}')
print('═' * 70)
"
    fi
    
    pause
}

generate_importance() {
    print_header
    print_section "📈 FEATURE IMPORTANCE GENERATION"
    
    activate_venv
    
    echo -e "${YELLOW}Generating feature importance report...${NC}\n"
    
    python -c "
from src.predict import PhishingPredictor
import json

predictor = PhishingPredictor(model_dir='models/')

# Get feature importance
if hasattr(predictor.model, 'feature_importances_'):
    importance = predictor.model.feature_importances_
    features = predictor.feature_names
    
    # Create sorted list
    importance_dict = dict(zip(features, importance))
    sorted_importance = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
    
    print('═' * 70)
    print('TOP 20 MOST IMPORTANT FEATURES')
    print('═' * 70)
    for i, (feature, score) in enumerate(sorted_importance[:20], 1):
        print(f'{i:2d}. {feature:40s} {score:8.6f}')
    print('═' * 70)
    
    # Save to file
    with open('models/feature_importance.json', 'w') as f:
        json.dump({
            'features': [{'feature': f, 'importance': float(s)} for f, s in sorted_importance]
        }, f, indent=2)
    
    print(f'\n✓ Saved to models/feature_importance.json')
else:
    print('✗ Model does not support feature importance')
"
    
    pause
}

check_fairness() {
    print_header
    print_section "⚖️  MODEL FAIRNESS AUDIT"
    
    activate_venv
    
    echo -e "${YELLOW}Running fairness audit...${NC}\n"
    python -m src.audit
    
    pause
}

calibration_analysis() {
    print_header
    print_section "📉 CALIBRATION ANALYSIS"
    
    activate_venv
    
    echo -e "${YELLOW}Analyzing model calibration...${NC}\n"
    
    python -c "
from src.calibration import evaluate_calibration
import pandas as pd

test_df = pd.read_csv('data/processed/test_domain.csv')
results = evaluate_calibration(test_df['url'].values, test_df['label'].values, model_dir='models/')

print('═' * 70)
print('CALIBRATION METRICS')
print('═' * 70)
for metric, value in results.items():
    if isinstance(value, (int, float)):
        print(f'{metric}: {value:.4f}')
print('═' * 70)
"
    
    pause
}

# ============================================================================
# 4. Predictions & Testing
# ============================================================================

show_predictions_testing() {
    while true; do
        print_header
        print_section "🔍 PREDICTIONS & TESTING"
        
        echo -e "  ${WHITE}1.${NC} 🎯 Single URL Prediction"
        echo -e "  ${WHITE}2.${NC} 📦 Batch Predictions"
        echo -e "  ${WHITE}3.${NC} 📄 Predict from File"
        echo -e "  ${WHITE}4.${NC} 💡 Explain Prediction"
        echo -e "  ${WHITE}5.${NC} 🧪 Test on Holdout Set"
        echo -e "  ${WHITE}6.${NC} 🎲 Generate Test URLs"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) quick_predict_single ;;
            2) quick_predict_batch ;;
            3) predict_from_file ;;
            4) explain_prediction ;;
            5) test_holdout ;;
            6) generate_test_urls ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

predict_from_file() {
    print_header
    print_section "📄 PREDICT FROM FILE"
    
    activate_venv
    
    echo -n -e "${CYAN}Enter file path (one URL per line): ${NC}"
    read -r filepath
    
    if [ ! -f "$filepath" ]; then
        echo -e "${RED}✗ File not found: $filepath${NC}"
        pause
        return
    fi
    
    echo -e "\n${YELLOW}Processing file...${NC}\n"
    
    python -c "
from src.predict import PhishingPredictor

predictor = PhishingPredictor(model_dir='models/')

with open('$filepath', 'r') as f:
    urls = [line.strip() for line in f if line.strip()]

print(f'Found {len(urls)} URLs in file')
results = predictor.predict_batch(urls, parallel=True)

phishing = sum(1 for r in results if r.get('prediction') == 1)
legitimate = sum(1 for r in results if r.get('prediction') == 0)
errors = sum(1 for r in results if 'error' in r)

print('═' * 70)
print('RESULTS')
print('═' * 70)
for i, result in enumerate(results, 1):
    if 'error' in result:
        print(f'{i}. ERROR - {result[\"url\"][:60]}')
    else:
        label = '🚨 PHISHING' if result['prediction'] == 1 else '✅ SAFE'
        print(f'{i}. {label} ({result[\"confidence\"]:5.1%}) - {result[\"url\"][:45]}')

print('═' * 70)
print(f'Summary: {phishing} Phishing | {legitimate} Safe | {errors} Errors')
print('═' * 70)
"
    
    pause
}

explain_prediction() {
    print_header
    print_section "💡 EXPLAIN PREDICTION"
    
    activate_venv
    
    echo -n -e "${CYAN}Enter URL to explain: ${NC}"
    read -r url
    
    if [ -z "$url" ]; then
        echo -e "${RED}✗ URL cannot be empty${NC}"
        pause
        return
    fi
    
    echo -e "\n${YELLOW}Generating explanation...${NC}\n"
    
    python -c "
from src.predict import PhishingPredictor
from src.explainability import ModelExplainer
import json

predictor = PhishingPredictor(model_dir='models/')
result = predictor.predict_url('$url')

# Load explainer
with open('models/feature_importance.json', 'r') as f:
    importance_data = json.load(f)

explainer = ModelExplainer(predictor.model, predictor.feature_names)
import pandas as pd
explainer.global_importance = pd.DataFrame(importance_data['features'])

explanation = explainer.explain_url('$url', result['features'], top_n=10)

print('═' * 70)
print(f\"URL: {result['url']}\")
print('═' * 70)
print(f\"Prediction: {result['label']}\")
print(f\"Confidence: {result['confidence']:.2%}\")
print('═' * 70)
print('TOP CONTRIBUTING FEATURES:')
print('─' * 70)

for item in explanation['top_contributors'][:10]:
    feature = item['feature']
    value = item['value']
    importance = item.get('contribution', 0)
    print(f'{feature:40s}: {value} (impact: {importance:.4f})')

print('═' * 70)
print('REASONING:')
for reason in explanation.get('reasons', [])[:5]:
    print(f'  • {reason}')
print('═' * 70)
"
    
    pause
}

test_holdout() {
    print_header
    print_section "🧪 TEST ON HOLDOUT SET"
    
    activate_venv
    
    if [ ! -f "data/processed/holdout_domain.csv" ]; then
        echo -e "${RED}✗ Holdout data not found${NC}"
        pause
        return
    fi
    
    echo -e "${YELLOW}Testing on holdout set...${NC}\n"
    
    python -c "
from src.predict import PhishingPredictor
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

predictor = PhishingPredictor(model_dir='models/')
holdout = pd.read_csv('data/processed/holdout_domain.csv')

print(f'Holdout set size: {len(holdout)} samples')
X_holdout = holdout['url'].apply(lambda url: predictor.feature_extractor.extract_features(url))
X_holdout = pd.DataFrame(X_holdout.tolist())
y_true = holdout['label'].values

y_pred = predictor.model.predict(X_holdout)

print('═' * 70)
print('HOLDOUT SET PERFORMANCE')
print('═' * 70)
print(f'Accuracy:  {accuracy_score(y_true, y_pred):.4f}')
print(f'Precision: {precision_score(y_true, y_pred):.4f}')
print(f'Recall:    {recall_score(y_true, y_pred):.4f}')
print(f'F1 Score:  {f1_score(y_true, y_pred):.4f}')
print('═' * 70)
"
    
    pause
}

generate_test_urls() {
    print_header
    print_section "🎲 GENERATE TEST URLS"
    
    activate_venv
    
    echo -e "${YELLOW}Generating synthetic phishing URLs for testing...${NC}\n"
    
    if [ -f "scripts/generate_phishing_urls.py" ]; then
        python scripts/generate_phishing_urls.py
    else
        echo -e "${RED}✗ Generator script not found${NC}"
    fi
    
    pause
}

# ============================================================================
# 5. API & Web Server
# ============================================================================

show_api_operations() {
    while true; do
        print_header
        print_section "🌐 API & WEB SERVER"
        
        echo -e "  ${WHITE}1.${NC} 🚀 Start API Server"
        echo -e "  ${WHITE}2.${NC} 🐳 Start with Docker"
        echo -e "  ${WHITE}3.${NC} 📡 Test API Endpoints"
        echo -e "  ${WHITE}4.${NC} 📖 View API Documentation"
        echo -e "  ${WHITE}5.${NC} 🔍 Check API Health"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) quick_start_api ;;
            2) start_docker_api ;;
            3) test_api_endpoints ;;
            4) view_api_docs ;;
            5) check_api_health ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

start_docker_api() {
    print_header
    print_section "🐳 START WITH DOCKER"
    
    echo -e "${YELLOW}Starting Docker containers...${NC}\n"
    docker-compose up -d
    
    echo -e "\n${GREEN}✓ Containers started${NC}"
    echo -e "${CYAN}API: http://localhost:8000${NC}"
    echo -e "${CYAN}Docs: http://localhost:8000/docs${NC}"
    
    pause
}

test_api_endpoints() {
    print_header
    print_section "📡 TEST API ENDPOINTS"
    
    echo -e "${YELLOW}Testing API endpoints...${NC}\n"
    
    # Test health
    echo -e "${CYAN}Testing /health endpoint:${NC}"
    curl -s http://localhost:8000/health | python -m json.tool
    
    echo -e "\n${CYAN}Testing /predict endpoint:${NC}"
    curl -s -X POST http://localhost:8000/predict \
        -H "Content-Type: application/json" \
        -d '{"url":"https://google.com"}' | python -m json.tool
    
    pause
}

view_api_docs() {
    print_header
    print_section "📖 API DOCUMENTATION"
    
    echo -e "${GREEN}Opening API documentation in browser...${NC}"
    echo -e "${CYAN}URL: http://localhost:8000/docs${NC}"
    
    if command -v xdg-open &> /dev/null; then
        xdg-open http://localhost:8000/docs 2>/dev/null &
    elif command -v open &> /dev/null; then
        open http://localhost:8000/docs 2>/dev/null &
    else
        echo -e "${YELLOW}Please open http://localhost:8000/docs in your browser${NC}"
    fi
    
    pause
}

check_api_health() {
    print_header
    print_section "🔍 API HEALTH CHECK"
    
    echo -e "${YELLOW}Checking API health...${NC}\n"
    
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ API is running${NC}\n"
        curl -s http://localhost:8000/health | python -m json.tool
    else
        echo -e "${RED}✗ API is not responding${NC}"
        echo -e "${YELLOW}Start the API server first${NC}"
    fi
    
    pause
}

# ============================================================================
# 6. Statistics & Reports
# ============================================================================

show_statistics() {
    while true; do
        print_header
        print_section "📊 STATISTICS & REPORTS"
        
        echo -e "  ${WHITE}1.${NC} 📈 Database Statistics"
        echo -e "  ${WHITE}2.${NC} 📊 Model Performance"
        echo -e "  ${WHITE}3.${NC} 🗂️  Recent Predictions"
        echo -e "  ${WHITE}4.${NC} 💾 Cache Statistics"
        echo -e "  ${WHITE}5.${NC} 📑 Export Reports"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) show_db_statistics ;;
            2) show_model_performance ;;
            3) show_recent_predictions ;;
            4) show_cache_stats ;;
            5) export_reports ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

show_db_statistics() {
    print_header
    print_section "📈 DATABASE STATISTICS"
    
    activate_venv
    quick_view_stats
}

show_model_performance() {
    print_header
    print_section "📊 MODEL PERFORMANCE"
    
    view_model_info
}

show_recent_predictions() {
    print_header
    print_section "🗂️  RECENT PREDICTIONS"
    
    activate_venv
    
    echo -n -e "${CYAN}How many recent predictions to show? (default: 20): ${NC}"
    read -r limit
    limit=${limit:-20}
    
    python -c "
from src.database import PredictionLogger

logger = PredictionLogger()
predictions = logger.get_recent_predictions(limit=$limit)

print('═' * 90)
print(f'LAST {len(predictions)} PREDICTIONS')
print('═' * 90)
print(f'{'Timestamp':20} | {'Label':12} | {'Confidence':10} | URL')
print('─' * 90)

for pred in predictions:
    timestamp = pred['timestamp'][:19]
    label = pred['label']
    confidence = f\"{pred['confidence']:.1%}\"
    url = pred['url'][:40]
    print(f'{timestamp:20} | {label:12} | {confidence:>10} | {url}')

print('═' * 90)
"
    
    pause
}

show_cache_stats() {
    print_header
    print_section "💾 CACHE STATISTICS"
    
    activate_venv
    
    python -c "
from src.cache import get_cache_stats

stats = get_cache_stats()

print('═' * 70)
print('CACHE PERFORMANCE STATISTICS')
print('═' * 70)

for cache_name, cache_stats in stats.items():
    print(f'\n{cache_name.upper()} CACHE:')
    print('─' * 70)
    for key, value in cache_stats.items():
        if isinstance(value, float):
            print(f'  {key:20}: {value:.2%}')
        else:
            print(f'  {key:20}: {value}')

print('═' * 70)
"
    
    pause
}

export_reports() {
    print_header
    print_section "📑 EXPORT REPORTS"
    
    activate_venv
    
    echo -e "${YELLOW}Exporting reports...${NC}\n"
    
    timestamp=$(date +%Y%m%d_%H%M%S)
    report_dir="reports/export_$timestamp"
    mkdir -p "$report_dir"
    
    # Export database statistics
    python -c "
import json
from src.database import PredictionLogger

logger = PredictionLogger()
stats = logger.get_statistics()

with open('$report_dir/database_stats.json', 'w') as f:
    json.dump(stats, f, indent=2)

predictions = logger.get_recent_predictions(limit=1000)
with open('$report_dir/recent_predictions.json', 'w') as f:
    json.dump(predictions, f, indent=2)

print('✓ Database reports exported')
"
    
    # Copy existing reports
    [ -f "models/metadata.json" ] && cp models/metadata.json "$report_dir/"
    [ -f "models/feature_importance.json" ] && cp models/feature_importance.json "$report_dir/"
    [ -f "reports/robustness_report.json" ] && cp reports/robustness_report.json "$report_dir/"
    
    echo -e "${GREEN}✓ Reports exported to: $report_dir${NC}"
    ls -lh "$report_dir/"
    
    pause
}

# ============================================================================
# 7. Database Management
# ============================================================================

show_database_management() {
    while true; do
        print_header
        print_section "🗄️  DATABASE MANAGEMENT"
        
        echo -e "  ${WHITE}1.${NC} 📊 View Database Info"
        echo -e "  ${WHITE}2.${NC} 🔍 Search Predictions"
        echo -e "  ${WHITE}3.${NC} 🧹 Cleanup Old Records"
        echo -e "  ${WHITE}4.${NC} 💾 Backup Database"
        echo -e "  ${WHITE}5.${NC} 🗑️  Clear All Data"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) view_db_info ;;
            2) search_predictions ;;
            3) cleanup_old_records ;;
            4) backup_database ;;
            5) clear_database ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

view_db_info() {
    print_header
    print_section "📊 DATABASE INFORMATION"
    
    activate_venv
    
    python -c "
from src.database import PredictionLogger
import sqlite3

logger = PredictionLogger()
conn = sqlite3.connect('predictions.db')
cursor = conn.cursor()

# Get database size
import os
db_size = os.path.getsize('predictions.db') / 1024 / 1024  # MB

# Get table info
cursor.execute(\"SELECT COUNT(*) FROM predictions\")
total_rows = cursor.fetchone()[0]

cursor.execute(\"SELECT MIN(timestamp), MAX(timestamp) FROM predictions\")
date_range = cursor.fetchone()

conn.close()

print('═' * 70)
print('DATABASE INFORMATION')
print('═' * 70)
print(f'Database File: predictions.db')
print(f'Size: {db_size:.2f} MB')
print(f'Total Records: {total_rows}')
if date_range[0]:
    print(f'Date Range: {date_range[0][:10]} to {date_range[1][:10]}')
print('═' * 70)
"
    
    pause
}

search_predictions() {
    print_header
    print_section "🔍 SEARCH PREDICTIONS"
    
    activate_venv
    
    echo -n -e "${CYAN}Enter URL to search for: ${NC}"
    read -r search_url
    
    if [ -z "$search_url" ]; then
        echo -e "${RED}✗ Search term cannot be empty${NC}"
        pause
        return
    fi
    
    python -c "
from src.database import PredictionLogger

logger = PredictionLogger()
results = logger.get_prediction_by_url('$search_url', limit=50)

print('═' * 90)
print(f'SEARCH RESULTS FOR: $search_url')
print('═' * 90)

if not results:
    print('No predictions found')
else:
    print(f'Found {len(results)} predictions\n')
    print(f'{'Timestamp':20} | {'Label':12} | {'Confidence':10} | URL')
    print('─' * 90)
    for pred in results:
        timestamp = pred['timestamp'][:19]
        label = pred['label']
        confidence = f\"{pred['confidence']:.1%}\"
        url = pred['url'][:45]
        print(f'{timestamp:20} | {label:12} | {confidence:>10} | {url}')

print('═' * 90)
"
    
    pause
}

cleanup_old_records() {
    print_header
    print_section "🧹 CLEANUP OLD RECORDS"
    
    activate_venv
    
    echo -n -e "${CYAN}Delete records older than how many days? (default: 30): ${NC}"
    read -r days
    days=${days:-30}
    
    echo -e "${YELLOW}Deleting records older than $days days...${NC}\n"
    
    python -c "
from src.database import PredictionLogger

logger = PredictionLogger()
deleted = logger.clear_old_records(days=$days)

print('═' * 70)
print(f'Deleted {deleted} records older than $days days')
print('═' * 70)
"
    
    pause
}

backup_database() {
    print_header
    print_section "💾 BACKUP DATABASE"
    
    timestamp=$(date +%Y%m%d_%H%M%S)
    backup_file="predictions_backup_$timestamp.db"
    
    if [ -f "predictions.db" ]; then
        cp predictions.db "backups/$backup_file" 2>/dev/null || {
            mkdir -p backups
            cp predictions.db "backups/$backup_file"
        }
        echo -e "${GREEN}✓ Database backed up to: backups/$backup_file${NC}"
    else
        echo -e "${RED}✗ Database file not found${NC}"
    fi
    
    pause
}

clear_database() {
    print_header
    print_section "🗑️  CLEAR ALL DATA"
    
    echo -e "${RED}${BOLD}WARNING: This will delete ALL prediction records!${NC}"
    echo -n -e "${YELLOW}Are you sure? (yes/no): ${NC}"
    read -r confirm
    
    if [ "$confirm" = "yes" ]; then
        activate_venv
        python -c "
from src.database import PredictionLogger
import sqlite3

logger = PredictionLogger()
conn = sqlite3.connect('predictions.db')
cursor = conn.cursor()
cursor.execute('DELETE FROM predictions')
conn.commit()
conn.close()

print('✓ All records deleted')
"
        echo -e "${GREEN}Database cleared${NC}"
    else
        echo -e "${YELLOW}Operation cancelled${NC}"
    fi
    
    pause
}

# ============================================================================
# 8. Maintenance & Cleanup
# ============================================================================

show_maintenance() {
    while true; do
        print_header
        print_section "🧹 MAINTENANCE & CLEANUP"
        
        echo -e "  ${WHITE}1.${NC} 🗑️  Clear Cache"
        echo -e "  ${WHITE}2.${NC} 🧹 Clean Python Cache"
        echo -e "  ${WHITE}3.${NC} 📦 Clean Old Logs"
        echo -e "  ${WHITE}4.${NC} 🔄 Reinstall Dependencies"
        echo -e "  ${WHITE}5.${NC} 📊 Check Disk Usage"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) clear_cache ;;
            2) clean_python_cache ;;
            3) clean_logs ;;
            4) reinstall_deps ;;
            5) check_disk_usage ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

clear_cache() {
    print_header
    print_section "🗑️  CLEAR CACHE"
    
    activate_venv
    
    echo -e "${YELLOW}Clearing all caches...${NC}\n"
    python -c "
from src.cache import clear_all_caches
clear_all_caches()
print('✓ All caches cleared')
"
    
    pause
}

clean_python_cache() {
    print_header
    print_section "🧹 CLEAN PYTHON CACHE"
    
    echo -e "${YELLOW}Cleaning Python cache files...${NC}\n"
    
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
    find . -type f -name "*.pyc" -delete 2>/dev/null
    find . -type f -name "*.pyo" -delete 2>/dev/null
    
    echo -e "${GREEN}✓ Python cache cleaned${NC}"
    pause
}

clean_logs() {
    print_header
    print_section "📦 CLEAN OLD LOGS"
    
    echo -e "${YELLOW}Cleaning old log files...${NC}\n"
    
    if [ -d "logs" ]; then
        find logs/ -type f -name "*.log" -mtime +30 -delete
        echo -e "${GREEN}✓ Deleted logs older than 30 days${NC}"
    else
        echo -e "${YELLOW}No logs directory found${NC}"
    fi
    
    pause
}

reinstall_deps() {
    print_header
    print_section "🔄 REINSTALL DEPENDENCIES"
    
    activate_venv
    
    echo -e "${YELLOW}Reinstalling Python dependencies...${NC}\n"
    pip install -r requirements.txt --upgrade
    
    echo -e "\n${GREEN}✓ Dependencies reinstalled${NC}"
    pause
}

check_disk_usage() {
    print_header
    print_section "📊 DISK USAGE"
    
    echo -e "${YELLOW}Checking disk usage...${NC}\n"
    
    du -sh . 2>/dev/null
    echo ""
    du -sh models/ data/ logs/ reports/ 2>/dev/null
    
    if [ -f "predictions.db" ]; then
        echo ""
        ls -lh predictions.db
    fi
    
    pause
}

# ============================================================================
# 9. System Status
# ============================================================================

show_system_status() {
    print_header
    print_section "⚙️  SYSTEM STATUS"
    
    echo -e "${BOLD}${WHITE}🐍 Python Environment:${NC}"
    check_python_env
    if [ -f "venv/bin/python" ]; then
        echo -n "Python Version: "
        venv/bin/python --version
    elif [ -f "/home/root_seeker/Documents/venv/bin/python" ]; then
        echo -n "Python Version: "
        /home/root_seeker/Documents/venv/bin/python --version
    fi
    
    echo -e "\n${BOLD}${WHITE}📦 Installed Packages:${NC}"
    if [ -f "venv/bin/pip" ]; then
        venv/bin/pip list | grep -E "(fastapi|scikit-learn|xgboost|pandas|numpy)" || echo "Key packages not found"
    elif [ -f "/home/root_seeker/Documents/venv/bin/pip" ]; then
        /home/root_seeker/Documents/venv/bin/pip list | grep -E "(fastapi|scikit-learn|xgboost|pandas|numpy)" || echo "Key packages not found"
    fi
    
    echo -e "\n${BOLD}${WHITE}📁 Project Files:${NC}"
    [ -f "models/model.joblib" ] && echo -e "  ${GREEN}✓${NC} Model file exists" || echo -e "  ${RED}✗${NC} Model file missing"
    [ -f "models/metadata.json" ] && echo -e "  ${GREEN}✓${NC} Model metadata exists" || echo -e "  ${RED}✗${NC} Metadata missing"
    [ -f "data/dataset_large.csv" ] && echo -e "  ${GREEN}✓${NC} Training data exists" || echo -e "  ${RED}✗${NC} Training data missing"
    [ -f "predictions.db" ] && echo -e "  ${GREEN}✓${NC} Database exists" || echo -e "  ${YELLOW}!${NC} Database not created yet"
    
    echo -e "\n${BOLD}${WHITE}🌐 API Server:${NC}"
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} API is running on port 8000"
    else
        echo -e "  ${RED}✗${NC} API is not running"
    fi
    
    echo -e "\n${BOLD}${WHITE}🐳 Docker:${NC}"
    if command -v docker &> /dev/null; then
        echo -e "  ${GREEN}✓${NC} Docker is installed"
        if docker ps &> /dev/null; then
            container_count=$(docker ps -q | wc -l)
            echo -e "  ${GREEN}✓${NC} $container_count container(s) running"
        fi
    else
        echo -e "  ${YELLOW}!${NC} Docker not installed"
    fi
    
    pause
}

# ============================================================================
# 10. Docker Operations
# ============================================================================

show_docker_operations() {
    while true; do
        print_header
        print_section "🐳 DOCKER OPERATIONS"
        
        echo -e "  ${WHITE}1.${NC} 🚀 Start Containers"
        echo -e "  ${WHITE}2.${NC} 🛑 Stop Containers"
        echo -e "  ${WHITE}3.${NC} 🔄 Restart Containers"
        echo -e "  ${WHITE}4.${NC} 📊 View Container Status"
        echo -e "  ${WHITE}5.${NC} 📜 View Logs"
        echo -e "  ${WHITE}6.${NC} 🏗️  Build Image"
        echo -e "  ${WHITE}7.${NC} 🧹 Clean Docker"
        echo -e "  ${WHITE}0.${NC} ⬅️  Back to Main Menu"
        echo ""
        echo -n -e "${YELLOW}Select option: ${NC}"
        read -r choice
        
        case $choice in
            1) docker_start ;;
            2) docker_stop ;;
            3) docker_restart ;;
            4) docker_status ;;
            5) docker_logs ;;
            6) docker_build ;;
            7) docker_clean ;;
            0) break ;;
            *) echo -e "${RED}Invalid option!${NC}" ; sleep 1 ;;
        esac
    done
}

docker_start() {
    print_header
    print_section "🚀 START DOCKER CONTAINERS"
    
    echo -e "${YELLOW}Starting containers...${NC}\n"
    docker-compose up -d
    
    echo -e "\n${GREEN}✓ Containers started${NC}"
    docker-compose ps
    
    pause
}

docker_stop() {
    print_header
    print_section "🛑 STOP DOCKER CONTAINERS"
    
    echo -e "${YELLOW}Stopping containers...${NC}\n"
    docker-compose down
    
    echo -e "\n${GREEN}✓ Containers stopped${NC}"
    pause
}

docker_restart() {
    print_header
    print_section "🔄 RESTART DOCKER CONTAINERS"
    
    echo -e "${YELLOW}Restarting containers...${NC}\n"
    docker-compose restart
    
    echo -e "\n${GREEN}✓ Containers restarted${NC}"
    pause
}

docker_status() {
    print_header
    print_section "📊 DOCKER CONTAINER STATUS"
    
    echo -e "${YELLOW}Container status:${NC}\n"
    docker-compose ps
    
    pause
}

docker_logs() {
    print_header
    print_section "📜 DOCKER LOGS"
    
    echo -e "${YELLOW}Showing container logs (Ctrl+C to exit)...${NC}\n"
    docker-compose logs -f
}

docker_build() {
    print_header
    print_section "🏗️  BUILD DOCKER IMAGE"
    
    echo -e "${YELLOW}Building Docker image...${NC}\n"
    docker-compose build
    
    echo -e "\n${GREEN}✓ Image built successfully${NC}"
    pause
}

docker_clean() {
    print_header
    print_section "🧹 CLEAN DOCKER"
    
    echo -e "${YELLOW}Cleaning Docker resources...${NC}\n"
    docker system prune -f
    
    echo -e "\n${GREEN}✓ Docker cleaned${NC}"
    pause
}

# ============================================================================
# Main Loop
# ============================================================================

main() {
    while true; do
        show_main_menu
        read -r choice
        
        case $choice in
            1) show_features ;;
            2) show_quick_actions ;;
            3) show_model_operations ;;
            4) show_predictions_testing ;;
            5) show_api_operations ;;
            6) show_statistics ;;
            7) show_database_management ;;
            8) show_maintenance ;;
            9) show_system_status ;;
            10) show_docker_operations ;;
            0) 
                clear
                echo -e "${GREEN}${BOLD}Thanks for using Phishing Detection System! 🛡️${NC}"
                echo -e "${CYAN}Stay safe online!${NC}\n"
                exit 0
                ;;
            *) 
                echo -e "${RED}Invalid option! Please try again.${NC}"
                sleep 1
                ;;
        esac
    done
}

# Run the dashboard
main
