# Database Setup Guide

## PostgreSQL Installation & Configuration

### Windows Installation

1. Download PostgreSQL 15 from: https://www.postgresql.org/download/windows/
2. Run the installer and follow the wizard
3. Set a password for the postgres superuser
4. Default port: 5432

### Create Database for Dairy System

#### Method 1: Using pgAdmin (GUI)
1. Open pgAdmin
2. Right-click on "Databases" → Create → Database
3. Name: `dairy_db`
4. Owner: postgres
5. Click Save

#### Method 2: Using psql (Command Line)
```bash
# Open Command Prompt as Administrator
psql -U postgres

# In psql prompt:
CREATE DATABASE dairy_db;
CREATE USER dairy_user WITH PASSWORD 'dairy_password';
GRANT ALL PRIVILEGES ON DATABASE dairy_db TO dairy_user;
\q
```

#### Method 3: Using SQL Script
```sql
-- Save this as create_database.sql and run it

-- Create database
CREATE DATABASE dairy_db
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'English_United States.1252'
    LC_CTYPE = 'English_United States.1252'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- Create user
CREATE USER dairy_user WITH PASSWORD 'dairy_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE dairy_db TO dairy_user;
GRANT ALL ON SCHEMA public TO dairy_user;

-- Connect to dairy_db
\c dairy_db

-- Grant additional privileges
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO dairy_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO dairy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO dairy_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO dairy_user;
```

Run the script:
```bash
psql -U postgres -f create_database.sql
```

---

## Database Configuration in Application

### Update .env file
```env
# Database Configuration
DATABASE_URL=postgresql://dairy_user:dairy_password@localhost:5432/dairy_db

# If using Docker:
DATABASE_URL=postgresql://dairy_user:dairy_password@postgres:5432/dairy_db
```

---

## Verify Database Connection

### Using Python Script

Create `test_connection.py` in backend directory:

```python
import sys
from sqlalchemy import create_engine, text
from app.config import settings

try:
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print("✅ Database connection successful!")
        print(f"PostgreSQL version: {version}")
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    sys.exit(1)
```

Run:
```bash
cd backend
python test_connection.py
```

---

## Initialize Database Tables

The FastAPI application will automatically create all tables when it starts.

### Automatic Table Creation
When you run the application:
```bash
uvicorn app.main:app --reload
```

The following tables will be created:
- users
- buffalos
- milk_collections
- customers
- deliveries
- payments
- expenses
- wastage

### Manual Table Creation (if needed)

Create `init_db.py` in backend directory:

```python
from app.database import engine, Base
from app.models import *

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✅ All tables created successfully!")
```

Run:
```bash
cd backend
python init_db.py
```

---

## Create Admin User

After tables are created, create the admin user:

```bash
cd backend
python create_admin.py
```

This will create:
- Username: admin
- Password: admin123
- Role: admin

**⚠️ IMPORTANT: Change this password after first login!**

---

## Database Backup & Restore

### Backup Database
```bash
# Backup to file
pg_dump -U dairy_user dairy_db > dairy_backup.sql

# Backup with compression
pg_dump -U dairy_user dairy_db | gzip > dairy_backup.sql.gz
```

### Restore Database
```bash
# Restore from file
psql -U dairy_user dairy_db < dairy_backup.sql

# Restore from compressed file
gunzip -c dairy_backup.sql.gz | psql -U dairy_user dairy_db
```

### Automated Backup Script (Windows)

Create `backup.bat`:
```batch
@echo off
set PGPASSWORD=dairy_password
set BACKUP_DIR=C:\dairy_backups
set TIMESTAMP=%DATE:~-4,4%%DATE:~-10,2%%DATE:~-7,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%

mkdir %BACKUP_DIR% 2>nul
pg_dump -U dairy_user dairy_db > "%BACKUP_DIR%\dairy_backup_%TIMESTAMP%.sql"

echo Backup completed: dairy_backup_%TIMESTAMP%.sql
```

Schedule this script to run daily using Windows Task Scheduler.

---

## Troubleshooting

### Connection Refused
```
Error: could not connect to server: Connection refused
```
**Solution:**
- Check if PostgreSQL service is running
- Windows Services → PostgreSQL → Start
- Or: `pg_ctl start -D "C:\Program Files\PostgreSQL\15\data"`

### Authentication Failed
```
Error: password authentication failed for user "dairy_user"
```
**Solution:**
- Verify password in .env file
- Check pg_hba.conf authentication method
- Restart PostgreSQL after changes

### Database Does Not Exist
```
Error: database "dairy_db" does not exist
```
**Solution:**
- Create the database using SQL commands above
- Verify database name in .env file

### Permission Denied
```
Error: permission denied for schema public
```
**Solution:**
```sql
GRANT ALL ON SCHEMA public TO dairy_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO dairy_user;
```

---

## Performance Optimization

### Add Indexes (Already included in models)
The application includes indexes on:
- Buffalo tag_number, status
- Milk collection date, buffalo_id
- Customer phone, is_active
- Delivery date, customer_id
- Payment date, customer_id
- Expense date, category
- Wastage date, type

### Connection Pooling
Already configured in SQLAlchemy:
```python
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

### Vacuum Database (Maintenance)
```sql
VACUUM ANALYZE;
```

---

## Docker Database Setup

When using Docker Compose, the database is automatically:
- Created with correct credentials
- Configured with health checks
- Persisted in a volume
- Accessible on port 5432

No manual setup needed!

```bash
docker-compose up -d
```

---

## Check Database Status

### Connect to database
```bash
psql -U dairy_user -d dairy_db
```

### Useful commands in psql
```sql
-- List all tables
\dt

-- Describe a table
\d users

-- Count records
SELECT COUNT(*) FROM users;

-- Check all tables
SELECT schemaname, tablename FROM pg_tables WHERE schemaname = 'public';

-- Exit
\q
```

---

## Security Recommendations

1. **Change default passwords**
   - Update DATABASE_URL in .env
   - Change postgres superuser password

2. **Use strong passwords**
   - Minimum 16 characters
   - Mix of letters, numbers, symbols

3. **Restrict access**
   - Configure pg_hba.conf for allowed hosts
   - Use SSL for remote connections

4. **Regular backups**
   - Automated daily backups
   - Test restore procedures
   - Store backups securely

5. **Monitor access**
   - Check PostgreSQL logs
   - Monitor connection attempts
   - Review user activities

---

## Production Checklist

- [ ] PostgreSQL 15 installed
- [ ] Database created (dairy_db)
- [ ] User created (dairy_user)
- [ ] Permissions granted
- [ ] Connection tested
- [ ] Tables created
- [ ] Admin user created
- [ ] Backup script configured
- [ ] Firewall rules set (if needed)
- [ ] SSL configured (production)
- [ ] Monitoring setup
- [ ] Documentation reviewed

---

## Support

If you encounter database issues:
1. Check PostgreSQL logs: `C:\Program Files\PostgreSQL\15\data\log\`
2. Verify service is running: Windows Services → PostgreSQL
3. Test connection: `psql -U postgres -d dairy_db`
4. Review error messages carefully
5. Check .env file configuration

For more help, refer to:
- PostgreSQL documentation: https://www.postgresql.org/docs/
- SETUP.md for application setup
- README.md for system overview
