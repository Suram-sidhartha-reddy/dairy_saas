# Troubleshooting Guide

## Common Issues and Solutions

---

## 🔴 Backend Issues

### Issue: "ModuleNotFoundError: No module named 'app'"

**Cause:** Running Python from wrong directory

**Solution:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

---

### Issue: "Database connection refused"

**Causes & Solutions:**

1. **PostgreSQL not running**
```bash
# Windows: Check Services
services.msc
# Look for PostgreSQL service and start it
```

2. **Wrong credentials in .env**
```env
# Check backend/.env
DATABASE_URL=postgresql://dairy_user:dairy_password@localhost:5432/dairy_db
```

3. **Database doesn't exist**
```sql
-- Connect to PostgreSQL
psql -U postgres
-- Create database
CREATE DATABASE dairy_db;
```

---

### Issue: "JWT token validation error"

**Solutions:**

1. **Token expired** (expires in 30 minutes)
   - Login again to get new token

2. **Invalid SECRET_KEY**
   - Ensure .env has SECRET_KEY set
   - Don't change SECRET_KEY after creating tokens

3. **Missing Authorization header**
```bash
# Include in request
Authorization: Bearer your_token_here
```

---

### Issue: "Port 8000 already in use"

**Solutions:**

1. **Kill existing process**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

2. **Change port**
```bash
uvicorn app.main:app --port 8001 --reload
```

---

### Issue: "Cannot import name 'Base' from 'app.database'"

**Cause:** Circular import or missing __init__.py

**Solution:**
- Check all __init__.py files exist
- Verify import order in models

---

## 🔴 Frontend Issues

### Issue: "npm ERR! Cannot find module"

**Solutions:**

1. **Install dependencies**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

2. **Node version issue**
```bash
# Check Node version
node --version  # Should be 18+
```

---

### Issue: "Network Error" when calling API

**Causes & Solutions:**

1. **Backend not running**
```bash
# Check if backend is running on port 8000
curl http://localhost:8000/health
```

2. **CORS issue**
   - Backend main.py already has CORS configured
   - Check if origin is allowed

3. **Wrong API URL**
```typescript
// Check frontend/src/api/index.ts
const API_URL = 'http://localhost:8000/api';
```

---

### Issue: "Vite build fails"

**Solutions:**

1. **TypeScript errors**
```bash
npm run build -- --noEmit
# Fix all TypeScript errors shown
```

2. **Memory issue**
```bash
# Increase memory
NODE_OPTIONS=--max_old_space_size=4096 npm run build
```

---

### Issue: "White screen after deployment"

**Solutions:**

1. **Check browser console** for errors

2. **Base path issue**
```typescript
// vite.config.ts
export default defineConfig({
  base: '/',  // or '/dairy/' if deployed to subdirectory
})
```

3. **API URL in production**
```typescript
// Update API_URL for production
const API_URL = process.env.VITE_API_URL || 'http://localhost:8000/api';
```

---

## 🔴 Docker Issues

### Issue: "docker-compose command not found"

**Solution:**
```bash
# Use docker compose (without hyphen) for Docker Desktop
docker compose up -d
```

---

### Issue: "Container exits immediately"

**Solutions:**

1. **Check logs**
```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
```

2. **Database not ready**
   - Wait for postgres health check
   - Backend has depends_on postgres

---

### Issue: "Cannot connect to postgres container"

**Solutions:**

1. **Check container is running**
```bash
docker-compose ps
```

2. **Use correct hostname**
```env
# In Docker, use service name as hostname
DATABASE_URL=postgresql://dairy_user:dairy_password@postgres:5432/dairy_db
```

3. **Restart containers**
```bash
docker-compose down -v
docker-compose up -d
```

---

### Issue: "Port already in use"

**Solutions:**

1. **Stop existing containers**
```bash
docker-compose down
```

2. **Change ports in docker-compose.yml**
```yaml
services:
  frontend:
    ports:
      - "3001:80"  # Change from 3000 to 3001
```

---

## 🔴 Database Issues

### Issue: "Table does not exist"

**Solutions:**

1. **Create tables**
```bash
cd backend
python
>>> from app.database import engine, Base
>>> from app.models import *
>>> Base.metadata.create_all(bind=engine)
```

2. **Or let FastAPI create them**
```bash
# Tables are auto-created on app start
uvicorn app.main:app --reload
```

---

### Issue: "Permission denied for schema public"

**Solution:**
```sql
-- Connect as postgres user
psql -U postgres -d dairy_db

-- Grant permissions
GRANT ALL ON SCHEMA public TO dairy_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO dairy_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO dairy_user;
```

---

### Issue: "Too many connections"

**Solutions:**

1. **Check current connections**
```sql
SELECT count(*) FROM pg_stat_activity WHERE datname = 'dairy_db';
```

2. **Kill idle connections**
```sql
SELECT pg_terminate_backend(pid) 
FROM pg_stat_activity 
WHERE datname = 'dairy_db' 
AND state = 'idle';
```

3. **Increase max_connections**
```sql
ALTER SYSTEM SET max_connections = 200;
-- Restart PostgreSQL
```

