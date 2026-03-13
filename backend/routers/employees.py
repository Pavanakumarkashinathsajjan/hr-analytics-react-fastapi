"""Employees router"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import date as dt
from database import execute_query, get_all_departments
from utils import calculate_age, get_age_band, get_salary_band, calculate_engagement_score, safe_date
from database import append_to_gsheet

router = APIRouter()

class OnboardRequest(BaseModel):
    employee_id: str
    full_name: str
    email: Optional[str] = ""
    phone: Optional[str] = ""
    gender: str
    date_of_birth: str
    education_level: str
    marital_status: str
    date_of_joining: str
    employment_type: str
    location: Optional[str] = "Office"
    department_id: int
    role_name: Optional[str] = ""
    reporting_manager: Optional[str] = ""
    salary: float
    market_salary: Optional[float] = 0
    hike_percentage: Optional[float] = 0
    performance_rating: float
    job_satisfaction: int
    work_life_balance: int
    manager_relationship: int
    career_growth_score: int
    overall_engagement_score: float
    overtime_flag: bool = False
    burnout_risk_flag: bool = False

@router.get("")
def list_employees():
    query = """
        SELECT em.employee_id, em.full_name, em.gender, em.age_band,
               em.education_level, em.marital_status, em.employment_type,
               em.location, em.date_of_joining,
               dd.department_name, eh.role_name,
               c.salary, c.salary_band,
               pe.manager_relationship, pe.career_growth_score,
               pe.overall_engagement_score,
               CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END AS attrition_flag
        FROM employee_master em
        LEFT JOIN employment_history eh ON em.employee_id = eh.employee_id
        LEFT JOIN department_dim dd ON eh.department_id = dd.department_id
        LEFT JOIN compensation c ON em.employee_id = c.employee_id
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        ORDER BY em.employee_id
    """
    return execute_query(query, fetch=True) or []

@router.get("/departments")
def get_departments():
    return get_all_departments()

@router.get("/search")
def search_employees(q: str = ""):
    query = """
        SELECT em.employee_id, em.full_name, em.gender, em.date_of_joining,
               dd.department_name, eh.role_name, c.salary,
               CASE WHEN ae.employee_id IS NOT NULL THEN 1 ELSE 0 END AS attrition_flag
        FROM employee_master em
        LEFT JOIN employment_history eh ON em.employee_id = eh.employee_id
        LEFT JOIN department_dim dd ON eh.department_id = dd.department_id
        LEFT JOIN compensation c ON em.employee_id = c.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        WHERE em.employee_id LIKE %s OR em.full_name LIKE %s
        LIMIT 20
    """
    like = f"%{q}%"
    return execute_query(query, (like, like), fetch=True) or []

@router.get("/{employee_id}")
def get_employee(employee_id: str):
    query = """
        SELECT em.*, dd.department_name, dd.business_unit, eh.role_name,
               c.salary, c.salary_band, c.hike_percentage, c.compa_ratio, c.last_hike_date,
               pe.performance_rating, pe.job_satisfaction, pe.work_life_balance,
               pe.manager_relationship, pe.career_growth_score,
               pe.overall_engagement_score,
               ae.attrition_flag, ae.resignation_type, ae.resignation_date,
               ae.last_working_day, ae.attrition_reason
        FROM employee_master em
        LEFT JOIN employment_history eh ON em.employee_id = eh.employee_id
        LEFT JOIN department_dim dd ON eh.department_id = dd.department_id
        LEFT JOIN compensation c ON em.employee_id = c.employee_id
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        LEFT JOIN attrition_events ae ON em.employee_id = ae.employee_id
        WHERE em.employee_id = %s
    """
    result = execute_query(query, (employee_id,), fetch=True)
    if not result:
        raise HTTPException(status_code=404, detail="Employee not found")
    return result[0]

@router.post("")
def onboard_employee(data: OnboardRequest):
    # Check duplicate
    existing = execute_query("SELECT employee_id FROM employee_master WHERE employee_id = %s",
                              (data.employee_id,), fetch=True)
    if existing:
        raise HTTPException(status_code=409, detail=f"Employee ID {data.employee_id} already exists")

    age = calculate_age(data.date_of_birth)
    age_band = get_age_band(age)
    salary_band = get_salary_band(data.salary)
    compa_ratio = (data.salary / data.market_salary) if data.market_salary and data.market_salary > 0 else None

    execute_query("""
        INSERT INTO employee_master
        (employee_id, full_name, email, phone, gender, date_of_birth, age_band,
         education_level, marital_status, date_of_joining, employment_type, location)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (data.employee_id, data.full_name, data.email, data.phone, data.gender,
          safe_date(data.date_of_birth), age_band, data.education_level,
          data.marital_status, safe_date(data.date_of_joining),
          data.employment_type, data.location))

    execute_query("""
        INSERT INTO employment_history (employee_id, department_id, role_name, reporting_manager, start_date)
        VALUES (%s,%s,%s,%s,%s)
    """, (data.employee_id, data.department_id, data.role_name, data.reporting_manager, safe_date(data.date_of_joining)))

    execute_query("""
        INSERT INTO compensation (employee_id, salary, salary_band, hike_percentage, compa_ratio)
        VALUES (%s,%s,%s,%s,%s)
    """, (data.employee_id, data.salary, salary_band, data.hike_percentage, compa_ratio))

    execute_query("""
            INSERT INTO performance_engagement (employee_id, performance_rating, job_satisfaction, work_life_balance, manager_relationship, career_growth_score, overall_engagement_score, overtime_flag, burnout_risk_flag)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (data.employee_id, data.performance_rating, data.job_satisfaction, data.work_life_balance, data.manager_relationship, data.career_growth_score, data.overall_engagement_score,
              1 if data.overtime_flag else 0, 1 if data.burnout_risk_flag else 0))

    # Multi-Sheet Normalized Sync
    # 1. employee_master
    append_to_gsheet("employee_master", {
        "employee_id": data.employee_id,
        "full_name": data.full_name,
        "email": data.email,
        "phone": data.phone,
        "gender": data.gender,
        "date_of_birth": safe_date(data.date_of_birth),
        "age_band": age_band,
        "education_level": data.education_level,
        "marital_status": data.marital_status,
        "date_of_joining": safe_date(data.date_of_joining),
        "employment_type": data.employment_type,
        "location": data.location,
        "created_at": str(dt.today())
    })

    # 2. employment_history
    append_to_gsheet("employment_history", {
        "employee_id": data.employee_id,
        "department_id": data.department_id,
        "role_name": data.role_name,
        "reporting_manager": data.reporting_manager,
        "location": data.location,
        "start_date": safe_date(data.date_of_joining),
        "employment_type": data.employment_type
    })

    # 3. compensation
    append_to_gsheet("compensation", {
        "employee_id": data.employee_id,
        "salary": data.salary,
        "salary_band": salary_band,
        "hike_percentage": data.hike_percentage,
        "compa_ratio": compa_ratio
    })

    # 4. performance_engagement
    append_to_gsheet("performance_engagement", {
        "employee_id": data.employee_id,
        "performance_rating": data.performance_rating,
        "job_satisfaction": data.job_satisfaction,
        "work_life_balance": data.work_life_balance,
        "manager_relationship": data.manager_relationship,
        "career_growth_score": data.career_growth_score,
        "overall_engagement_score": data.overall_engagement_score,
        "overtime_flag": "Yes" if data.overtime_flag else "No",
        "burnout_risk_flag": "Yes" if data.burnout_risk_flag else "No"
    })

    return {"success": True, "message": f"Employee {data.employee_id} onboarded successfully"}
