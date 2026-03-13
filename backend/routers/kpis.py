"""KPIs router"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter

router = APIRouter()

@router.get("")
def all_kpis():
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), '..'))
        from etl.kpi_calculator import compute_all_kpis
        return compute_all_kpis()
    except Exception as e:
        return {"error": str(e)}
