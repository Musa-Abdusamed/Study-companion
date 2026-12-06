from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Welcome to ASTU Study Companion API",
        "project": "ASTU Study Companion"
    }