from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from app.config import settings
from app.database import init_db
from app.routes import (
    admin,
    skills,
    projects,
    portfolio
)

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

# CORS CONFIGURATION
app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "https://almaaz-portfolio.netlify.app"
    ],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REGISTER ROUTERS
app.include_router(admin.router)
app.include_router(skills.router)
app.include_router(projects.router)
app.include_router(portfolio.router)

# ROOT ENDPOINT
@app.get("/")
def root():
    return {
        "message" : "Almaaz Portfolio API is running!",
        "status" : "online"
    }

# HEALTH CHECK
@app.get("/health")
def health_check():
    return {
        "status" : "healthy"
    }