"""Exits router"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import execute_query, append_to_gsheet
from utils import safe_date

router = APIRouter()

class ExitRequest(BaseModel):
    employee_id: str
    resignation_type: str
    resignation_date: str
    last_working_day: str
    attrition_reason: str
    notice_period: Optional[int] = 30
    exit_interview_completed: Optional[bool] = True
    exit_interview_notes: Optional[str] = ""
    manager_feedback_score: Optional[float] = 3.0
    rehire_eligible: Optional[bool] = False
    early_attrition: Optional[bool] = False

@router.get("")
def list_exits():
    query = """
        SELECT ae.*, em.full_name, em.gender, em.location, em.date_of_joining,
               dd.department_name
        FROM attrition_events ae
        JOIN employee_master em ON ae.employee_id = em.employee_id
        LEFT JOIN employment_history eh ON ae.employee_id = eh.employee_id
        LEFT JOIN department_dim dd ON eh.department_id = dd.department_id
        ORDER BY ae.resignation_date DESC
    """
    return execute_query(query, fetch=True) or []

@router.get("/{employee_id}")
def get_exit(employee_id: str):
    result = execute_query(
        "SELECT * FROM attrition_events WHERE employee_id = %s",
        (employee_id,), fetch=True
    )
    return result[0] if result else None

@router.post("")
def record_exit(data: ExitRequest):
    # Check existing exit
    existing = execute_query(
        "SELECT employee_id FROM attrition_events WHERE employee_id = %s",
        (data.employee_id,), fetch=True
    )
    if existing:
        raise HTTPException(status_code=409, detail=f"Employee {data.employee_id} already has an exit record")

    # Check employee exists
    emp = execute_query(
        "SELECT employee_id FROM employee_master WHERE employee_id = %s",
        (data.employee_id,), fetch=True
    )
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee {data.employee_id} not found")

    execute_query("""
        INSERT INTO attrition_events
        (employee_id, attrition_flag, resignation_type, resignation_date,
         last_working_day, attrition_reason, notice_period_days,
         exit_interview_completed, feedback, manager_feedback_score,
         rehire_eligible, early_attrition_flag)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (data.employee_id, True, data.resignation_type,
          safe_date(data.resignation_date), safe_date(data.last_working_day),
          data.attrition_reason, data.notice_period,
          data.exit_interview_completed,
          data.exit_interview_notes or "No feedback provided",
          data.manager_feedback_score,
          1 if data.rehire_eligible else 0,
          1 if data.early_attrition else 0))

    # Sync to Google Sheets (Normalized attrition_events)
    append_to_gsheet("attrition_events", {
        "employee_id": data.employee_id,
        "attrition_flag": 1,
        "resignation_type": data.resignation_type,
        "resignation_date": safe_date(data.resignation_date),
        "last_working_day": safe_date(data.last_working_day),
        "attrition_reason": data.attrition_reason,
        "manager_feedback_score": data.manager_feedback_score,
        "rehire_eligible": "Yes" if data.rehire_eligible else "No",
        "early_attrition_flag": "Yes" if data.early_attrition else "No",
        "feedback": data.exit_interview_notes or "No feedback provided",
        "notice_period_days": data.notice_period,
        "exit_interview_completed": "Yes" if data.exit_interview_completed else "No"
    })

    return {"success": True, "message": f"Exit recorded for {data.employee_id}"}
