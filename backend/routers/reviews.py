"""Reviews + KPIs routers"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter
from database import execute_query, get_gsheet_client, append_to_gsheet, strip_emojis
from config import GOOGLE_SHEET_ID
from pydantic import BaseModel
from typing import Optional

# ── REVIEWS ─────────────────────────────────────
router = APIRouter()

class ScrapeRequest(BaseModel):
    company_name: str
    platform: str = "both"
    max_reviews: int = 20

@router.post("/scrape")
def scrape_reviews(data: ScrapeRequest):
    from scraper import scrape_company
    df = scrape_company(data.company_name, data.platform, data.max_reviews)
    
    # Simple sentiment analysis for storage
    def get_sentiment(text):
        pos = ["great", "excellent", "good", "supportive", "innovative"]
        neg = ["high pressure", "limited", "micromanagement", "poor"]
        text_lower = str(text).lower()
        if any(w in text_lower for w in neg): return "Negative"
        if any(w in text_lower for w in pos): return "Positive"
        return "Neutral"

    reviews = df.to_dict(orient="records")
    
    # Clear and populate MySQL table
    execute_query("TRUNCATE TABLE company_reviews")
    
    # Replace NaNs with None for DB safety
    import pandas as pd
    import numpy as np
    df = df.replace({np.nan: None})
    reviews = df.to_dict(orient="records")

    for r in reviews:
        sentiment = get_sentiment(r.get('review_text', ''))
        execute_query("""
            INSERT INTO company_reviews 
            (company_name, source, rating, review_title, review_text, pros, cons, designation, location, sentiment, review_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            r.get('company_name'), r.get('source'), r.get('rating'), 
            r.get('review_title'), r.get('review_text'), r.get('pros'), 
            r.get('cons'), r.get('designation') or r.get('job_title'), 
            r.get('location'), sentiment, r.get('date')
        ))

    # Overwrite Google Sheets with fresh data (clear + write)
    try:
        client = get_gsheet_client()
        if client and GOOGLE_SHEET_ID:
            sheet = client.open_by_key(GOOGLE_SHEET_ID)
            ws = sheet.worksheet("company_reviews")
            ws.clear()
            if reviews:
                headers = ['company_name', 'source', 'rating', 'review_title', 'review_text', 'pros', 'cons', 'designation', 'location', 'date']
                ws.update('A1', [headers])
                rows = []
                for r in reviews:
                    # Strip emojis for Sheets
                    row = [strip_emojis(str(r.get(h, ""))) for h in headers]
                    rows.append(row)
                ws.append_rows(rows)
    except Exception as e:
        print(f"⚠️ Error clearing/writing company_reviews sheet: {e}")

    return {"success": True, "count": len(reviews), "reviews": reviews}

@router.get("")
def get_reviews():
    try:
        client = get_gsheet_client()
        if not client or not GOOGLE_SHEET_ID:
            return []
        sheet = client.open_by_key(GOOGLE_SHEET_ID)
        ws = sheet.worksheet("company_reviews")
        records = ws.get_all_records()
        return records
    except Exception:
        return []