---

## 🔴 Authentication Issues

### Issue: "Invalid credentials"

**Solutions:**

1. **Check username/password**
   - Default: admin / admin123

2. **Create admin user**
```bash
cd backend
python create_admin.py
```

3. **Check user in database**
```sql
SELECT username, role FROM users;
```

---

### Issue: "403 Forbidden - Not enough permissions"

**Solution:**
- Check user role
- Admin required for certain operations
- Worker has limited access

---

## 🔴 Performance Issues

### Issue: "Slow API responses"

**Solutions:**

1. **Check database indexes**
   - Already included in models

2. **Add pagination**
```http
GET /api/buffalos?skip=0&limit=50
```

3. **Database maintenance**
```sql
VACUUM ANALYZE;
REINDEX DATABASE dairy_db;
```

---

### Issue: "Frontend loading slowly"

**Solutions:**

1. **Build for production**
```bash
npm run build
# Serve the dist folder
```

2. **Check network tab** in browser DevTools

3. **Optimize images and assets**

---

## 🔴 Data Issues

### Issue: "Outstanding dues showing incorrect amount"

**Cause:** Payment records don't match deliveries

**Solution:**
1. Verify all deliveries are recorded
2. Check payment amounts
3. Review date ranges in queries

---

### Issue: "Analytics showing zero"

**Causes:**
1. No data for selected period
2. Date filter too restrictive
3. Buffalo has no milk collections

**Solution:**
- Check date ranges
- Verify data exists in database
```sql
SELECT * FROM milk_collections WHERE buffalo_id = 1;
```

---

## 📋 Diagnostic Commands

### Check Backend Status
```bash
# Check if backend is running
curl http://localhost:8000/health

# Check API docs
curl http://localhost:8000/docs
```

### Check Database Connection
```bash
# Connect to database
psql -U dairy_user -d dairy_db

# List tables
\dt

# Check record counts
SELECT 
  (SELECT COUNT(*) FROM users) as users,
  (SELECT COUNT(*) FROM buffalos) as buffalos,
  (SELECT COUNT(*) FROM customers) as customers;
```

### Check Docker Status
```bash
# List containers
docker-compose ps

# View logs
docker-compose logs --tail=50 backend
docker-compose logs --tail=50 frontend
docker-compose logs --tail=50 postgres

# Check resource usage
docker stats
```

### Check Frontend Status
```bash
# Check if frontend is running
curl http://localhost:3000

# Build and check for errors
npm run build
```

---

## 🆘 Emergency Fixes

### Complete Reset (Docker)
```bash
# Stop and remove everything
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Rebuild and start
docker-compose up --build -d
```

### Complete Reset (Manual)
```bash
# Drop and recreate database
psql -U postgres
DROP DATABASE dairy_db;
CREATE DATABASE dairy_db;
GRANT ALL PRIVILEGES ON DATABASE dairy_db TO dairy_user;

# Reinstall backend dependencies
cd backend
rm -rf venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Reinstall frontend dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install

# Create tables and admin user
cd backend
python
>>> from app.database import engine, Base
>>> from app.models import *
>>> Base.metadata.create_all(bind=engine)
>>> exit()
python create_admin.py
```

---

## 📞 Getting Help

### Information to Provide:

1. **Error message** (complete text)
2. **Steps to reproduce**
3. **System information**
   - OS version
   - Python version
   - Node version
   - PostgreSQL version
4. **Relevant logs**
5. **What you've tried**

### Where to Look:

1. **Browser Console** (F12)
   - For frontend errors
   - Network requests

2. **Terminal Output**
   - Backend errors
   - Database errors

3. **Log Files**
   - PostgreSQL: `C:\Program Files\PostgreSQL\15\data\log\`
   - Docker: `docker-compose logs`

4. **API Documentation**
   - http://localhost:8000/docs
   - Swagger UI for testing

---

## ✅ Prevention Tips

1. **Always activate virtual environment**
```bash
cd backend
venv\Scripts\activate
```

2. **Keep dependencies updated**
```bash
pip list --outdated
npm outdated
```

3. **Regular database backups**
```bash
pg_dump -U dairy_user dairy_db > backup.sql
```

4. **Test after changes**
- Run backend: Check http://localhost:8000/docs
- Run frontend: Check http://localhost:3000
- Test key features

5. **Monitor logs**
```bash
# Keep terminal open to watch logs
docker-compose logs -f
```

6. **Use environment variables**
- Never hardcode passwords
- Keep .env file secure
- Don't commit .env to git

---

## 📚 Additional Resources

- PostgreSQL Docs: https://www.postgresql.org/docs/
- FastAPI Docs: https://fastapi.tiangolo.com/
- React Docs: https://react.dev/
- Docker Docs: https://docs.docker.com/
- Vite Docs: https://vitejs.dev/

---

**Still having issues?**
1. Review SETUP.md for initial setup
2. Check API_REFERENCE.md for API usage
3. Read DATABASE_SETUP.md for database issues
4. Review logs carefully
5. Google the exact error message
