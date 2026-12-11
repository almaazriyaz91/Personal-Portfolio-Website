from datetime import timedelta
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

def test_authentication():
    print("\nStarting Authentication Tests...\n")

    # PASSWORD HASHING
    password = "MySecurePassword123!"
    hashed_password = hash_password(password)

    assert hashed_password != password
    print("Password Hashing: PASSED")

    assert verify_password(
        password,
        hashed_password
    )
    print("Password Verification: PASSED")

    assert not verify_password(
        "WrongPassword123!",
        hashed_password
    )
    print("Invalid Password Rejection: PASSED")

    # JWT TOKEN GENERATION
    token = create_access_token(
        data={
            "sub" : "almaaz"
        }
    )

    assert isinstance(token, str)
    print("JWT Token Generation: PASSED")

    # JWT TOKEN VERIFICATION
    username = decode_access_token(token)

    assert username == "almaaz"
    print("JWT Token Verification: PASSED")

    # INVALID TOKEN
    invalid_token = decode_access_token(
        "invalid.jwt.token"
    )

    assert invalid_token is None
    print("Invalid Token Rejection: PASSED")

    # EXPIRE TOKEN
    expired_token = create_access_token(
        data={
            "sub" : "almaaz"
        },
        expires_delta=timedelta(seconds=-1)
    )

    assert decode_access_token(expired_token) is None
    print("Expired Token Rejection: PASSED")

    print("\nALL AUTHENTICATION TESTS PASSED!")

if __name__ == "__main__":
    test_authentication()