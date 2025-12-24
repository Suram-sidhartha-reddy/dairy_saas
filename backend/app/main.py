from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import auth, buffalos, milk, customers, payments, expenses, dashboard

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Dairy Business Management System",
    description="Production-ready system for managing dairy operations, buffalo productivity, milk collection, customer billing, and profit analysis",
    version="1.0.0"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(buffalos.router)
app.include_router(milk.router)
app.include_router(customers.router)
app.include_router(payments.router)
app.include_router(expenses.router)
app.include_router(dashboard.router)

@app.get("/")
def read_root():
    return {
        "message": "Dairy Business Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "operational"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
