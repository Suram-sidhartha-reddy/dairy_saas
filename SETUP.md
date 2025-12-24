# Quick Setup Guide

## Step 1: Environment Setup

1. Copy the environment example file:
```bash
cd backend
copy .env.example .env
```

2. Edit `.env` and set a strong SECRET_KEY:
```
SECRET_KEY=your-very-secure-secret-key-minimum-32-characters-long
```

## Step 2: Start the System

### Using Docker (Recommended)

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- Backend API on port 8000
- Frontend UI on port 3000

### Manual Setup (Development)

#### Backend:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Database:
Create PostgreSQL database:
```sql
CREATE DATABASE dairy_db;
CREATE USER dairy_user WITH PASSWORD 'dairy_password';
GRANT ALL PRIVILEGES ON DATABASE dairy_db TO dairy_user;
```

#### Frontend:
```bash
cd frontend
npm install
npm run dev
```

## Step 3: Create Admin User

### Method 1: Using Python Script

Create a file `create_admin.py` in backend directory:

```python
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash

db = SessionLocal()

admin = User(
    username="admin",
    email="admin@dairy.com",
    hashed_password=get_password_hash("admin123"),
    full_name="Administrator",
    role="admin",
    is_active=True
)

db.add(admin)
db.commit()
print("Admin user created successfully!")
db.close()
```

Run it:
```bash
python create_admin.py
```

### Method 2: Using PostgreSQL

```sql
-- Connect to dairy_db
INSERT INTO users (username, email, hashed_password, full_name, role, is_active, created_at)
VALUES ('admin', 'admin@dairy.com', '$2b$12$your-hashed-password', 'Administrator', 'admin', true, NOW());
```

## Step 4: Access the System

1. Open browser: http://localhost:3000
2. Login with:
   - Username: admin
   - Password: admin123 (or your password)

## Step 5: Initial Data Entry

### Add Buffalos
1. Go to Buffalos page
2. Click "Add Buffalo"
3. Enter tag number, breed, age, etc.

### Add Customers
1. Go to Customers page
2. Click "Add Customer"
3. Enter customer details

### Log Milk Collection
1. Go to Milk Collection page
2. Click "Log Collection"
3. Select buffalo, enter quantity

### Record Deliveries
1. Go to Deliveries page
2. Log daily deliveries

### Track Payments
1. Go to Payments page
2. Record customer payments

### Add Expenses
1. Go to Expenses page
2. Log daily expenses by category

## Troubleshooting

### Backend won't start
- Check if PostgreSQL is running
- Verify .env file exists and has correct values
- Check port 8000 is not in use

### Frontend won't start
- Run `npm install` in frontend directory
- Check if backend is running on port 8000
- Verify node_modules exists

### Database connection error
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Test connection: `psql -U dairy_user -d dairy_db`

### Docker issues
```bash
docker-compose down -v
docker-compose up --build
```

## Production Deployment Checklist

- [ ] Change SECRET_KEY to strong random value
- [ ] Update database password
- [ ] Configure CORS for production domain
- [ ] Set up SSL/HTTPS
- [ ] Configure backup strategy
- [ ] Set up monitoring
- [ ] Create regular database backups
- [ ] Document admin credentials securely
- [ ] Test all functionality
- [ ] Set up logging

## Default Ports

- Frontend: 3000
- Backend: 8000
- PostgreSQL: 5432
- API Docs: http://localhost:8000/docs

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Review API documentation: http://localhost:8000/docs
3. Check README.md for detailed information
