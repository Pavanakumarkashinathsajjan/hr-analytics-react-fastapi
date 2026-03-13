from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import auth, employees, exits, dashboard, predictions, eda, reviews, kpis

app = FastAPI(
    title="HR Analytics API",
    description="Backend API for HR Analytics Platform",
    version="1.0.0"
)

# Allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(auth.router,        prefix="/api/auth",        tags=["Auth"])
app.include_router(employees.router,   prefix="/api/employees",   tags=["Employees"])
app.include_router(exits.router,       prefix="/api/exits",       tags=["Exits"])
app.include_router(dashboard.router,   prefix="/api/dashboard",   tags=["Dashboard"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(eda.router,         prefix="/api/eda",         tags=["EDA"])
app.include_router(reviews.router,     prefix="/api/reviews",     tags=["Reviews"])
app.include_router(kpis.router,        prefix="/api/kpis",        tags=["KPIs"])

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "HR Analytics API"}
