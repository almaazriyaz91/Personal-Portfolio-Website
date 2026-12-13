from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.database import init_db
from app.routes import admin

# APPLICATION LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Database
    init_db()

    yield
    # Application Shutdown

# FASTAPI APPLICATION
app = FastAPI(
    title=settings.APP_NAME,
    description="Almaaz Personal Portfolio Backend API",
    version="1.0.0",
    lifespan=lifespan
)

# REGISTER ROUTERS
app.include_router(admin.router)

# ROOT ENDPOINT
@app.get("/")
def root():
    return {
        "meesage" : "Almaaz Portfolio API is running!",
        "status" : "online"
    }

# HEALTH CHECK
@app.get("/health")
def health_check():
    return {
        "status" : "healthy"
    }