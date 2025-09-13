from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import motor.motor_asyncio

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "assessment_db"
COLLECTION_NAME = "employees"

app = FastAPI(title="Employee API")


class EmployeeIn(BaseModel):
    employee_id: str = Field(..., example="E123")
    name: str
    department: str
    salary: int
    joining_date: str   
    skills: List[str] = []

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[int] = None
    joining_date: Optional[str] = None
    skills: Optional[List[str]] = None


@app.on_event("startup")
async def startup_db():
    app.mongodb_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
    app.db = app.mongodb_client[DB_NAME]
    app.collection = app.db[COLLECTION_NAME]
    await app.collection.create_index("employee_id", unique=True)

@app.on_event("shutdown")
async def shutdown_db():
    app.mongodb_client.close()



# 1. Create Employee
@app.post("/employees")
async def create_employee(emp: EmployeeIn):
    if await app.collection.find_one({"employee_id": emp.employee_id}):
        raise HTTPException(status_code=400, detail="employee_id already exists")
    await app.collection.insert_one(emp.dict())
    return emp

# 2. Get Employee by ID
@app.get("/employees/{employee_id}")
async def get_employee(employee_id: str):
    doc = await app.collection.find_one({"employee_id": employee_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Employee not found")
    doc.pop("_id", None)
    return doc

# 3. Update Employee (partial allowed)
@app.put("/employees/{employee_id}")
async def update_employee(employee_id: str, emp: EmployeeUpdate):
    update_data = {k: v for k, v in emp.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields provided for update")
    result = await app.collection.update_one({"employee_id": employee_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    doc = await app.collection.find_one({"employee_id": employee_id})
    doc.pop("_id", None)
    return doc

# 4. Delete Employee
@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str):
    result = await app.collection.delete_one({"employee_id": employee_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"success": True}

# 5. List Employees by Department (newest first, pagination)
@app.get("/employees")
async def list_employees(department: Optional[str] = Query(None), page: int = 1, size: int = 50):
    query = {}
    if department:
        query["department"] = department
    skip = (page - 1) * size
    cursor = app.collection.find(query).sort("joining_date", -1).skip(skip).limit(size)
    employees = []
    async for doc in cursor:
        doc.pop("_id", None)
        employees.append(doc)
    return employees

# 6. Average Salary by Department
@app.get("/employees/avg-salary")
async def avg_salary():
    pipeline = [
        {"$group": {"_id": "$department", "avg_salary": {"$avg": "$salary"}}},
        {"$project": {"department": "$_id", "_id": 0, "avg_salary": {"$round": ["$avg_salary", 2]}}}
    ]
    cursor = app.collection.aggregate(pipeline)
    result = []
    async for doc in cursor:
        result.append(doc)
    return result

# 7. Search Employees by Skill

@app.get("/employees/search")
async def search_by_skill(skill: str):
    cursor = app.collection.find({"skills": {"$regex": f"^{skill}$", "$options": "i"}})
    employees = []
    async for doc in cursor:
        doc.pop("_id", None)
        employees.append(doc)
    return employees

