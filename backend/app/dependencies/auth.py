from fastapi import Cookie, Depends, Header, HTTPException, status
from jose import JWTError

from app.database.mongodb import get_mongo_db
from app.utils.security import decode_access_token


async def get_current_user(
    access_token: str | None = Cookie(default=None),
):
    if not access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        user_id = decode_access_token(access_token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or invalid")

    db = get_mongo_db()
    from bson import ObjectId
    try:
        user = db.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def require_csrf(
    access_token: str | None = Cookie(default=None),
    x_csrf_token: str | None = Header(default=None),
    csrf_token: str | None = Cookie(default=None),
):
    if access_token and (not x_csrf_token or not csrf_token or x_csrf_token != csrf_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed")
