"""
HR Analytics KPI Calculator
Week 3 Deliverable

Computes all defined KPIs from MySQL and returns them as a dict / DataFrame.
Can be imported into the dashboard or run standalone.
"""

import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_mysql_connection


def _query(sql: str, params=None) -> pd.DataFrame:
    """Utility: run a SELECT and return a DataFrame."""
    conn = get_mysql_connection()
    if not conn:
        return pd.DataFrame()
    df = pd.read_sql(sql, conn, params=params)
    conn.close()
    return df


# ─────────────────────────────────────────────────────────────
# ATTRITION KPIs
# ─────────────────────────────────────────────────────────────

def attrition_rate() -> float:
    """Overall attrition rate (%)."""
    df = _query("""
        SELECT
            COUNT(DISTINCT em.employee_id) AS total,
            COUNT(DISTINCT ae.employee_id) AS exits
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
    """)
    if df.empty or df['total'][0] == 0:
        return 0.0
    return round(df['exits'][0] / df['total'][0] * 100, 2)


def early_attrition_rate() -> float:
    """Percentage of exits that happened within 2 years (%)."""
    df = _query("""
        SELECT
            COUNT(*) AS total_exits,
            SUM(early_attrition_flag) AS early_exits
        FROM attrition_events
    """)
    if df.empty or df['total_exits'][0] == 0:
        return 0.0
    return round(df['early_exits'][0] / df['total_exits'][0] * 100, 2)


def attrition_by_department() -> pd.DataFrame:
    """Attrition rate per department."""
    return _query("""
        SELECT
            dd.department_name,
            COUNT(DISTINCT eh.employee_id) AS headcount,
            COUNT(DISTINCT ae.employee_id) AS exits,
            ROUND(COUNT(DISTINCT ae.employee_id)*100.0 /
                  NULLIF(COUNT(DISTINCT eh.employee_id), 0), 2) AS attrition_rate_pct
        FROM department_dim dd
        LEFT JOIN employment_history eh ON dd.department_id = eh.department_id
        LEFT JOIN attrition_events ae   ON eh.employee_id = ae.employee_id
        GROUP BY dd.department_name
        ORDER BY attrition_rate_pct DESC
    """)


def attrition_trend(months: int = 12) -> pd.DataFrame:
    """Monthly exit counts for the last N months."""
    return _query(f"""
        SELECT
            DATE_FORMAT(resignation_date, '%Y-%m') AS month,
            COUNT(*) AS exits
        FROM attrition_events
        WHERE resignation_date >= DATE_SUB(CURDATE(), INTERVAL {months} MONTH)
        GROUP BY month
        ORDER BY month
    """)


def top_attrition_reasons(n: int = 5) -> pd.DataFrame:
    """Top N attrition reasons by frequency."""
    return _query(f"""
        SELECT attrition_reason, COUNT(*) AS count
        FROM attrition_events
        WHERE attrition_reason IS NOT NULL
        GROUP BY attrition_reason
        ORDER BY count DESC
        LIMIT {n}
    """)


# ─────────────────────────────────────────────────────────────
# TENURE KPIs
# ─────────────────────────────────────────────────────────────

def avg_tenure_at_exit() -> float:
    """Average tenure (years) of employees who left."""
    df = _query("""
        SELECT
            ROUND(AVG(
                DATEDIFF(COALESCE(ae.last_working_day, CURDATE()), em.date_of_joining) / 365.25
            ), 2) AS avg_tenure
        FROM attrition_events ae
        JOIN employee_master em ON ae.employee_id = em.employee_id
    """)
    return float(df['avg_tenure'][0]) if not df.empty else 0.0


def tenure_distribution() -> pd.DataFrame:
    """Active employee tenure bucket distribution."""
    return _query("""
        SELECT
            CASE
                WHEN DATEDIFF(CURDATE(), date_of_joining)/365.25 < 1  THEN '< 1 yr'
                WHEN DATEDIFF(CURDATE(), date_of_joining)/365.25 < 2  THEN '1-2 yr'
                WHEN DATEDIFF(CURDATE(), date_of_joining)/365.25 < 5  THEN '2-5 yr'
                WHEN DATEDIFF(CURDATE(), date_of_joining)/365.25 < 10 THEN '5-10 yr'
                ELSE '10+ yr'
            END AS bucket,
            COUNT(*) AS employees
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        WHERE ae.employee_id IS NULL
        GROUP BY bucket
        ORDER BY MIN(DATEDIFF(CURDATE(), date_of_joining))
    """)


