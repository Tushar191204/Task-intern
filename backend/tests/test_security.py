from app.schemas.auth import RegisterRequest
from app.utils.security import hash_password, verify_password


def test_password_hash_roundtrip():
    hashed = hash_password("a-secure-password")
    assert hashed != "a-secure-password"
    assert verify_password("a-secure-password", hashed)


def test_registration_passwords_must_match():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        RegisterRequest(full_name="Alex Morgan", email="alex@example.com",
                        password="password123", confirm_password="different")
