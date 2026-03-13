"""EDA router"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter
from database import execute_query, get_mysql_connection
import pandas as pd

router = APIRouter()

def _df(sql):
    conn = get_mysql_connection()
    if not conn: return []
    df = pd.read_sql(sql, conn); conn.close()
    return df.to_dict(orient="records")

@router.get("/overview")
def overview():
    total = (execute_query("SELECT COUNT(*) as c FROM employee_master", fetch=True) or [{"c":0}])[0]["c"]
    exits = (execute_query("SELECT COUNT(*) as c FROM attrition_events", fetch=True) or [{"c":0}])[0]["c"]
    cols  = (execute_query("SELECT COUNT(*) as c FROM information_schema.columns WHERE table_schema='hr_analytics'", fetch=True) or [{"c":0}])[0]["c"]
    return {"total_records": total, "attrition_count": exits,
            "attrition_rate": round(exits/total*100,1) if total>0 else 0, "total_features": cols}

@router.get("/attrition-by-dept")
def attrition_by_dept():
    return _df("""
        SELECT dd.department_name,
               ROUND(AVG(CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END)*100,2) AS attrition_rate
        FROM employee_master em
        LEFT JOIN employment_history eh ON em.employee_id=eh.employee_id AND eh.end_date IS NULL
        LEFT JOIN department_dim dd ON eh.department_id=dd.department_id
        LEFT JOIN attrition_events ae ON em.employee_id=ae.employee_id
        GROUP BY dd.department_name ORDER BY attrition_rate DESC
    """)

@router.get("/tenure")
def tenure_data():
    return _df("""
        SELECT CASE
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining)/365.25 < 1  THEN '< 1 yr'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining)/365.25 < 2  THEN '1-2 yr'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining)/365.25 < 5  THEN '2-5 yr'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining)/365.25 < 10 THEN '5-10 yr'
            ELSE '10+ yr'
        END AS bucket,
        COUNT(*) AS total,
        SUM(CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END) AS exited
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id=ae.employee_id
        GROUP BY bucket ORDER BY MIN(DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining))
    """)

@router.get("/salary-distribution")
def salary_dist():
    return _df("""
        SELECT salary_band, attrition_flag,
               COUNT(*) AS count, ROUND(AVG(salary),0) AS avg_salary
        FROM compensation c
        JOIN (SELECT employee_id, CASE WHEN employee_id IN
              (SELECT employee_id FROM attrition_events) THEN 'Exited' ELSE 'Active' END AS attrition_flag
              FROM employee_master) emp ON c.employee_id=emp.employee_id
        GROUP BY salary_band, attrition_flag
    """)

@router.get("/engagement-by-dept")
def engagement_by_dept():
    return _df("""
        SELECT dd.department_name,
               ROUND(AVG(pe.overall_engagement_score),2) AS avg_engagement,
               ROUND(AVG(pe.job_satisfaction),2) AS avg_satisfaction,
               ROUND(AVG(pe.performance_rating),2) AS avg_performance
        FROM performance_engagement pe
        JOIN employment_history eh ON pe.employee_id=eh.employee_id AND eh.end_date IS NULL
        JOIN department_dim dd ON eh.department_id=dd.department_id
        GROUP BY dd.department_name ORDER BY avg_engagement DESC
    """)

@router.get("/correlation")
def correlation():
    conn = get_mysql_connection()
    if not conn: return []
    df = pd.read_sql("""
        SELECT pe.performance_rating, pe.job_satisfaction, pe.work_life_balance,
               pe.manager_relationship, pe.career_growth_score,
               pe.overall_engagement_score, pe.overtime_flag, pe.burnout_risk_flag,
               c.salary,
               ROUND(DATEDIFF(COALESCE(ae.resignation_date,CURDATE()),em.date_of_joining)/365.25,2) AS tenure,
               CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END AS attrition_flag
        FROM employee_master em
        LEFT JOIN performance_engagement pe ON em.employee_id=pe.employee_id
        LEFT JOIN compensation c ON em.employee_id=c.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id=ae.employee_id
    """, conn); conn.close()

    df = df.apply(pd.to_numeric, errors='coerce').fillna(0)
    corr = df.corr().round(3)
    result = []
    for col in corr.columns:
        for row in corr.index:
            result.append({"x": col, "y": row, "value": corr.loc[row, col]})
    return result
