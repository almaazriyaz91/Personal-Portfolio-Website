from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import admin, skills, projects, portfolio

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run `alembic upgrade head` before starting the application.
    yield

app = FastAPI(title=settings.APP_NAME, description="Almaaz Personal Portfolio Backend API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(admin.router)
app.include_router(skills.router)
app.include_router(projects.router)
app.include_router(portfolio.router)

@app.get("/")
def root():
    return {"message": "Almaaz Portfolio API is running!", "status": "online"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
