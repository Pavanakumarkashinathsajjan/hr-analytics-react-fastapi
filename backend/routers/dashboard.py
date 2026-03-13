"""Dashboard router – all KPI data endpoints"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter
from database import execute_query

router = APIRouter()

@router.get("/summary")
def summary():
    total = (execute_query("SELECT COUNT(*) as c FROM employee_master", fetch=True) or [{"c":0}])[0]["c"]
    exits = (execute_query("SELECT COUNT(*) as c FROM attrition_events", fetch=True) or [{"c":0}])[0]["c"]
    avg_metrics = (execute_query("""
        SELECT 
            ROUND(AVG(pe.performance_rating), 2) as avg_perf,
            ROUND(AVG(pe.overall_engagement_score), 2) as avg_eng,
            ROUND(AVG(DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining)/365.25), 2) as avg_tenure
        FROM employee_master em
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
    """, fetch=True) or [{"avg_perf":0, "avg_eng":0, "avg_tenure":0}])[0]
    
    avg_review = (execute_query("SELECT ROUND(AVG(rating), 2) as r FROM company_reviews", fetch=True) or [{"r":0}])[0]["r"]
    
    return {
        "total_employees": total,
        "total_exits":     exits,
        "active_employees": total - exits,
        "attrition_rate":  round(exits / total * 100, 2) if total > 0 else 0,
        "avg_performance": avg_metrics["avg_perf"] or 0,
        "avg_engagement": avg_metrics["avg_eng"] or 0,
        "avg_tenure": avg_metrics["avg_tenure"] or 0,
        "avg_employee_rating": avg_review or 0
    }

@router.get("/dept-attrition")
def dept_attrition():
    return execute_query("""
        SELECT dd.department_name,
               COUNT(DISTINCT eh.employee_id) AS total_emp,
               COUNT(DISTINCT ae.employee_id) AS attrition_count,
               ROUND(COUNT(DISTINCT ae.employee_id)*100.0/
                     NULLIF(COUNT(DISTINCT eh.employee_id),0),2) AS attrition_rate
        FROM department_dim dd
        LEFT JOIN employment_history eh ON dd.department_id = eh.department_id
        LEFT JOIN attrition_events ae   ON eh.employee_id  = ae.employee_id
        GROUP BY dd.department_name
        ORDER BY attrition_rate DESC
    """, fetch=True) or []

@router.get("/monthly-trend")
def monthly_trend():
    return execute_query("""
        SELECT DATE_FORMAT(resignation_date,'%Y-%m') AS month, COUNT(*) AS count
        FROM attrition_events
        WHERE resignation_date IS NOT NULL
        GROUP BY month ORDER BY month DESC LIMIT 12
    """, fetch=True) or []

@router.get("/reasons")
def attrition_reasons():
    return execute_query("""
        SELECT attrition_reason, COUNT(*) AS count
        FROM attrition_events
        WHERE attrition_reason IS NOT NULL
        GROUP BY attrition_reason ORDER BY count DESC
    """, fetch=True) or []

@router.get("/gender")
def gender_dist():
    return execute_query(
        "SELECT gender, COUNT(*) AS count FROM employee_master GROUP BY gender",
        fetch=True
    ) or []

@router.get("/salary-bands")
def salary_bands():
    return execute_query("""
        SELECT salary_band, COUNT(*) AS count
        FROM compensation WHERE salary_band IS NOT NULL
        GROUP BY salary_band
    """, fetch=True) or []

@router.get("/flight-risk")
def flight_risk():
    return execute_query("""
        SELECT CASE
            WHEN overall_engagement_score < 40 THEN 'High Risk'
            WHEN overall_engagement_score < 60 THEN 'Medium Risk'
            ELSE 'Low Risk'
        END AS risk_level, COUNT(*) AS count
        FROM performance_engagement GROUP BY risk_level
    """, fetch=True) or []

@router.get("/dept-salary")
def dept_salary():
    return execute_query("""
        SELECT dd.department_name, ROUND(AVG(c.salary),2) AS avg_salary
        FROM department_dim dd
        JOIN employment_history eh ON dd.department_id = eh.department_id
        JOIN compensation c ON eh.employee_id = c.employee_id
        GROUP BY dd.department_name ORDER BY avg_salary DESC
    """, fetch=True) or []

@router.get("/age-attrition")
def age_attrition():
    return execute_query("""
        SELECT em.age_band,
               COUNT(em.employee_id) AS total,
               COUNT(ae.employee_id) AS exits,
               ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS rate
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY em.age_band ORDER BY em.age_band
    """, fetch=True) or []

@router.get("/attrition-by-tenure")
def attrition_by_tenure():
    return execute_query("""
        SELECT CASE 
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining) < 365 THEN '<1 Year'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining) < 730 THEN '1-2 Years'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining) < 1825 THEN '2-5 Years'
            WHEN DATEDIFF(COALESCE(ae.resignation_date, CURDATE()), em.date_of_joining) < 3650 THEN '5-10 Years'
            ELSE '10+ Years'
        END AS tenure_bucket,
        COUNT(em.employee_id) AS total_emp,
        COUNT(ae.employee_id) AS attrition_count,
        ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS attrition_rate
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY tenure_bucket
        ORDER BY FIELD(tenure_bucket, '<1 Year', '1-2 Years', '2-5 Years', '5-10 Years', '10+ Years')
    """, fetch=True) or []

@router.get("/attrition-by-performance")
def attrition_by_performance():
    return execute_query("""
        SELECT CASE 
            WHEN pe.performance_rating >= 4.5 THEN 'High Performer'
            WHEN pe.performance_rating >= 3.5 THEN 'Medium Performer'
            ELSE 'Low Performer'
        END AS perf_bucket,
        COUNT(em.employee_id) AS total_emp,
        COUNT(ae.employee_id) AS attrition_count,
        ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS attrition_rate
        FROM employee_master em
        JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY perf_bucket
        ORDER BY FIELD(perf_bucket, 'Low Performer', 'Medium Performer', 'High Performer')
    """, fetch=True) or []

@router.get("/attrition-by-engagement")
def attrition_by_engagement():
    return execute_query("""
        SELECT CASE 
            WHEN pe.overall_engagement_score >= 70 THEN 'High Engagement'
            WHEN pe.overall_engagement_score >= 50 THEN 'Medium Engagement'
            ELSE 'Low Engagement'
        END AS eng_bucket,
        COUNT(em.employee_id) AS total_emp,
        COUNT(ae.employee_id) AS attrition_count,
        ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS attrition_rate
        FROM employee_master em
        JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY eng_bucket
        ORDER BY FIELD(eng_bucket, 'Low Engagement', 'Medium Engagement', 'High Engagement')
    """, fetch=True) or []

@router.get("/location-dist")
def location_dist():
    return execute_query("""
        SELECT location, COUNT(*) AS count 
        FROM employee_master 
        GROUP BY location
    """, fetch=True) or []

@router.get("/attrition-by-location")
def attrition_by_location():
    return execute_query("""
        SELECT em.location,
               COUNT(em.employee_id) AS total,
               COUNT(ae.employee_id) AS exits,
               ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS rate
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY em.location
    """, fetch=True) or []

@router.get("/attrition-by-gender")
def attrition_by_gender():
    return execute_query("""
        SELECT em.gender,
               COUNT(em.employee_id) AS total,
               COUNT(ae.employee_id) AS exits,
               ROUND(COUNT(ae.employee_id)*100.0/NULLIF(COUNT(em.employee_id),0),2) AS rate
        FROM employee_master em
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        GROUP BY em.gender
    """, fetch=True) or []

# ── SCRAPING KPIs ───────────────────────────────

@router.get("/review-rating-dist")
def review_rating_dist():
    return execute_query("""
        SELECT FLOOR(rating) as rating_group, COUNT(*) as count 
        FROM company_reviews GROUP BY rating_group ORDER BY rating_group
    """, fetch=True) or []

@router.get("/sentiment-score")
def sentiment_score():
    return execute_query("""
        SELECT sentiment, COUNT(*) as count 
        FROM company_reviews GROUP BY sentiment
    """, fetch=True) or []

@router.get("/top-complaints")
def top_complaints():
    # Basic frequency analysis from cons column (normalized)
    return execute_query("""
        SELECT cons as complaint, COUNT(*) as count
        FROM company_reviews 
        WHERE cons IS NOT NULL AND cons != ''
        GROUP BY complaint ORDER BY count DESC LIMIT 4
    """, fetch=True) or []
