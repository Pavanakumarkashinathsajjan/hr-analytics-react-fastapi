"""
HR Analytics ETL Pipeline
Week 2 Deliverable

Merges internal HRMS data (MySQL) with external review data (Google Sheets / CSV),
cleans and validates the result, and exports a merged_dataset.csv for EDA and ML.
"""

import pandas as pd
import numpy as np
from datetime import datetime, date
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# ── Add project root to path ─────────────────────────────────
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_mysql_connection, get_gsheet_client
from config import GOOGLE_SHEET_ID

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ─────────────────────────────────────────────────────────────
# STEP 1: EXTRACT – Pull data from MySQL
# ─────────────────────────────────────────────────────────────

def extract_from_mysql() -> pd.DataFrame:
    """Extract full employee snapshot from MySQL using the KPI snapshot query."""
    print("\n📥 Extracting data from MySQL...")

    query = """
        SELECT
            em.employee_id,
            em.full_name,
            em.gender,
            em.age_band,
            em.education_level,
            em.marital_status,
            em.employment_type,
            em.location,
            em.date_of_joining,
            ROUND(DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining) / 365.25, 2)
                                                AS tenure_years,
            dd.department_name,
            dd.business_unit,
            eh.role_name,
            c.salary,
            c.salary_band,
            c.hike_percentage,
            c.compa_ratio,
            pe.performance_rating,
            pe.job_satisfaction,
            pe.work_life_balance,
            pe.manager_relationship,
            pe.career_growth_score,
            pe.overall_engagement_score,
            pe.overtime_flag,
            pe.burnout_risk_flag,
            CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END AS attrition_flag,
            ae.resignation_type,
            ae.attrition_reason,
            ae.early_attrition_flag,
            ae.rehire_eligible
        FROM employee_master em
        LEFT JOIN employment_history eh  ON em.employee_id = eh.employee_id
            AND eh.end_date IS NULL
        LEFT JOIN department_dim dd      ON eh.department_id = dd.department_id
        LEFT JOIN compensation c         ON em.employee_id = c.employee_id
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae    ON em.employee_id = ae.employee_id
        ORDER BY em.employee_id
    """

    conn = get_mysql_connection()
    if not conn:
        print("   ❌ Could not connect to MySQL")
        return pd.DataFrame()

    df = pd.read_sql(query, conn)
    conn.close()
    print(f"   ✅ Extracted {len(df)} employee records from MySQL")
    return df


