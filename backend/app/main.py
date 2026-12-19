from fastapi import FastAPI
from backend.app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="An AI-powered GitHub repository maintenance assistant.",
    version="0.1.0",
    debug=settings.DEBUG,
)


@app.get("/")
def root():
    return {
        "message": f"{settings.APP_NAME} is running!",
        "environment": settings.APP_ENV,
        "status": "healthy",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}