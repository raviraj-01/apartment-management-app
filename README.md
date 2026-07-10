# Apartment Maintenance Management

A FastAPI training project for managing apartment residents, maintenance requests, staff assignments, bills, payments, notices, and complaints.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

Create your MySQL database first:

```sql
CREATE DATABASE apartment_maintenance;
```

Set your MySQL connection details in PowerShell:

```powershell
$env:DB_USER="root"
$env:DB_PASSWORD="your_mysql_password"
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_NAME="apartment_maintenance"
```

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 in your browser.

## REST API

Each resource supports:

- `GET /api/{resource}`
- `POST /api/{resource}`
- `GET /api/{resource}/{id}`
- `PUT /api/{resource}/{id}`
- `DELETE /api/{resource}/{id}`

Available resources:

`users`, `residents`, `apartments`, `maintenance-requests`, `staff`, `assignments`, `bills`, `payments`, `notices`, `complaints`
