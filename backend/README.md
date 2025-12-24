# Dairy Business Management System - Backend

Production-ready FastAPI backend for dairy business management.

## Features

- Buffalo management and productivity tracking
- Milk collection logging and analytics
- Customer and delivery management
- Automated billing and payment tracking
- Expense management and profit analysis
- Comprehensive dashboard and reports
- JWT-based authentication with role-based access

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL 13+

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials and secret key
```

4. Create PostgreSQL database:
```sql
CREATE DATABASE dairy_db;
CREATE USER dairy_user WITH PASSWORD 'dairy_password';
GRANT ALL PRIVILEGES ON DATABASE dairy_db TO dairy_user;
```

5. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## API Endpoints

### Authentication
- POST `/api/auth/register` - Register new user (Admin only)
- POST `/api/auth/login` - Login and get token
- GET `/api/auth/me` - Get current user info

### Buffalo Management
- GET `/api/buffalos` - List all buffalos
- POST `/api/buffalos` - Create new buffalo
- GET `/api/buffalos/{id}` - Get buffalo details
- PUT `/api/buffalos/{id}` - Update buffalo
- DELETE `/api/buffalos/{id}` - Delete buffalo
- GET `/api/buffalos/{id}/analytics` - Get buffalo analytics
- GET `/api/buffalos/analytics/top-performers` - Get top performing buffalos
- GET `/api/buffalos/analytics/worst-performers` - Get worst performing buffalos

### Milk Collection
- GET `/api/milk` - List milk collections
- POST `/api/milk` - Log new milk collection
- GET `/api/milk/today` - Get today's total milk
- GET `/api/milk/daily-summary` - Get daily summary by buffalo
- GET `/api/milk/buffalo/{id}/history` - Get buffalo milk history

### Customers & Deliveries
- GET `/api/customers` - List customers
- POST `/api/customers` - Create customer
- GET `/api/customers/{id}/billing` - Get customer billing info
- POST `/api/customers/{id}/deliveries` - Log delivery
- GET `/api/customers/deliveries/today` - Get today's deliveries
- GET `/api/customers/analytics/top-customers` - Get top customers

### Payments
- GET `/api/payments` - List payments
- POST `/api/payments` - Record payment
- GET `/api/payments/summary/today` - Today's payment summary
- GET `/api/payments/outstanding/all` - All outstanding dues
- GET `/api/payments/monthly/summary` - Monthly payment summary

### Expenses & Wastage
- GET `/api/expenses` - List expenses
- POST `/api/expenses` - Record expense
- GET `/api/expenses/summary/today` - Today's expenses
- GET `/api/expenses/summary/monthly` - Monthly expenses
- POST `/api/expenses/wastage` - Record wastage
- GET `/api/expenses/wastage/summary` - Wastage summary

### Dashboard & Reports
- GET `/api/dashboard` - Get comprehensive dashboard data
- POST `/api/dashboard/reports/profit-loss` - Generate profit/loss report
- GET `/api/dashboard/reports/monthly-summary` - Monthly summary report

## Database Schema

The system uses the following main tables:
- `users` - System users with role-based access
- `buffalos` - Buffalo inventory and details
- `milk_collections` - Daily milk collection logs
- `customers` - Customer information
- `deliveries` - Daily delivery records
- `payments` - Payment transactions
- `expenses` - Business expenses
- `wastage` - Milk wastage tracking

## Authentication

The API uses JWT tokens for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-token>
```

## Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret key (generate a secure random key)
- `ALGORITHM` - JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration time (default: 30)
