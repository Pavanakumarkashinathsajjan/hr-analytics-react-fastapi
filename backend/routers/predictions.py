"""Predictions router – churn model training and prediction"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

# Cached metrics after training
_cached_metrics = None

class PredictRequest(BaseModel):
    tenure_years: float = 2.5
    salary: float = 600000
    hike_percentage: float = 10.0
    compa_ratio: float = 1.0
    performance_rating: float = 3.5
    job_satisfaction: int = 6
    work_life_balance: int = 6
    manager_relationship: int = 6
    career_growth_score: int
    overall_engagement_score: float
    gender: str = "Male"
    education_level: str = "Bachelor's"
    marital_status: str = "Single"
    employment_type: str = "Full-Time"
    department_name: str = "Engineering"

@router.post("/train")
def train_model():
    global _cached_metrics
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), '..'))
        from ml.churn_model import train_model as _train
        _, _, metrics = _train()
        _cached_metrics = {
            "accuracy":    metrics["accuracy"],
            "roc_auc":     metrics["roc_auc"],
            "cv_auc_mean": metrics["cv_auc_mean"],
            "n_train":     metrics["n_train"],
            "n_test":      metrics["n_test"],
            "feature_importance": metrics["feature_importance"].to_dict(orient="records"),
            "classification_report": metrics["classification_report"],
            "confusion_matrix": metrics["confusion_matrix"].tolist(),
        }
        if metrics.get("roc_curve"):
            fpr, tpr, _ = metrics["roc_curve"]
            _cached_metrics["roc_curve"] = [{"fpr": float(f), "tpr": float(t)} for f, t in zip(fpr, tpr)]
        return {"success": True, "metrics": _cached_metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics")
def get_metrics():
    if not _cached_metrics:
        # Try loading saved model silently
        try:
            from ml.churn_model import load_model
            model, scaler, _ = load_model()
            if model:
                return {"trained": True, "message": "Model loaded from disk. Click Train to refresh metrics."}
        except Exception:
            pass
        return {"trained": False, "message": "Model not trained yet"}
    return {"trained": True, **_cached_metrics}

@router.post("/predict")
def predict(data: PredictRequest):
    try:
        from ml.churn_model import predict_churn
        input_dict = data.dict()
        print(f"DEBUG: Predicting for: {input_dict}")
        result = predict_churn(input_dict)
        print(f"DEBUG: Result: {result}")
        return result
    except RuntimeError as e:
        print(f"DEBUG: RuntimeError: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"DEBUG: Exception: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
