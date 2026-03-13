"""Auth router – login / token"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from jose import jwt
from datetime import datetime, timedelta
from config import LOGIN_USERNAME, LOGIN_PASSWORD

router = APIRouter()

SECRET_KEY = "hr-analytics-secret-2026"
ALGORITHM  = "HS256"

class LoginRequest(BaseModel):
    username: str
    password: str

def create_token(username: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=12)
    return jwt.encode({"sub": username, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/login")
def login(data: LoginRequest):
    if data.username == LOGIN_USERNAME and data.password == LOGIN_PASSWORD:
        token = create_token(data.username)
        return {"token": token, "username": data.username}
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

@router.post("/logout")
def logout():
    return {"message": "Logged out"}
