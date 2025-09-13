# app/models.py
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import date

class EmployeeCreate(BaseModel):
    employee_id: str = Field(..., example="E123")
    name: str
    department: str
    salary: float
    joining_date: str  # format YYYY-MM-DD
    skills: List[str]

    @validator("joining_date")
    def validate_joining_date(cls, v):
        try:
            date.fromisoformat(v)
        except Exception:
            raise ValueError("joining_date must be in ISO format YYYY-MM-DD")
        return v

class EmployeeUpdate(BaseModel):
    name: Optional[str]
    department: Optional[str]
    salary: Optional[float]
    joining_date: Optional[str]
    skills: Optional[List[str]]

    @validator("joining_date")
    def validate_joining_date(cls, v):
        if v is None:
            return v
        try:
            date.fromisoformat(v)
        except Exception:
            raise ValueError("joining_date must be in ISO format YYYY-MM-DD")
        return v

class EmployeeOut(BaseModel):
    employee_id: str
    name: str
    department: str
    salary: float
    joining_date: str
    skills: List[str]
