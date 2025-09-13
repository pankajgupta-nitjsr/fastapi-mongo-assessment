# app/main.py
from fastapi import FastAPI
from app import auth
from app.routes import router as routes_router
from app.db import ensure_indexes_and_validator

app = FastAPI(title="Employee Assessment API")

app.include_router(auth.router)
app.include_router(routes_router)

@app.on_event("startup")
async def on_startup():
    await ensure_indexes_and_validator()

@app.get("/", tags=["open"])
async def root():
    return {"message": "Employee Assessment API - open /docs for interactive UI"}
