# app/routes.py
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List
from pymongo import DESCENDING
from fastapi.encoders import jsonable_encoder

from app.db import employees_col
from app.models import EmployeeCreate, EmployeeUpdate, EmployeeOut
from app.auth import get_current_user

router = APIRouter()

def doc_to_employee(doc) -> EmployeeOut:
    return EmployeeOut(
        employee_id=doc["employee_id"],
        name=doc["name"],
        department=doc["department"],
        salary=float(doc["salary"]),
        joining_date=doc["joining_date"],
        skills=doc.get("skills", []),
    )

# --- Create employee ---
@router.post("/employees", response_model=EmployeeOut, status_code=201, tags=["employees"])
async def create_employee(payload: EmployeeCreate, current_user = Depends(get_current_user)):
    doc = jsonable_encoder(payload)
    doc["salary"] = float(doc["salary"])  # ensure numeric
    try:
        res = await employees_col.insert_one(doc)
    except Exception as e:
        if "duplicate" in str(e).lower() or "unique" in str(e).lower():
            raise HTTPException(status_code=400, detail="employee_id must be unique")
        raise HTTPException(status_code=500, detail="Insertion failed")
    inserted = await employees_col.find_one({"_id": res.inserted_id})
    return doc_to_employee(inserted)

# --- Avg salary (must come before {employee_id}) ---
@router.get("/employees/avg-salary", tags=["employees"])
async def avg_salary_by_department():
    pipeline = [
        {"$addFields": {"salary_num": {"$toDouble": "$salary"}}},
        {"$group": {"_id": "$department", "avg_salary": {"$avg": "$salary_num"}}},
        {"$project": {"department": "$_id", "avg_salary": {"$round": ["$avg_salary", 2]}, "_id": 0}},
    ]
    cursor = employees_col.aggregate(pipeline)
    results = []
    async for doc in cursor:
        results.append(doc)
    return results

# --- Search by skill (must come before {employee_id}) ---
@router.get("/employees/search", response_model=List[EmployeeOut], tags=["employees"])
async def search_by_skill(skill: str = Query(..., min_length=1)):
    cursor = employees_col.find({"skills": {"$regex": f"^{skill}$", "$options": "i"}})
    results = []
    async for doc in cursor:
        results.append(doc_to_employee(doc))
    return results

# --- List employees ---
@router.get("/employees", response_model=List[EmployeeOut], tags=["employees"])
async def list_employees(
    department: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
):
    query = {}
    if department:
        query["department"] = department
    cursor = employees_col.find(query).sort("joining_date", DESCENDING).skip((page - 1) * per_page).limit(per_page)
    results = []
    async for doc in cursor:
        results.append(doc_to_employee(doc))
    return results

# --- Get by ID (must be last) ---
@router.get("/employees/{employee_id}", response_model=EmployeeOut, tags=["employees"])
async def get_employee(employee_id: str):
    doc = await employees_col.find_one({"employee_id": employee_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Employee not found")
    return doc_to_employee(doc)

# --- Update ---
@router.put("/employees/{employee_id}", response_model=EmployeeOut, tags=["employees"])
async def update_employee(employee_id: str, payload: EmployeeUpdate, current_user = Depends(get_current_user)):
    update_data = {k: v for k, v in payload.dict().items() if v is not None}
    if "salary" in update_data:
        update_data["salary"] = float(update_data["salary"])
    if not update_data:
        doc = await employees_col.find_one({"employee_id": employee_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Employee not found")
        return doc_to_employee(doc)
    result = await employees_col.update_one({"employee_id": employee_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    doc = await employees_col.find_one({"employee_id": employee_id})
    return doc_to_employee(doc)

# --- Delete ---
@router.delete("/employees/{employee_id}", tags=["employees"])
async def delete_employee(employee_id: str, current_user = Depends(get_current_user)):
    res = await employees_col.delete_one({"employee_id": employee_id})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"detail": "Employee deleted"}
