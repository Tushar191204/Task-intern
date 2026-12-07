from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user, require_csrf
from app.schemas.auth import ProfileUpdateRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Profile"])
service = UserService()


@router.get("/profile")
def get_profile(user: dict = Depends(get_current_user)):
    return _profile(service.get_profile(user))


@router.put("/profile", dependencies=[Depends(require_csrf)])
def update_profile(payload: ProfileUpdateRequest, user: dict = Depends(get_current_user)):
    return _profile(service.update_profile(user, payload.model_dump(exclude_unset=True)))


def _profile(user: dict) -> dict:
    return {
        "_id": str(user["_id"]), "full_name": user["full_name"], "email": user["email"],
        "bio": user.get("bio", ""), "profile_picture": user.get("profile_picture"),
        "created_at": user["created_at"], "updated_at": user["updated_at"],
    }
