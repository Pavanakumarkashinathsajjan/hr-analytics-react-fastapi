import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MySQL Configuration
MYSQL_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'database': os.getenv('MYSQL_DATABASE', 'hr_analytics'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
}

# Google Sheets Configuration
GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID', '')
GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')

# Application Settings
APP_TITLE = os.getenv('APP_TITLE', 'HR Analytics Platform')
LOGIN_USERNAME = os.getenv('LOGIN_USERNAME', 'admin')
LOGIN_PASSWORD = os.getenv('LOGIN_PASSWORD', 'admin123')

# Age Bands
AGE_BANDS = {
    (18, 25): '18-25',
    (26, 35): '26-35',
    (36, 45): '36-45',
    (46, 55): '46-55',
    (56, 100): '56+',
}

# Salary Bands
SALARY_BANDS = {
    (0, 300000): 'Entry Level',
    (300001, 600000): 'Mid Level',
    (600001, 1000000): 'Senior Level',
    (1000001, 2000000): 'Lead Level',
    (2000001, 10000000): 'Executive',
}

# Department List
DEPARTMENTS = [
    'Engineering',
    'Product',
    'Sales',
    'Marketing',
    'Human Resources',
    'Finance',
    'Operations',
    'Customer Support',
]

# Business Units
BUSINESS_UNITS = [
    'Technology',
    'Business',
    'Corporate',
]

# Employment Types
EMPLOYMENT_TYPES = ['Full-Time', 'Part-Time', 'Contract', 'Intern']

# Education Levels
EDUCATION_LEVELS = ['High School', 'Bachelor', 'Master', 'PhD']

# Resignation Types
RESIGNATION_TYPES = ['Voluntary', 'Involuntary', 'Retirement', 'Death']

# Attrition Reasons
ATTRITION_REASONS = [
    'Better Opportunity',
    'Compensation',
    'Work-Life Balance',
    'Career Growth',
    'Management Issues',
    'Relocation',
    'Personal Reasons',
    'Health Issues',
    'Retirement',
    'Other',
]
