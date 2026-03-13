# HR Analytics Platform (React & FastAPI)

A premium, data-driven HR management system designed to monitor workforce attrition, manage employee onboarding, and provide ML-powered insights.

## 📊 Live Data Tracking
All employee records, exit interviews, and scraped reviews are synchronized in real-time to this Google Sheet:
👉 **[HR Analytics Data Sheet](https://docs.google.com/spreadsheets/d/1IwHdPbZ-ki-WHZQJrXqwSnD7_Hn7_ejA5mPsdDMGNzU/edit)**

## 🚀 Features
- **Modern Dashboard**: High-level overview of attrition rates, headcount, and performance.
- **Employee Onboarding**: Streamlined form for new hires with automatic Google Sheets sync.
- **Attrition Prediction**: Machine learning model that identifies employees at risk of leaving.
- **Sentiment Analysis**: Scraped reviews from external platforms to gauge company reputation.
- **Role-based Authentication**: Secure login system for HR administrators.

## 🛠️ Tech Stack
- **Frontend**: React.js, Vite, Axios, Lucide Icons
- **Backend**: FastAPI (Python), Uvicorn, Pydantic
- **Database**: MySQL, Google Sheets API
- **ML/DS**: Scikit-learn, Pandas, Plotly

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.10+
- Node.js & npm
- MySQL Server

### 2. Backend Setup
```bash
# Navigate to project root
cd "Hr attrition using the react"

# Install dependencies
pip install -r requirements.txt

# Configure Environment
# Create a .env file based on the provided template
# Add your MYSQL_HOST, MYSQL_PASSWORD, and GOOGLE_SHEET_ID

# Run the backend
export PYTHONPATH=$PYTHONPATH:.
python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev -- --port 5174
```

## 🔐 Default Credentials
- **Username**: `admin`
- **Password**: `admin123`

---
*Created with ❤️ for HR Professionals*
