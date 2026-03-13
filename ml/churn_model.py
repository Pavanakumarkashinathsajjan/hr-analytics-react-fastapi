"""
HR Analytics – Churn Prediction Model
Week 4 Deliverable

Logistic Regression model to predict employee attrition probability.
Can be used standalone, or imported by the Streamlit predictions page.
"""

import pandas as pd
import numpy as np
import os
import sys
import warnings
import joblib

warnings.filterwarnings('ignore')
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_mysql_connection

MODEL_DIR = os.path.join(os.path.dirname(__file__))
MODEL_PATH  = os.path.join(MODEL_DIR, 'churn_model.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')

# ── Feature Columns ───────────────────────────────────────────
FEATURES = [
    'tenure_years', 'salary', 'hike_percentage', 'compa_ratio',
    'performance_rating', 'job_satisfaction', 'work_life_balance',
    'manager_relationship', 'career_growth_score',
    'overall_engagement_score', 'overtime_flag', 'burnout_risk_flag',
    'gender_enc', 'education_enc', 'marital_enc', 'employment_enc',
    'dept_enc',
]

TARGET = 'attrition_flag'


def _load_training_data() -> pd.DataFrame:
    """Load and prepare data from MySQL for model training."""
    conn = get_mysql_connection()
    if not conn:
        raise RuntimeError("Could not connect to MySQL")

    query = """
        SELECT
            em.gender, em.education_level, em.marital_status, em.employment_type,
            ROUND(DATEDIFF(COALESCE(ae.resignation_date, CURDATE()),
                           em.date_of_joining)/365.25, 2) AS tenure_years,
            dd.department_name,
            c.salary, c.hike_percentage, c.compa_ratio,
            pe.performance_rating, pe.job_satisfaction,
            pe.work_life_balance, pe.manager_relationship,
            pe.career_growth_score, pe.overall_engagement_score,
            pe.overtime_flag, pe.burnout_risk_flag,
            CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END AS attrition_flag
        FROM employee_master em
        LEFT JOIN employment_history eh  ON em.employee_id = eh.employee_id AND eh.end_date IS NULL
        LEFT JOIN department_dim dd      ON eh.department_id = dd.department_id
        LEFT JOIN compensation c         ON em.employee_id = c.employee_id
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae    ON em.employee_id = ae.employee_id
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def _encode(df: pd.DataFrame) -> pd.DataFrame:
    """Encode categorical columns."""
    from sklearn.preprocessing import LabelEncoder

    encoders = {}
    cat_map = {
        'gender':           'gender_enc',
        'education_level':  'education_enc',
        'marital_status':   'marital_enc',
        'employment_type':  'employment_enc',
        'department_name':  'dept_enc',
    }
    for col, new_col in cat_map.items():
        if col in df.columns:
            le = LabelEncoder()
            df[new_col] = le.fit_transform(df[col].fillna('Unknown').astype(str))
            encoders[col] = le
        else:
            df[new_col] = 0

    return df, encoders


def train_model():
    """
    Train logistic regression churn model.
    Returns: model, scaler, metrics dict
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.metrics import (classification_report, confusion_matrix,
                                 roc_auc_score, roc_curve, accuracy_score)

    print("\n" + "=" * 55)
    print("🤖  Training Churn Prediction Model")
    print("=" * 55)

    # Load data
    df = _load_training_data()
    print(f"   Dataset: {len(df)} records, attrition rate: {df['attrition_flag'].mean()*100:.1f}%")

    # Encode
    df, encoders = _encode(df)

    # Fill numeric nulls
    num_cols = [c for c in FEATURES if c in df.columns]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(df[c].median())

    X = df[FEATURES].values
    y = df[TARGET].values

    # Train / test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    # Train model (class_weight balanced for imbalanced data)
    model = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
    model.fit(X_train_s, y_train)

    # Evaluate
    y_pred = model.predict(X_test_s)
    y_prob = model.predict_proba(X_test_s)[:, 1]

    acc    = accuracy_score(y_test, y_pred)
    auc    = roc_auc_score(y_test, y_prob) if len(np.unique(y_test)) > 1 else 0.0
    cv_auc = cross_val_score(model, scaler.transform(X), y, cv=5, scoring='roc_auc').mean()

    report = classification_report(y_test, y_pred, target_names=['Active', 'Exited'],
                                   output_dict=True)
    cm     = confusion_matrix(y_test, y_pred)

    # Feature importance (coefficients)
    importance = pd.DataFrame({
        'feature':    FEATURES,
        'coefficient': model.coef_[0],
        'abs_coef':    np.abs(model.coef_[0])
    }).sort_values('abs_coef', ascending=False).reset_index(drop=True)

    metrics = {
        'accuracy':          round(acc, 4),
        'roc_auc':           round(auc, 4),
        'cv_auc_mean':       round(cv_auc, 4),
        'classification_report': report,
        'confusion_matrix':  cm,
        'feature_importance': importance,
        'roc_curve':         roc_curve(y_test, y_prob) if len(np.unique(y_test)) > 1 else None,
        'n_train':           len(X_train),
        'n_test':            len(X_test),
    }

    print(f"\n   Accuracy      : {acc*100:.2f}%")
    print(f"   ROC-AUC       : {auc:.4f}")
    print(f"   5-Fold CV AUC : {cv_auc:.4f}")
    print(f"\n{classification_report(y_test, y_pred, target_names=['Active', 'Exited'])}")

    # Save model & scaler
    joblib.dump({'model': model, 'scaler': scaler,
                 'encoders': encoders, 'features': FEATURES}, MODEL_PATH)
    print(f"   ✅ Model saved → {MODEL_PATH}")
    print("=" * 55)

    return model, scaler, metrics


def load_model():
    """Load saved model from disk."""
    if not os.path.exists(MODEL_PATH):
        return None, None, None
    bundle = joblib.load(MODEL_PATH)
    return bundle['model'], bundle['scaler'], bundle.get('encoders', {})


def predict_churn(input_dict: dict) -> dict:
    """
    Predict churn probability for a single employee.

    Args:
        input_dict: dict with keys matching FEATURES (before encoding)

    Returns:
        dict with 'probability', 'prediction', 'risk_level'
    """
    model, scaler, encoders = load_model()
    if model is None:
        raise RuntimeError("Model not trained. Run train_model() first.")

    # Encode categoricals using saved encoders
    cat_map = {
        'gender':           'gender_enc',
        'education_level':  'education_enc',
        'marital_status':   'marital_enc',
        'employment_type':  'employment_enc',
        'department_name':  'dept_enc',
    }
    for col, enc_col in cat_map.items():
        val = str(input_dict.get(col, 'Unknown'))
        if col in encoders:
            try:
                input_dict[enc_col] = int(encoders[col].transform([val])[0])
            except ValueError:
                input_dict[enc_col] = 0
        else:
            input_dict[enc_col] = 0

    row = [float(input_dict.get(f, 0)) for f in FEATURES]
    X = np.array(row).reshape(1, -1)
    X_s = scaler.transform(X)

    prob = model.predict_proba(X_s)[0][1]
    pred = int(prob >= 0.5)

    if prob >= 0.70:
        risk = "🔴 High Risk"
    elif prob >= 0.40:
        risk = "🟡 Medium Risk"
    else:
        risk = "🟢 Low Risk"

    return {
        'probability':  round(prob, 4),
        'prediction':   pred,
        'risk_level':   risk,
    }


if __name__ == '__main__':
    model, scaler, metrics = train_model()