# ─────────────────────────────────────────────────────────────
# COMPENSATION KPIs
# ─────────────────────────────────────────────────────────────

def avg_salary_by_dept() -> pd.DataFrame:
    """Average, min and max salary by department."""
    return _query("""
        SELECT
            dd.department_name,
            ROUND(AVG(c.salary), 2) AS avg_salary,
            ROUND(MIN(c.salary), 2) AS min_salary,
            ROUND(MAX(c.salary), 2) AS max_salary
        FROM department_dim dd
        JOIN employment_history eh ON dd.department_id = eh.department_id
        JOIN compensation c        ON eh.employee_id = c.employee_id
        WHERE eh.end_date IS NULL
        GROUP BY dd.department_name
        ORDER BY avg_salary DESC
    """)


def salary_band_distribution() -> pd.DataFrame:
    """Count of employees per salary band."""
    return _query("""
        SELECT salary_band, COUNT(*) AS count
        FROM compensation
        WHERE salary_band IS NOT NULL
        GROUP BY salary_band
    """)


def avg_compa_ratio() -> float:
    """Company-wide average compa ratio."""
    df = _query("SELECT ROUND(AVG(compa_ratio), 3) AS cr FROM compensation WHERE compa_ratio IS NOT NULL")
    return float(df['cr'][0]) if not df.empty else 0.0


# ─────────────────────────────────────────────────────────────
# ENGAGEMENT & PERFORMANCE KPIs
# ─────────────────────────────────────────────────────────────

def avg_engagement_score() -> float:
    """Company-wide average engagement score (0-100)."""
    df = _query("SELECT ROUND(AVG(overall_engagement_score), 2) AS score FROM performance_engagement")
    return float(df['score'][0]) if not df.empty else 0.0


def flight_risk_breakdown() -> pd.DataFrame:
    """Count of employees per flight risk level."""
    return _query("""
        SELECT
            CASE
                WHEN burnout_risk_flag = 1                              THEN 'High Risk'
                WHEN overall_engagement_score < 50 OR job_satisfaction < 5 THEN 'Medium Risk'
                ELSE 'Low Risk'
            END AS risk_level,
            COUNT(*) AS count
        FROM performance_engagement
        GROUP BY risk_level
    """)


def avg_performance_rating() -> float:
    """Company-wide average performance rating."""
    df = _query("SELECT ROUND(AVG(performance_rating), 2) AS r FROM performance_engagement")
    return float(df['r'][0]) if not df.empty else 0.0


# ─────────────────────────────────────────────────────────────
# DIVERSITY KPIs
# ─────────────────────────────────────────────────────────────

def gender_distribution() -> pd.DataFrame:
    """Employee count by gender."""
    return _query("SELECT gender, COUNT(*) AS count FROM employee_master GROUP BY gender")


def diversity_index() -> float:
    """Female / Total ratio (0–1). Higher is more inclusive."""
    df = _query("""
        SELECT
            ROUND(SUM(CASE WHEN gender='Female' THEN 1 ELSE 0 END)*1.0
                  / NULLIF(COUNT(*), 0), 3) AS di
        FROM employee_master
    """)
    return float(df['di'][0]) if not df.empty else 0.0


# ─────────────────────────────────────────────────────────────
# SUMMARY – All KPIs in one call
# ─────────────────────────────────────────────────────────────

def compute_all_kpis() -> dict:
    """Return all scalar KPIs as a dictionary."""
    print("📊 Computing all KPIs...")

    kpis = {
        'attrition_rate_pct':       attrition_rate(),
        'early_attrition_rate_pct': early_attrition_rate(),
        'avg_tenure_at_exit_years': avg_tenure_at_exit(),
        'avg_engagement_score':     avg_engagement_score(),
        'avg_performance_rating':   avg_performance_rating(),
        'avg_compa_ratio':          avg_compa_ratio(),
        'diversity_index':          diversity_index(),
    }

    print(f"\n{'─'*40}")
    for k, v in kpis.items():
        print(f"  {k:<35} : {v}")
    print(f"{'─'*40}\n")
    return kpis


if __name__ == '__main__':
    kpis = compute_all_kpis()
