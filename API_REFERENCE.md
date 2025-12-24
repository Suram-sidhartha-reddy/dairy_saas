# API Quick Reference Guide

## Base URL
```
http://localhost:8000/api
```

## Authentication

All endpoints except login require JWT token in header:
```
Authorization: Bearer <your_jwt_token>
```

---

## 🔐 Authentication Endpoints

### Login
```http
POST /api/auth/login
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User
```http
GET /api/auth/me
Authorization: Bearer <token>
```

### Register User (Admin Only)
```http
POST /api/auth/register
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "username": "worker1",
  "email": "worker1@dairy.com",
  "password": "password123",
  "full_name": "Worker Name",
  "role": "worker"
}
```

---

## 🐃 Buffalo Management

### List All Buffalos
```http
GET /api/buffalos?status=active&skip=0&limit=100
```

### Get Buffalo by ID
```http
GET /api/buffalos/1
```

### Create Buffalo
```http
POST /api/buffalos
Content-Type: application/json

{
  "tag_number": "BUF001",
  "breed": "Murrah",
  "age": 48,
  "lactation_start_date": "2024-01-01",
  "feed_cost_per_day": 150.00,
  "status": "active",
  "notes": "Good producer"
}
```

### Update Buffalo
```http
PUT /api/buffalos/1
Content-Type: application/json

{
  "status": "dry",
  "feed_cost_per_day": 120.00
}
```

### Delete Buffalo
```http
DELETE /api/buffalos/1
```

### Get Buffalo Analytics
```http
GET /api/buffalos/1/analytics
```

**Response:**
```json
{
  "buffalo_id": 1,
  "tag_number": "BUF001",
  "daily_average": 12.5,
  "week_average": 12.8,
  "month_average": 11.9,
  "lifetime_total": 3580.5,
  "days_in_lactation": 180
}
```

### Top Performers
```http
GET /api/buffalos/analytics/top-performers?limit=5
```

### Worst Performers
```http
GET /api/buffalos/analytics/worst-performers?limit=5
```

---

## 🥛 Milk Collection

### List Collections
```http
GET /api/milk?buffalo_id=1&start_date=2024-01-01&end_date=2024-12-31&skip=0&limit=50
```

### Create Collection
```http
POST /api/milk
Content-Type: application/json

{
  "buffalo_id": 1,
  "date": "2024-12-24",
  "time": "morning",
  "quantity_liters": 12.5,
  "fat_percentage": 6.8,
  "collected_by": "Worker 1",
  "notes": ""
}
```

### Today's Total
```http
GET /api/milk/today
```

**Response:**
```json
{
  "date": "2024-12-24",
  "total_liters": 385.5
}
```

### Daily Summary
```http
GET /api/milk/daily-summary?target_date=2024-12-24
```

**Response:**
```json
{
  "date": "2024-12-24",
  "total_milk": 385.5,
  "buffalos": [
    {
      "buffalo_id": 1,
      "tag_number": "BUF001",
      "total_milk": 12.5,
      "collection_count": 2
    }
  ]
}
```

### Buffalo History
```http
GET /api/milk/buffalo/1/history?days=30
```

---

## 👥 Customers

### List Customers
```http
GET /api/customers?is_active=true&skip=0&limit=100
```

### Create Customer
```http
POST /api/customers
Content-Type: application/json

{
  "name": "Rajesh Kumar",
  "phone": "9876543210",
  "address": "123 Main Street, City",
  "milk_type": "buffalo",
  "daily_quantity": 2.0,
  "price_per_liter": 60.00,
  "delivery_route": "Route A",
  "is_active": true
}
```

### Update Customer
```http
PUT /api/customers/1
Content-Type: application/json

