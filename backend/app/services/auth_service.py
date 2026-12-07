from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database.mongodb import get_mongo_db
from app.utils.security import hash_password, verify_password


class AuthService:
    def register(self, full_name: str, email: str, password: str) -> dict:
        db = get_mongo_db()
        normalized_email = email.lower().strip()
        if db.users.find_one({"email": normalized_email}):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        now = datetime.now(timezone.utc)
        user = {
            "full_name": full_name.strip(), "email": normalized_email,
            "hashed_password": hash_password(password), "bio": "",
            "profile_picture": None, "created_at": now, "updated_at": now,
        }
        try:
            result = db.users.insert_one(user)
        except DuplicateKeyError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="Email already registered") from exc
        user["_id"] = result.inserted_id
        return user

    def login(self, email: str, password: str) -> dict:
        user = get_mongo_db().users.find_one({"email": email.lower().strip()})
        if not user or not verify_password(password, user["hashed_password"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
        return user
