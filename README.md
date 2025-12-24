# Dairy Business Management System

A production-ready, full-stack dairy business management system built for real-world dairy operations with 30-35 buffalos and daily milk delivery customers.

## 🎯 System Overview

This system provides comprehensive business intelligence for dairy operations, answering critical questions:

- How much milk did each buffalo produce today?
- Who are my top & worst customers?
- Who hasn't paid?
- What is my profit per day/month?
- Which buffalo is wasting feed?
- Where am I losing milk or money?

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT
- **API**: REST

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Icons**: Lucide React

### Deployment
- **Containerization**: Docker & Docker Compose
- **Database**: PostgreSQL 15
- **Web Server**: Nginx (for frontend)

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Installation

1. **Clone the repository**
```bash
cd dairy
```

2. **Configure environment variables**
```bash
cd backend
cp .env.example .env
# Edit .env with your SECRET_KEY
```

3. **Start the application with Docker**
```bash
cd ..
docker-compose up -d
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### First-Time Setup

1. **Create admin user** (use API docs or curl):
```bash
# You'll need to create the first admin user directly in the database
# or use the register endpoint with a temporary bypass
```

2. **Access the system**
- Navigate to http://localhost:3000
- Login with your credentials

## 📊 System Modules

### 1. Buffalo Management
- Track individual buffalo productivity
- Monitor lactation periods
- Calculate feed costs
- View performance analytics (daily, 7-day, 30-day trends)
- Identify top and worst performers

### 2. Milk Collection System
- Log daily milk collections (morning/evening)
- Track quantity and fat percentage
- View daily totals by buffalo
- Historical milk production data

### 3. Customer & Delivery Management
- Maintain customer database
- Daily delivery tracking
- Route management
- Customer billing information

### 4. Billing & Payments
- Automatic monthly bill calculation
- Payment tracking (cash, UPI, bank)
- Outstanding dues monitoring
- Payment history

### 5. Expense Management
- Track all business expenses
- Categorize expenses (feed, vet, medicine, labour, etc.)
- Calculate cost per liter
- Monthly expense analysis

### 6. Waste & Loss Tracking
- Record milk wastage (spoiled, returned, free, discounted)
- Calculate monetary loss
- Monthly wastage reports

### 7. Dashboard & Analytics
- Today's milk production
- Active deliveries
- Money collected vs pending
- Best/worst buffalo performance
- Daily and monthly profit
- Business health metrics

### 8. User Management
- Role-based access (Admin, Worker)
- JWT authentication
- Secure password hashing

## 📁 Project Structure

```
dairy-system/
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models
│   │   ├── routes/          # API endpoints
│   │   ├── database.py      # Database configuration
│   │   ├── auth.py          # Authentication logic
│   │   ├── schemas.py       # Pydantic schemas
│   │   ├── config.py        # App configuration
│   │   └── main.py          # FastAPI application
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── api/            # API client
│   │   ├── components/     # React components
│   │   ├── context/        # Context providers
│   │   ├── pages/          # Page components
│   │   ├── types/          # TypeScript types
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── Dockerfile
│   ├── nginx.conf
│   └── tailwind.config.js
├── docker-compose.yml
└── README.md
```

## 🔧 Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## 🔐 Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control
- CORS configuration
- SQL injection prevention (SQLAlchemy ORM)

## 📈 Business Intelligence

The system provides comprehensive analytics:

1. **Production Metrics**
   - Daily/weekly/monthly milk production
   - Per-buffalo productivity
   - Production trends

2. **Financial Metrics**
   - Revenue tracking
   - Expense analysis
   - Profit/loss calculations
   - Outstanding dues

3. **Performance Indicators**
   - Top performing buffalos
   - Underperforming assets
   - Customer analysis
   - Wastage monitoring

## 🔄 API Endpoints

See the complete API documentation at: http://localhost:8000/docs

Key endpoint categories:
- `/api/auth/*` - Authentication
- `/api/buffalos/*` - Buffalo management
- `/api/milk/*` - Milk collection
- `/api/customers/*` - Customer & delivery management
- `/api/payments/*` - Payment tracking
- `/api/expenses/*` - Expense & wastage tracking
- `/api/dashboard/*` - Dashboard & reports

## 🐛 Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env file
- Verify database credentials

### Frontend Not Loading
- Check if backend is running
- Verify CORS settings
- Check browser console for errors

### Docker Issues
- Run `docker-compose down -v` to reset
- Check Docker logs: `docker-compose logs`

## 📝 License

This is a proprietary system developed for dairy business management.

## 🤝 Support

For support and queries, contact the development team.

## 🎯 Future Enhancements

- Mobile application
- SMS/WhatsApp notifications
- Invoice PDF generation
- Advanced analytics with charts
- Inventory management
- Breeding records
- Health tracking integration
