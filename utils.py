from datetime import datetime, date
from config import AGE_BANDS, SALARY_BANDS
import pandas as pd

def calculate_age(date_of_birth):
    """Calculate age from date of birth"""
    if isinstance(date_of_birth, str):
        date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
    
    today = date.today()
    age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    return age

def get_age_band(age):
    """Get age band for given age"""
    for (min_age, max_age), band in AGE_BANDS.items():
        if min_age <= age <= max_age:
            return band
    return '56+'

def get_salary_band(salary):
    """Get salary band for given salary"""
    for (min_sal, max_sal), band in SALARY_BANDS.items():
        if min_sal <= salary <= max_sal:
            return band
    return 'Executive'

def calculate_tenure(date_of_joining, end_date=None):
    """Calculate tenure in years"""
    if isinstance(date_of_joining, str):
        date_of_joining = datetime.strptime(date_of_joining, '%Y-%m-%d').date()
    
    if end_date is None:
        end_date = date.today()
    elif isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    tenure_days = (end_date - date_of_joining).days
    tenure_years = tenure_days / 365.25
    return round(tenure_years, 2)

def is_early_attrition(date_of_joining, resignation_date, threshold_years=2):
    """Check if attrition is early (within threshold years)"""
    tenure = calculate_tenure(date_of_joining, resignation_date)
    return tenure < threshold_years

def validate_employee_id(employee_id):
    """Validate employee ID format"""
    if not employee_id or len(employee_id) < 3:
        return False, "Employee ID must be at least 3 characters"
    return True, ""

def validate_email(email):
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"

def format_currency(amount):
    """Format currency in Indian style"""
    if amount is None:
        return "₹0"
    
    amount = float(amount)
    s = f"{amount:,.2f}"
    # Convert to Indian numbering system
    parts = s.split('.')
    integer_part = parts[0].replace(',', '')
    
    if len(integer_part) > 3:
        last_3 = integer_part[-3:]
        remaining = integer_part[:-3]
        
        formatted = last_3
        while remaining:
            formatted = remaining[-2:] + ',' + formatted
            remaining = remaining[:-2]
        
        return f"₹{formatted}.{parts[1]}"
    
    return f"₹{s}"

def dict_to_gsheet_row(data_dict, columns):
    """Convert dictionary to list in specified column order"""
    return [data_dict.get(col, '') for col in columns]

def safe_float(value, default=0.0):
    """Safely convert value to float"""
    try:
        return float(value) if value else default
    except:
        return default

def safe_int(value, default=0):
    """Safely convert value to int"""
    try:
        return int(value) if value else default
    except:
        return default

def safe_date(value):
    """Safely convert value to date string"""
    if isinstance(value, date):
        return value.strftime('%Y-%m-%d')
    elif isinstance(value, str):
        return value
    return None

def calculate_engagement_score(job_satisfaction, work_life_balance, manager_relationship, career_growth):
    """Calculate overall engagement score (0-100)"""
    scores = [
        safe_float(job_satisfaction, 0) * 10,  # Convert 1-10 to 0-100
        safe_float(work_life_balance, 0) * 10,
        safe_float(manager_relationship, 0) * 10,
        safe_float(career_growth, 0) * 10,
    ]
    return round(sum(scores) / len(scores), 2)

def get_flight_risk_level(engagement_score, performance_rating, burnout_flag):
    """Determine flight risk level"""
    if burnout_flag or engagement_score < 50:
        return "High Risk"
    elif engagement_score < 70 or performance_rating < 3:
        return "Medium Risk"
    else:
        return "Low Risk"
