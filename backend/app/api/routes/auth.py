from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.config import ADMIN_EMAILS
from app.schemas import AuthRequest, AuthResponse, RegisterRequest, UserResponse
from app.services import accounts

router = APIRouter()
bearer = HTTPBearer(auto_error=False)

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    payload = accounts.decode_token(credentials.credentials)
    user = accounts.get_user(payload.get("sub", "")) if payload else None
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return user

def optional_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict | None:
    if credentials is None:
        return None
    payload = accounts.decode_token(credentials.credentials)
    user = accounts.get_user(payload.get("sub", "")) if payload else None
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return user

def admin_user(user: dict = Depends(current_user)) -> dict:
    if not user["is_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

@router.post("/auth/register", response_model=AuthResponse, status_code=201)
def register(payload: RegisterRequest):
    if payload.email.casefold() in ADMIN_EMAILS:
        raise HTTPException(status_code=403, detail="Admin accounts must be provisioned by an operator")
    try:
        user = accounts.create_user(payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    user = accounts.get_user(user["id"])
    return {"access_token": accounts.issue_token(user), "token_type": "bearer", "user": user}

@router.post("/auth/login", response_model=AuthResponse)
def login(payload: AuthRequest):
    user = accounts.authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    user = accounts.get_user(user["id"])
    return {"access_token": accounts.issue_token(user), "token_type": "bearer", "user": user}

@router.get("/auth/me", response_model=UserResponse)
def me(user: dict = Depends(current_user)):
    return user