{
  "daily_quantity": 2.5,
  "price_per_liter": 65.00
}
```

### Get Customer Billing
```http
GET /api/customers/1/billing?start_date=2024-12-01&end_date=2024-12-31
```

**Response:**
```json
{
  "customer_id": 1,
  "customer_name": "Rajesh Kumar",
  "total_delivered": 60.0,
  "total_amount": 3600.00,
  "total_paid": 3000.00,
  "outstanding_dues": 600.00
}
```

### Top Customers
```http
GET /api/customers/analytics/top-customers?limit=10&days=30
```

---

## 🚚 Deliveries

### List Deliveries
```http
GET /api/customers/deliveries?customer_id=1&start_date=2024-12-01&delivered=true
```

### Create Delivery
```http
POST /api/customers/1/deliveries
Content-Type: application/json

{
  "customer_id": 1,
  "date": "2024-12-24",
  "quantity_delivered": 2.0,
  "delivered": true,
  "notes": ""
}
```

### Today's Deliveries
```http
GET /api/customers/deliveries/today
```

**Response:**
```json
{
  "date": "2024-12-24",
  "total_deliveries": 45,
  "completed_deliveries": 43,
  "pending_deliveries": 2,
  "total_quantity_delivered": 95.5
}
```

### Update Delivery
```http
PUT /api/customers/deliveries/1
Content-Type: application/json

{
  "delivered": true,
  "quantity_delivered": 2.5
}
```

---

## 💰 Payments

### List Payments
```http
GET /api/payments?customer_id=1&start_date=2024-12-01&end_date=2024-12-31
```

### Record Payment
```http
POST /api/payments
Content-Type: application/json

{
  "customer_id": 1,
  "date": "2024-12-24",
  "amount": 3000.00,
  "mode": "upi",
  "reference_number": "TXN123456789",
  "notes": "Payment for December"
}
```

### Today's Summary
```http
GET /api/payments/summary/today
```

**Response:**
```json
{
  "date": "2024-12-24",
  "total_collected": 25000.00,
  "payment_count": 12,
  "by_mode": [
    {"mode": "cash", "total": 10000.00, "count": 5},
    {"mode": "upi", "total": 12000.00, "count": 6},
    {"mode": "bank", "total": 3000.00, "count": 1}
  ]
}
```

### Outstanding Dues
```http
GET /api/payments/outstanding/all
```

**Response:**
```json
{
  "total_outstanding": 45600.00,
  "customer_count": 15,
  "customers": [
    {
      "customer_id": 1,
      "customer_name": "Rajesh Kumar",
      "phone": "9876543210",
      "total_amount": 3600.00,
      "total_paid": 3000.00,
      "outstanding": 600.00
    }
  ]
}
```

### Monthly Summary
```http
GET /api/payments/monthly/summary?year=2024&month=12
```

---

## 💸 Expenses

### List Expenses
```http
GET /api/expenses?category=feed&start_date=2024-12-01&end_date=2024-12-31
```

### Create Expense
```http
POST /api/expenses
Content-Type: application/json

{
  "category": "feed",
  "amount": 5000.00,
  "date": "2024-12-24",
  "description": "Buffalo feed for December",
  "notes": ""
}
```

**Categories:** feed, vet, medicine, labour, electricity, transport, other

### Today's Summary
```http
GET /api/expenses/summary/today
```

**Response:**
```json
{
  "date": "2024-12-24",
  "total_expenses": 8500.00,
  "by_category": [
    {"category": "feed", "total": 5000.00},
    {"category": "labour", "total": 2000.00},
    {"category": "electricity", "total": 1500.00}
  ]
}
```

### Monthly Summary
```http
GET /api/expenses/summary/monthly?year=2024&month=12
```

---

## 🗑️ Wastage

### List Wastage
```http
GET /api/expenses/wastage?start_date=2024-12-01&end_date=2024-12-31
```

### Record Wastage
```http
POST /api/expenses/wastage
Content-Type: application/json

