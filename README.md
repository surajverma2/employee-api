Employee Management API
Section 1: Setup

Framework: FastAPI

Database: MongoDB (Local)

Database Name: assessment_db

Collection: employees

Installation & Run
# Clone or create project folder
cd employee-api

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server
uvicorn main:app --reload


Open Swagger UI: http://127.0.0.1:8000/docs

Section 2: Core CRUD APIs
1. Create Employee

Endpoint: POST /employees

Inserts a new employee record.

Ensures employee_id is unique.

Example body:

{
  "employee_id": "E123",
  "name": "John Doe",
  "department": "Engineering",
  "salary": 75000,
  "joining_date": "2023-01-15",
  "skills": ["Python", "MongoDB", "APIs"]
}

2. Get Employee by ID

Endpoint: GET /employees/{employee_id}

Fetch employee details by employee_id.

Returns 404 if employee not found.

3. Update Employee

Endpoint: PUT /employees/{employee_id}

Allows partial updates (only provided fields are updated).

Example body:

{
  "salary": 80000
}

4. Delete Employee

Endpoint: DELETE /employees/{employee_id}

Deletes employee record.

Returns success/failure message.

Section 3: Querying & Aggregation
5. List Employees by Department

Endpoint: GET /employees?department=Engineering

Returns employees in the given department.

Sorted by joining_date (newest first).

Supports pagination with page and size query params.

6. Average Salary by Department

Endpoint: GET /employees/avg-salary

Uses MongoDB aggregation pipeline to compute average salary grouped by department.

Example output:

[
  {"department": "Engineering", "avg_salary": 80000},
  {"department": "HR", "avg_salary": 60000}
]

7. Search Employees by Skill

Endpoint: GET /employees/search?skill=Python

Returns employees who have the given skill in their skills array.

Section 4: Bonus Challenges (Optional)

Pagination: Implemented in GET /employees via page and size parameters.

Index on employee_id: Unique index created at startup.

Schema validation: Can be added via MongoDB JSON Schema.

JWT Authentication: Can be added using fastapi-jwt-auth or pyjwt.

Section 5: MongoDB Proof

Run the following commands in mongosh to verify data:

use assessment_db
show collections
db.employees.find().pretty()
db.employees.getIndexes()

Conclusion

All 7 core requirements implemented.

Bonus challenges (Pagination + Unique index) also covered.

FastAPI app connects to MongoDB successfully.

Project can be run locally and tested via Swagger UI.
