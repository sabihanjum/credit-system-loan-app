# Credit System - Loan Eligibility Assignment

This project is a Django REST API for managing customers and loans, checking credit eligibility, and processing new loan requests. The entire application is dockerized and can be run with a single Docker Compose command.

---

## Features

- **Customer registration**
- **Loan eligibility and approval logic (with credit score calculation)**
- **Create/approve loans**
- **View approved loans and customer details**
- **Database-backed (Postgres/MySQL/SQLite)**
- **Unit tests** (if implemented)
- **Easy setup: single command deployment**

---

## Getting Started

### Prerequisites

- **Docker** and **Docker Compose** installed on your system.

### Clone the Repository

git clone https://github.com/sabihaanjum/credit_system.git
cd credit_system


---

## Setup & Run

1. **Copy input files**

   Place your input Excel files (`customer_data.xlsx`, `loan_data.xlsx`) in the `/app/data/` folder (if not already present).

2. **Start the application**

docker-compose up --build

This launches:
- The Django app (web API)
- The database (Postgres/MySQL/SQLite, as configured)
- Redis/Celery (if used for async tasks)

3. **Access Services**

- **API root:** [http://localhost:8000/](http://localhost:8000/)
- **Django Admin:** [http://localhost:8000/admin/](http://localhost:8000/admin/)
- **API Docs (DRF):** [http://localhost:8000/docs/](http://localhost:8000/docs/) *(if enabled)*

---

## API Usage Examples

### Register Customer

POST /register/
Content-Type: application/json

{
"first_name": "John",
"last_name": "Doe",
"age": 30,
"phone_number": "9876543210",
"monthly_salary": 50000
}

---

### Check Loan Eligibility

POST /check-eligibility/
Content-Type: application/json

{
"customer_id": 2,
"loan_amount": 10000,
"interest_rate": 16.0,
"tenure": 6
}

**Sample Response**
{
"customer_id": 2,
"approval": true,
"interest_rate": 16.0,
"corrected_interest_rate": 16.0,
"tenure": 6,
"monthly_installment": 1750.45
}

---

### Create Loan
POST /create-loan/
Content-Type: application/json

{
"customer_id": 2,
"loan_amount": 25000,
"interest_rate": 14.0,
"tenure": 12
}

**Sample Response**
{
"loan_id": 5,
"customer_id": 2,
"loan_approved": true,
"message": "Loan approved",
"monthly_installment": 2241.20
}

---

### View Loan

GET /view-loan/5/

**Sample Response**

{
"loan_id": 5,
"customer": {
"id": 2,
"first_name": "John",
"last_name": "Doe",
"phone_number": "9876543210",
"age": 30
},
"loan_amount": 25000,
"interest_rate": 14.0,
"loan_approved": true,
"monthly_installment": 2241.20,
"tenure": 12
}

---

docker-compose run web python manage.py test

---

## Troubleshooting

- Ensure Docker and Docker Compose are installed.
- Ports 8000 (web), 5432 (Postgres) must be free.
- For DB migrations on changes, run:

---

## License

This project is intended for educational/assignment purposes.

---

## Author

- [Sabiha Anjum](https://github.com/sabihanjum)

