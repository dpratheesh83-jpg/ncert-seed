from fastapi import APIRouter, Depends
from app.api.routes.auth import current_user
from app.services.accounts import study_progress

router = APIRouter()

@router.get("/progress")
def progress(user: dict = Depends(current_user)):
    return study_progress(user["id"])
