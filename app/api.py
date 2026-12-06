from fastapi import FastAPI

app = FastAPI(
    title="ASTU Study Companion API",
    description="AI-powered study assistant using RAG",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to ASTU Study Companion API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "ASTU Study Companion"
    }