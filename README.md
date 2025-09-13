# FastAPI + MongoDB Employee Management API

This project is an implementation of the **Junior SDE-I Task** (FastAPI + MongoDB).  
It provides a RESTful API to manage employee records with full CRUD functionality, search, filtering, aggregation, and JWT-based authentication.

---

## 🚀 Features Implemented (as per task requirements)

### Core
- **Create Employee** (`POST /employees`)
  - Protected (JWT required).
  - Validates input with Pydantic.
  - Ensures `employee_id` is unique.
- **Get Employee by ID** (`GET /employees/{employee_id}`)
  - Returns 404 if not found.
- **Update Employee** (`PUT /employees/{employee_id}`)
  - Protected (JWT required).
  - Supports partial updates (only provided fields are updated).
- **Delete Employee** (`DELETE /employees/{employee_id}`)
  - Protected (JWT required).
  - Returns success or 404.

### Extended
- **List Employees** (`GET /employees`)
  - Optional filter by department.
  - Sorted by `joining_date` (newest first).
  - Supports pagination via `page` & `per_page`.
- **Search Employees by Skill** (`GET /employees/search?skill=...`)
  - Case-insensitive regex search in the `skills` array.
- **Average Salary by Department** (`GET /employees/avg-salary`)
  - Aggregates salaries per department.
  - Converts salary values to numeric before averaging.

### Bonus (all implemented ✅)
- **Pagination** on listing endpoint.
- **Unique index** on `employee_id` in MongoDB.
- **JSON Schema Validator** on collection (best-effort; applied at startup).
- **JWT Authentication** for protected routes (`POST`, `PUT`, `DELETE`).

---

## ⚙️ Tech Stack
- **FastAPI** (backend framework)
- **MongoDB + Motor** (async database driver)
- **Pydantic** (data validation)
- **Passlib + JWT** (authentication)
- **Uvicorn** (ASGI server)

---

## 📂 Project Structure

fastapi-mongo-assessment/
│── app/
│   ├── main.py          # Entry point: creates FastAPI app, includes routes
│   ├── auth.py          # Handles JWT authentication (login, token verify)
│   ├── db.py            # MongoDB connection, unique index, schema validation
│   ├── models.py        # Pydantic models (Employee, Token, Auth input/output)
│   ├── routes.py        # API routes for employees (CRUD, search, avg-salary)
│── .env.example         # Example environment variables (copy to .env)
│── requirements.txt     # List of dependencies
│── README.md            # Documentation


## ▶️ How to Run Locally

Follow these steps to set up and run the project on your local machine:

### 1. Clone the repository
```bash
git clone <repo-url>
cd fastapi-mongo-assessment

### 2. Create and activate a virtual environment
python -m venv venv
# On Git Bash (Windows)
source venv/Scripts/activate
# On Linux/Mac
source venv/bin/activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Configure environment variables
cp .env.example .env

### 5. Start MongoDB
### 6. Run the FastAPI server
uvicorn app.main:app --reload


### 7. Open Swagger UI to test the API Endpoints

Go to your browser:
👉 http://127.0.0.1:8000/docs
