"""
FastAPI server for phishing detection API.
Provides REST endpoints for predictions, explanations, and history.
"""
import json
import time
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, Request, Form
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.openapi.docs import get_swagger_ui_html
from pydantic import BaseModel, Field, HttpUrl
import uvicorn

from src.predict import PhishingPredictor
from src.database import PredictionLogger
from src.utils import validate_url_safety
from src.explainability import ModelExplainer
from src.cache import get_cache_stats, clear_all_caches

# Initialize FastAPI app
app = FastAPI(
    title="🛡️ Phishing Detection API",
    description="AI-Powered ML-based API for detecting phishing websites with 99.5% accuracy",
    version="2.0.0",
    swagger_ui_parameters={
        "syntaxHighlight.theme": "monokai",
        "defaultModelsExpandDepth": -1,
        "docExpansion": "list",
        "filter": True,
        "displayRequestDuration": True,
        "persistAuthorization": True
    },
    swagger_ui_init_oauth={},
    docs_url="/docs",  # Enable default white background docs
    redoc_url="/redoc"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Swagger UI with default theme
# Removed custom dark CSS - using default white background

# Initialize predictor, logger, and explainer
predictor = None
logger_db = None
explainer = None


class URLRequest(BaseModel):
    """Request model for single URL prediction."""
    url: str = Field(..., description="URL to analyze", examples=["https://example.com"])


class BatchURLRequest(BaseModel):
    """Request model for batch URL prediction."""
    urls: List[str] = Field(..., description="List of URLs to analyze", 
                           examples=[["https://example.com", "http://suspicious-site.com"]])


class PredictionResponse(BaseModel):
    """Response model for prediction results."""
    url: str
    prediction: int = Field(..., description="0 for legitimate, 1 for phishing")
    label: str = Field(..., description="LEGITIMATE or PHISHING")
    confidence: float = Field(..., description="Confidence score")
    probabilities: dict = Field(..., description="Probability for each class")
    execution_time: float = Field(..., description="Prediction time in seconds")


class BatchPredictionResponse(BaseModel):
    """Response model for batch predictions."""
    results: List[dict]
    summary: dict


class HistoryResponse(BaseModel):
    """Response model for prediction history."""
    predictions: List[dict]
    count: int


class HealthResponse(BaseModel):
    """Response model for health check with detailed system information."""
    status: str
    model_loaded: bool
    database_connected: bool
    model_info: dict = Field(default_factory=dict, description="Model metadata")
    cache_stats: dict = Field(default_factory=dict, description="Cache statistics")
    system: dict = Field(default_factory=dict, description="System resource usage")
    timestamp: str = Field(..., description="Current server timestamp")


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global predictor, logger_db, explainer
    
    try:
        predictor = PhishingPredictor(model_dir='models/')
        logger_db = PredictionLogger()
        
        # Load feature importance for explainer
        importance_path = Path('models/feature_importance.json')
        if importance_path.exists():
            with open(importance_path, 'r') as f:
                importance_data = json.load(f)
            # Create explainer with loaded importance
            explainer = ModelExplainer(predictor.model, predictor.feature_names)
            # Set the precomputed importance
            import pandas as pd
            explainer.global_importance = pd.DataFrame(importance_data['features'])
            print("✓ Explainer initialized with precomputed importance")
        
        print("✓ API services initialized successfully")
    except Exception as e:
        print(f"✗ Error initializing services: {e}")
        raise


# Root redirects to Web UI (moved to bottom as HTML route)
# API info available at /api-info


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Health check endpoint with detailed system information.
    Returns API status, model info, database connection, and system stats.
    """
    import psutil
    import os
    from datetime import datetime
    
    # Get system info
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Get model info
    model_info = {}
    if predictor:
        model_info = {
            "n_features": len(predictor.feature_names) if predictor.feature_names else 0,
            "model_type": type(predictor.model).__name__ if predictor.model else "Unknown",
            "accuracy": predictor.metadata.get('test_accuracy', 'N/A') if predictor.metadata else 'N/A'
        }
    
    # Get cache stats
    cache_stats = get_cache_stats()
    
    return {
        "status": "healthy" if predictor and logger_db else "unhealthy",
        "model_loaded": predictor is not None,
        "database_connected": logger_db is not None,
        "model_info": model_info,
        "cache_stats": {
            "dns_hits": cache_stats.get('dns', {}).get('hits', 0),
            "dns_misses": cache_stats.get('dns', {}).get('misses', 0),
            "http_hits": cache_stats.get('http', {}).get('hits', 0),
            "http_misses": cache_stats.get('http', {}).get('misses', 0)
        },
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "disk_percent": disk.percent
        },
        "timestamp": datetime.now().isoformat()
    }


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_url(request: URLRequest):
    """
    Predict if a single URL is phishing or legitimate.
    Includes SSRF protection - blocks private IPs and localhost.
    
    Args:
        request: URLRequest with url field
    
    Returns:
        PredictionResponse with prediction results
    """
    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Validate URL safety (SSRF protection)
    is_safe, error = validate_url_safety(request.url)
    if not is_safe:
        raise HTTPException(
            status_code=400,
            detail=f"URL not allowed: {error}"
        )
    
    try:
        result = predictor.predict_url(request.url)
        
        # Log to database
        if logger_db:
            logger_db.log_prediction(
                url=result['url'],
                prediction=result['prediction'],
                confidence=result['confidence'],
                features=result.get('features'),
                source='api',
                execution_time=result['execution_time']
            )
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/predict/batch", response_model=BatchPredictionResponse, tags=["Prediction"])
async def predict_batch(
    request: BatchURLRequest,
    parallel: bool = Query(True, description="Enable parallel processing for faster batch predictions")
):
    """
    Predict multiple URLs in batch with parallel processing.
    Includes SSRF protection - blocks private IPs and localhost.
    
    Args:
        request: BatchURLRequest with list of urls
        parallel: Whether to process URLs in parallel (default: True)
    
    Returns:
        BatchPredictionResponse with results and summary
    """
    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if len(request.urls) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 URLs per batch request")
    
    # Validate all URLs for safety (SSRF protection)
    unsafe_urls = []
    for url in request.urls:
        is_safe, error = validate_url_safety(url)
        if not is_safe:
            unsafe_urls.append({"url": url, "error": error})
    
    if unsafe_urls:
        raise HTTPException(
            status_code=400,
            detail=f"Some URLs not allowed: {unsafe_urls[:3]}"  # Show first 3
        )
    
    try:
        results = predictor.predict_batch(request.urls, parallel=parallel)
        
        # Log to database
        if logger_db:
            for result in results:
                if 'prediction' in result:
                    logger_db.log_prediction(
                        url=result['url'],
                        prediction=result['prediction'],
                        confidence=result['confidence'],
                        features=result.get('features'),
                        source='api_batch',
                        execution_time=result.get('execution_time')
                    )
        
        # Generate summary
        phishing_count = sum(1 for r in results if r.get('prediction') == 1)
        legit_count = sum(1 for r in results if r.get('prediction') == 0)
        error_count = sum(1 for r in results if 'error' in r)
        
        summary = {
            'total': len(results),
            'phishing': phishing_count,
            'legitimate': legit_count,
            'errors': error_count
        }
        
        return {
            'results': results,
            'summary': summary
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")


@app.get("/history", response_model=HistoryResponse, tags=["History"])
async def get_history(
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    url: Optional[str] = Query(None, description="Filter by specific URL")
):
    """
    Get prediction history from database.
    
    Args:
        limit: Maximum number of records (1-1000)
        url: Optional URL filter
    
    Returns:
        HistoryResponse with predictions list
    """
    if not logger_db:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        if url:
            predictions = logger_db.get_prediction_by_url(url, limit=limit)
        else:
            predictions = logger_db.get_recent_predictions(limit=limit)
        
        return {
            'predictions': predictions,
            'count': len(predictions)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/statistics", tags=["History"])
async def get_statistics():
    """
    Get statistics about logged predictions.
    
    Returns:
        Dictionary with statistics including model metrics
    """
    if not logger_db:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        stats = logger_db.get_statistics()
        
        # Add model statistics
        if predictor and predictor.metadata:
            stats['model'] = {
                'threshold': predictor.metadata.get('threshold', {}),
                'calibration': predictor.metadata.get('calibration', {}),
                'test_metrics': {
                    'accuracy': predictor.metadata.get('test_accuracy'),
                    'precision': predictor.metadata.get('test_precision'),
                    'recall': predictor.metadata.get('test_recall'),
                    'f1': predictor.metadata.get('test_f1'),
                    'auc': predictor.metadata.get('test_auc')
                }
            }
        
        return stats
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.post("/explain", tags=["Explainability"])
async def explain_prediction(request: URLRequest):
    """
    Explain why a URL was classified as phishing or legitimate.
    Returns top contributing features and human-readable reasons.
    
    Args:
        request: URLRequest with url field
    
    Returns:
        Dictionary with explanation including top features and reasons
    """
    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if not explainer:
        raise HTTPException(status_code=503, detail="Explainer not available. Train model with holdout set to enable explanations.")
    
    # Validate URL safety (SSRF protection)
    is_safe, error = validate_url_safety(request.url)
    if not is_safe:
        raise HTTPException(
            status_code=400,
            detail=f"URL not allowed: {error}"
        )
    
    try:
        # Get prediction first
        result = predictor.predict_url(request.url)
        
        # Get explanation
        explanation = explainer.explain_url(
            request.url,
            result['features'],
            top_n=5
        )
        
        # Combine prediction and explanation
        response = {
            'url': request.url,
            'prediction': result['label'],
            'score': result['score'],
            'threshold': result['threshold'],
            'explanation': explanation
        }
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explanation error: {str(e)}")


@app.get("/model/info", tags=["System"])
async def get_model_info():
    """
    Get information about the loaded model.
    
    Returns:
        Dictionary with model metadata
    """
    if not predictor:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if not predictor.metadata:
        return {"message": "No metadata available"}
    
    # Return relevant metadata
    info = {
        'model_type': predictor.metadata.get('model_type'),
        'n_features': predictor.metadata.get('n_features'),
        'training_date': predictor.metadata.get('training_date'),
        'test_metrics': {
            'accuracy': predictor.metadata.get('test_accuracy'),
            'precision': predictor.metadata.get('test_precision'),
            'recall': predictor.metadata.get('test_recall'),
            'f1': predictor.metadata.get('test_f1'),
            'auc': predictor.metadata.get('test_auc')
        },
        'threshold': predictor.metadata.get('threshold'),
        'calibration': predictor.metadata.get('calibration'),
        'feature_importance_available': explainer is not None
    }
    
    return info


@app.delete("/history/cleanup", tags=["History"])
async def cleanup_old_records(days: int = Query(30, ge=1, description="Delete records older than N days")):
    """
    Delete old prediction records from database.
    
    Args:
        days: Delete records older than this many days
    
    Returns:
        Number of deleted records
    """
    if not logger_db:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        deleted = logger_db.clear_old_records(days=days)
        return {
            'deleted_count': deleted,
            'message': f'Deleted {deleted} records older than {days} days'
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/cache/stats", tags=["System"])
async def get_cache_statistics():
    """
    Get cache performance statistics.
    Shows hit rates for DNS, SSL, and HTTP caches.
    
    Returns:
        Dictionary with cache statistics
    """
    try:
        stats = get_cache_stats()
        return {
            'cache_stats': stats,
            'message': 'Cache statistics retrieved successfully'
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cache error: {str(e)}")


@app.post("/cache/clear", tags=["System"])
async def clear_cache():
    """
    Clear all caches (DNS, SSL, HTTP).
    Useful for forcing fresh lookups.
    
    Returns:
        Confirmation message
    """
    try:
        clear_all_caches()
        return {
            'message': 'All caches cleared successfully'
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cache error: {str(e)}")


# ============================================================================
# WEB UI ROUTES
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Home page with URL input form.
    """
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/api-info", tags=["Root"])
async def api_info():
    """API information endpoint (JSON)."""
    return {
        "message": "Phishing Detection API",
        "version": "2.0.0",
        "endpoints": {
            "predict": "POST /predict",
            "batch_predict": "POST /predict/batch",
            "explain": "POST /explain",
            "history": "GET /history",
            "statistics": "GET /statistics",
            "model_info": "GET /model/info",
            "health": "GET /health"
        },
        "docs": "/docs",
        "web_ui": "/"
    }


@app.post("/scan", response_class=HTMLResponse)
async def scan_url(request: Request, url: str = Form(...)):
    """
    Scan a URL and display results.
    
    Args:
        url: URL to scan from form input
        
    Returns:
        HTML page with scan results
    """
    try:
        # Validate URL safety (SSRF protection)
        is_safe, error_msg = validate_url_safety(url)
        if not is_safe:
            return templates.TemplateResponse(
                request=request,
                name="result.html",
                context={
                    "error": "🚫 URL Blocked",
                    "error_detail": error_msg,
                    "result": None,
                    "features": []
                }
            )
        
        # Perform prediction
        start_time = time.time()
        result = predictor.predict_url(url)
        execution_time = time.time() - start_time
        
        # Add execution time to result
        result['execution_time'] = round(execution_time, 4)
        
        # Get explanation features if explainer is available
        features = []
        if explainer:
            try:
                explanation = explainer.explain_prediction(url, predictor.feature_extractor)
                features = explanation.get('top_contributors', [])[:5]
            except Exception as e:
                print(f"Warning: Could not generate explanation: {e}")
        
        # Log prediction to database
        logger_db.log_prediction(
            url=url,
            prediction=result['prediction'],
            confidence=result['confidence'],
            features=features,
            execution_time=execution_time
        )
        
        return templates.TemplateResponse(
            request=request,
            name="result.html",
            context={
                "result": result,
                "features": features,
                "error": None
            }
        )
        
    except Exception as e:
        return templates.TemplateResponse(
            request=request,
            name="result.html",
            context={
                "error": "Prediction Error",
                "error_detail": str(e),
                "result": None,
                "features": []
            }
        )


@app.get("/history-page", response_class=HTMLResponse)
async def history_page(request: Request):
    """
    Display scan history page.
    
    Returns:
        HTML page with last 50 scans
    """
    try:
        # Get last 50 predictions
        scans = logger_db.get_recent_predictions(limit=50)
        
        # Format timestamps for display
        for scan in scans:
            if scan.get('timestamp'):
                scan['timestamp'] = scan['timestamp'][:19]  # Remove microseconds
        
        return templates.TemplateResponse(
            request=request,
            name="history.html",
            context={"scans": scans}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    """
    Display about page with system information.
    
    Returns:
        HTML page with information about the system
    """
    return templates.TemplateResponse(request=request, name="about.html")


def main():
    """Run the API server."""
    uvicorn.run(
        "src.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == '__main__':
    main()
