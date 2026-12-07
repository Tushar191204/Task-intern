from fastapi import APIRouter, Depends, Request, Response

from app.config.settings import settings
from app.dependencies.auth import get_current_user, require_csrf
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth_service import AuthService
from app.rate_limit import limiter
from app.utils.security import create_access_token, new_csrf_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
auth_service = AuthService()


def set_session(response: Response, user_id: str) -> None:
    token = create_access_token(user_id)
    csrf = new_csrf_token()
    response.set_cookie("access_token", token, httponly=True, secure=settings.cookie_secure,
                        samesite="strict", max_age=settings.access_token_minutes * 60, path="/")
    response.set_cookie("csrf_token", csrf, httponly=False, secure=settings.cookie_secure,
                        samesite="strict", max_age=settings.access_token_minutes * 60, path="/")
    response.headers["X-CSRF-Token"] = csrf


@router.post("/register", status_code=201)
@limiter.limit("5/minute")
def register(request: Request, payload: RegisterRequest, response: Response):
    user = auth_service.register(payload.full_name, payload.email, payload.password)
    set_session(response, str(user["_id"]))
    return _user_payload(user)


@router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, payload: LoginRequest, response: Response):
    user = auth_service.login(payload.email, payload.password)
    set_session(response, str(user["_id"]))
    return _user_payload(user)


@router.post("/logout", dependencies=[Depends(require_csrf)])
def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("csrf_token", path="/")
    return {"message": "Logged out"}


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return _user_payload(user)


def _user_payload(user: dict) -> dict:
    return {
        "_id": str(user["_id"]), "full_name": user["full_name"], "email": user["email"],
        "bio": user.get("bio", ""), "profile_picture": user.get("profile_picture"),
        "created_at": user["created_at"], "updated_at": user["updated_at"],
    }
