from fastapi import APIRouter

from app.core.config import get_settings
from app.interfaces.api.schemas import LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    return LoginResponse(
        token=get_settings().mock_auth_token,
        user={"email": payload.email, "name": "Mock Interview User", "role": "interviewer"},
    )