{
  "date": "2024-12-24",
  "wastage_type": "spoiled",
  "quantity_liters": 5.0,
  "value": 300.00,
  "reason": "Power outage",
  "notes": ""
}
```

**Types:** spoiled, returned, free, discounted

### Wastage Summary
```http
GET /api/expenses/wastage/summary?start_date=2024-12-01&end_date=2024-12-31
```

**Response:**
```json
{
  "start_date": "2024-12-01",
  "end_date": "2024-12-31",
  "total_quantity": 45.5,
  "total_value": 2730.00,
  "by_type": [
    {"type": "spoiled", "quantity": 25.0, "value": 1500.00},
    {"type": "returned", "quantity": 15.5, "value": 930.00},
    {"type": "free", "quantity": 5.0, "value": 300.00}
  ]
}
```

---

## 📊 Dashboard & Reports

### Dashboard Data
```http
GET /api/dashboard
```

**Response:**
```json
{
  "today_milk": 385.5,
  "today_deliveries": 43,
  "money_collected_today": 25000.00,
  "money_pending": 45600.00,
  "best_buffalo": {
    "id": 1,
    "tag_number": "BUF001",
    "average": 12.8
  },
  "worst_buffalo": {
    "id": 15,
    "tag_number": "BUF015",
    "average": 6.2
  },
  "profit_today": 12500.00,
  "profit_month": 385000.00,
  "active_buffalos": 32,
  "active_customers": 45,
  "total_expenses_today": 8500.00,
  "total_expenses_month": 195000.00,
  "wastage_today": 300.00,
  "wastage_month": 2730.00
}
```

### Profit/Loss Report
```http
POST /api/dashboard/reports/profit-loss
Content-Type: application/json

{
  "start_date": "2024-12-01",
  "end_date": "2024-12-31"
}
```

**Response:**
```json
{
  "start_date": "2024-12-01",
  "end_date": "2024-12-31",
  "revenue": {
    "total_revenue": 580000.00,
    "total_payments_received": 534400.00,
    "revenue_per_liter": 60.00
  },
  "production": {
    "total_milk_produced": 11550.5,
    "total_milk_delivered": 9666.67,
    "wastage_quantity": 45.5,
    "utilization_rate": 83.69
  },
  "expenses": {
    "total_expenses": 195000.00,
    "by_category": [
      {"category": "feed", "amount": 95000.00, "percentage": 48.72},
      {"category": "labour", "amount": 60000.00, "percentage": 30.77}
    ],
    "cost_per_liter": 16.88
  },
  "wastage": {
    "total_value": 2730.00,
    "total_quantity": 45.5
  },
  "profit": {
    "net_profit": 382270.00,
    "profit_margin": 65.91
  }
}
```

### Monthly Summary
```http
GET /api/dashboard/reports/monthly-summary?year=2024&month=12
```

---

## 📝 Common Response Codes

- `200 OK` - Successful GET/PUT request
- `201 Created` - Successful POST request
- `204 No Content` - Successful DELETE request
- `400 Bad Request` - Validation error
- `401 Unauthorized` - Missing or invalid token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error (detailed)
- `500 Internal Server Error` - Server error

---

## 🔍 Query Parameters

### Pagination
```
?skip=0&limit=100
```

### Date Filters
```
?start_date=2024-12-01&end_date=2024-12-31
```

### Status Filters
```
?status=active
?is_active=true
?delivered=true
```

### Category Filters
```
?category=feed
```

---

## 💡 Tips

1. **Always include Authorization header** (except for login)
2. **Use ISO date format** (YYYY-MM-DD)
3. **Check response status codes** for error handling
4. **Pagination** is recommended for large datasets
5. **Token expires** in 30 minutes - refresh as needed

---

## 🛠️ Testing with curl

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

### Get Dashboard (with token)
```bash
curl -X GET http://localhost:8000/api/dashboard \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Create Buffalo
```bash
curl -X POST http://localhost:8000/api/buffalos \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"tag_number":"BUF001","breed":"Murrah","status":"active"}'
```

---

## 📖 Full Documentation

For complete interactive API documentation with try-it-out features:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
