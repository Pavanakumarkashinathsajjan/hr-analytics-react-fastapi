import mysql.connector
from mysql.connector import Error
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
# import streamlit as st  # Removed for FastAPI compatibility
from config import MYSQL_CONFIG, GOOGLE_SHEET_ID, GOOGLE_CREDENTIALS_FILE
import os

# MySQL Connection
def get_mysql_connection():
    """Create and return MySQL database connection"""
    try:
        connection = mysql.connector.connect(**MYSQL_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"MySQL Connection Error: {e}")
        return None

def execute_query(query, params=None, fetch=False):
    """Execute a MySQL query"""
    connection = get_mysql_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
            cursor.close()
            connection.close()
            return result
        else:
            connection.commit()
            last_id = cursor.lastrowid
            cursor.close()
            connection.close()
            return last_id
    except Error as e:
        print(f"Query Execution Error: {e}")
        return None

# Google Sheets Connection
def get_gsheet_client():
    """Create and return Google Sheets client"""
    try:
        if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
            print("Google Sheets credentials file not found. Google Sheets integration disabled.")
            return None
        
        scope = ['https://spreadsheets.google.com/feeds',
                 'https://www.googleapis.com/auth/drive']
        
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_CREDENTIALS_FILE, scope)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        print(f"Google Sheets Connection Error: {e}")
        return None

def write_to_gsheet(worksheet_name, data):
    """Write data to Google Sheets"""
    try:
        client = get_gsheet_client()
        if not client or not GOOGLE_SHEET_ID:
            return False
        
        sheet = client.open_by_key(GOOGLE_SHEET_ID)
        
        # Try to get existing worksheet or create new one
        try:
            worksheet = sheet.worksheet(worksheet_name)
        except:
            worksheet = sheet.add_worksheet(title=worksheet_name, rows="1000", cols="20")
        
        # Convert data to list of lists
        if isinstance(data, pd.DataFrame):
            values = [data.columns.tolist()] + data.values.tolist()
        elif isinstance(data, dict):
            values = [[k, v] for k, v in data.items()]
        else:
            values = data
        
        # Clear existing data and write new data
        worksheet.clear()
        worksheet.update('A1', values)
        return True
    except Exception as e:
        print(f"Google Sheets Write Error: {e}")
        return False

def append_to_gsheet(worksheet_name, data):
    """Append data to Google Sheets with robust column awareness"""
    try:
        client = get_gsheet_client()
        if not client or not GOOGLE_SHEET_ID:
            print(f"Google Sheets not configured, skipping: {worksheet_name}")
            return False
        
        sheet = client.open_by_key(GOOGLE_SHEET_ID)
        
        try:
            worksheet = sheet.worksheet(worksheet_name)
            # Use get_all_values() to get first row safely
            existing_rows = worksheet.get_all_values()
            existing_headers = existing_rows[0] if existing_rows else []
            is_new = len(existing_headers) == 0
        except Exception as e:
            print(f"Worksheet {worksheet_name} missing or empty, creating. Error: {e}")
            worksheet = sheet.add_worksheet(title=worksheet_name, rows="5000", cols="30")
            existing_headers = []
            is_new = True
        
        if isinstance(data, dict):
            if is_new:
                headers = list(data.keys())
                worksheet.append_row(headers)
                existing_headers = headers
                print(f"Added new headers to {worksheet_name}: {headers}")
            
            # Map data to existing headers
            row_data = []
            for header in existing_headers:
                if not header:
                    row_data.append("")
                    continue
                # Normalize: lowercase, remove spaces/underscores/special chars
                norm_h = "".join(filter(str.isalnum, header.lower()))
                found_value = None
                for key, val in data.items():
                    if "".join(filter(str.isalnum, key.lower())) == norm_h:
                        found_value = val
                        break
                
                # Handle types
                if found_value is None:
                    row_data.append("")
                elif hasattr(found_value, 'isoformat'):
                    row_data.append(found_value.isoformat())
                else:
                    row_data.append(str(found_value))
            
            worksheet.append_row(row_data)
            print(f"✅ Appended aligned row to {worksheet_name} (aligned to {len(existing_headers)} cols)")
            
        elif isinstance(data, list):
            worksheet.append_row([str(x) if x is not None else "" for x in data])
            print(f"✅ Appended raw list row to {worksheet_name}")
        
        return True
    except Exception as e:
        print(f"Google Sheets Append Error ({worksheet_name}): {e}")
        import traceback
        traceback.print_exc()
        return False

def strip_emojis(text):
    """Remove emojis/non-ASCII for cleaner storage in Sheets/DB"""
    if not text: return ""
    return str(text).encode('ascii', 'ignore').decode('ascii').strip()

# Database Helper Functions
def get_all_departments():
    """Fetch all departments"""
    query = "SELECT * FROM department_dim ORDER BY department_name"
    return execute_query(query, fetch=True) or []

def get_employee_by_id(employee_id):
    """Fetch employee details by ID"""
    query = """
        SELECT 
            em.*,
            c.salary, c.salary_band, c.hike_percentage, c.last_hike_date, c.compa_ratio,
            pe.performance_rating, pe.job_satisfaction, pe.work_life_balance,
            pe.manager_relationship, pe.overall_engagement_score, pe.burnout_risk_flag
        FROM employee_master em
        LEFT JOIN compensation c ON em.employee_id = c.employee_id
        LEFT JOIN performance_engagement pe ON em.employee_id = pe.employee_id
        WHERE em.employee_id = %s
    """
    result = execute_query(query, (employee_id,), fetch=True)
    return result[0] if result else None

def get_employment_history(employee_id):
    """Fetch employment history for an employee"""
    query = """
        SELECT 
            eh.*,
            dd.department_name,
            dd.business_unit
        FROM employment_history eh
        LEFT JOIN department_dim dd ON eh.department_id = dd.department_id
        WHERE eh.employee_id = %s
        ORDER BY eh.start_date DESC
    """
    return execute_query(query, (employee_id,), fetch=True) or []

def get_attrition_events(employee_id=None):
    """Fetch attrition events"""
    if employee_id:
        query = """
            SELECT ae.*, em.gender, em.location, em.date_of_joining
            FROM attrition_events ae
            JOIN employee_master em ON ae.employee_id = em.employee_id
            WHERE ae.employee_id = %s
        """
        return execute_query(query, (employee_id,), fetch=True) or []
    else:
        query = """
            SELECT ae.*, em.gender, em.location, em.date_of_joining
            FROM attrition_events ae
            JOIN employee_master em ON ae.employee_id = em.employee_id
            ORDER BY ae.resignation_date DESC
        """
        return execute_query(query, fetch=True) or []

def test_mysql_connection():
    """Test MySQL connection"""
    connection = get_mysql_connection()
    if connection:
        print("✓ MySQL connection successful!")
        connection.close()
        return True
    else:
        print("✗ MySQL connection failed!")
        return False

def test_gsheets_connection():
    """Test Google Sheets connection"""
    client = get_gsheet_client()
    if client and GOOGLE_SHEET_ID:
        print("✓ Google Sheets connection successful!")
        return True
    else:
        print("✗ Google Sheets connection failed or not configured!")
        return False