def extract_reviews_from_gsheets() -> pd.DataFrame:
    """Extract company reviews from Google Sheets."""
    print("\n📥 Extracting reviews from Google Sheets...")

    try:
        client = get_gsheet_client()
        if not client or not GOOGLE_SHEET_ID:
            print("   ⚠️  Google Sheets not configured, skipping reviews")
            return pd.DataFrame()

        sheet = client.open_by_key(GOOGLE_SHEET_ID)
        try:
            ws = sheet.worksheet('company_reviews')
            records = ws.get_all_records()
            df = pd.DataFrame(records)
            print(f"   ✅ Extracted {len(df)} review records from Google Sheets")
            return df
        except Exception:
            print("   ⚠️  company_reviews sheet not found in Google Sheets")
            return pd.DataFrame()

    except Exception as e:
        print(f"   ⚠️  Could not connect to Google Sheets: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────────────────────
# STEP 2: TRANSFORM – Clean and validate data
# ─────────────────────────────────────────────────────────────

def clean_employee_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate the employee DataFrame."""
    print("\n🔧 Cleaning employee data...")
    original_count = len(df)

    # --- Drop complete duplicates ---
    df = df.drop_duplicates(subset=['employee_id'], keep='first')
    print(f"   Duplicates removed: {original_count - len(df)}")

    # --- Fill nulls with sensible defaults ---
    numeric_defaults = {
        'salary':                   0.0,
        'hike_percentage':          0.0,
        'compa_ratio':              1.0,
        'performance_rating':       3.0,
        'job_satisfaction':         5,
        'work_life_balance':        5,
        'manager_relationship':     5,
        'career_growth_score':      5,
        'overall_engagement_score': 50.0,
        'tenure_years':             0.0,
    }
    for col, default in numeric_defaults.items():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(default)

    categorical_defaults = {
        'gender':           'Unknown',
        'age_band':         'Unknown',
        'education_level':  'Unknown',
        'marital_status':   'Unknown',
        'employment_type':  'Full-Time',
        'location':         'Unknown',
        'department_name':  'Unknown',
        'business_unit':    'Unknown',
        'role_name':        'Unknown',
        'salary_band':      'Unknown',
        'attrition_reason': 'NA',
        'resignation_type': 'NA',
        'full_name':        'Unknown',
    }
    for col, default in categorical_defaults.items():
        if col in df.columns:
            df[col] = df[col].fillna(default).astype(str).str.strip()

    # --- Boolean columns to int ---
    bool_cols = ['overtime_flag', 'burnout_risk_flag', 'attrition_flag',
                 'early_attrition_flag', 'rehire_eligible']
    for col in bool_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

    # --- Derived features ---
    df['is_high_earner']  = (df['salary'] > df['salary'].quantile(0.75)).astype(int)
    # Clip negative tenure (bad/missing join dates)
    df['tenure_years'] = df['tenure_years'].clip(lower=0)

    df['tenure_bucket']   = pd.cut(
        df['tenure_years'],
        bins=[-1, 1, 2, 5, 10, 100],
        labels=['< 1yr', '1-2yr', '2-5yr', '5-10yr', '10+yr']
    ).astype(str)
    df['flight_risk_score'] = (
        (1 - df['overall_engagement_score'] / 100) * 0.4 +
        (1 - df['performance_rating'] / 5) * 0.3 +
        df['burnout_risk_flag'] * 0.3
    ).round(3)

    # --- Data type standardization ---
    df['date_of_joining'] = pd.to_datetime(df['date_of_joining'], errors='coerce')

    print(f"   ✅ Clean dataset: {len(df)} rows, {len(df.columns)} columns")
    return df


def clean_reviews_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean review data."""
    if df.empty:
        return df

    print("\n🔧 Cleaning reviews data...")

    # Standardize rating to float
    if 'rating' in df.columns:
        df['rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(3.0)
        df['rating'] = df['rating'].clip(1.0, 5.0)

    # Sentiment classification
    if 'rating' in df.columns:
        df['sentiment'] = pd.cut(
            df['rating'],
            bins=[0, 2.5, 3.5, 5.0],
            labels=['Negative', 'Neutral', 'Positive']
        ).astype(str)

    # Fill string nulls
    for col in df.select_dtypes('object').columns:
        df[col] = df[col].fillna('').astype(str).str.strip()

    # Drop rows with no content
    if 'review_text' in df.columns:
        df = df[df['review_text'].str.len() > 2]

    print(f"   ✅ Clean reviews: {len(df)} rows")
    return df


# ─────────────────────────────────────────────────────────────
# STEP 3: LOAD – Save to CSV outputs
# ─────────────────────────────────────────────────────────────

def save_outputs(emp_df: pd.DataFrame, reviews_df: pd.DataFrame):
    """Save cleaned data to CSV files."""
    print("\n💾 Saving outputs...")

    # Main merged employee dataset
    emp_path = os.path.join(OUTPUT_DIR, 'merged_dataset.csv')
    emp_df.to_csv(emp_path, index=False)
    print(f"   ✅ merged_dataset.csv → {len(emp_df)} rows saved")

    # Reviews (if available)
    if not reviews_df.empty:
        rev_path = os.path.join(OUTPUT_DIR, 'reviews_cleaned.csv')
        reviews_df.to_csv(rev_path, index=False)
        print(f"   ✅ reviews_cleaned.csv → {len(reviews_df)} rows saved")

    # Quick null report
    null_summary = emp_df.isnull().sum()
    null_path = os.path.join(OUTPUT_DIR, 'null_report.csv')
    null_summary.to_frame('null_count').to_csv(null_path)
    print(f"   ✅ null_report.csv saved")

    return emp_path


def validate_output(df: pd.DataFrame):
    """Run basic data quality checks on the output."""
    print("\n🔍 Validating output data quality...")
    passed = True

    checks = [
        ("No empty employee_id", df['employee_id'].notna().all()),
        ("attrition_flag is 0 or 1", df['attrition_flag'].isin([0, 1]).all()),
        ("Performance rating 1-5", df['performance_rating'].between(1, 5).all()),
        ("Salary ≥ 0", (df['salary'] >= 0).all()),
        ("Tenure ≥ 0", (df['tenure_years'] >= 0).all()),
    ]

    for name, result in checks:
        status = "✅" if result else "❌"
        print(f"   {status} {name}")
        if not result:
            passed = False

    return passed


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

def run_etl():
    """Run the full ETL pipeline."""
    print("\n" + "=" * 60)
    print("🚀  HR Analytics ETL Pipeline")
    print("=" * 60)
    start = datetime.now()

    # Extract
    emp_df     = extract_from_mysql()
    reviews_df = extract_reviews_from_gsheets()

    if emp_df.empty:
        print("\n❌ No employee data found. Aborting ETL.")
        return None

    # Transform
    emp_df     = clean_employee_data(emp_df)
    reviews_df = clean_reviews_data(reviews_df)

    # Load
    output_path = save_outputs(emp_df, reviews_df)

    # Validate
    is_valid = validate_output(emp_df)

    elapsed = (datetime.now() - start).seconds
    print(f"\n{'=' * 60}")
    print(f"✅  ETL Complete in {elapsed}s | Output: {output_path}")
    print(f"{'=' * 60}\n")

    return emp_df


if __name__ == '__main__':
    run_etl()
