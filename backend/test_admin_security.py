from datetime import timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base, get_db
from app.models import AdminUser
from app.auth import (
    hash_password,
    create_access_token
)


# TEST DATABASE CONFIGURATION
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={
        "check_same_thread": False
    },
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)


# DATABASE DEPENDENCY OVERRIDE
def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db

    finally:
        db.close()


# TEST CREDENTIALS
ACTIVE_USERNAME = "test_admin"
ACTIVE_PASSWORD = "TestPassword123!"
INACTIVE_USERNAME = "inactive_admin"
INACTIVE_PASSWORD = "InactivePassword123!"


# TEST SETUP
def setup_test_database():
    # CREATE TEST TABLES
    Base.metadata.create_all(
        bind=test_engine
    )
    db = TestingSessionLocal()

    try:
        # CREATE ACTIVE ADMIN
        active_admin = AdminUser(
            username=ACTIVE_USERNAME,
            password_hash=hash_password(
                ACTIVE_PASSWORD
            ),
            is_active=True
        )

        # CREATE INACTIVE ADMIN
        inactive_admin = AdminUser(
            username=INACTIVE_USERNAME,
            password_hash=hash_password(
                INACTIVE_PASSWORD
            ),
            is_active=False
        )

        db.add(active_admin)
        db.add(inactive_admin)
        db.commit()

    finally:
        db.close()

  
# TEST HELPER
def check_status(
    response,
    expected_status,
    test_name
):

    actual_status = response.status_code

    assert actual_status == expected_status, (
        f"{test_name} FAILED! "
        f"Expected {expected_status}, "
        f"Received {actual_status}. "
        f"Response: {response.text}"
    )

    print(
        f"{test_name}: PASSED "
        f"({actual_status})"
    )


# ADMIN SECURITY TESTS
def test_admin_security():
    print("\n===================================")
    print("STARTING ADMIN SECURITY TESTS")
    print("===================================\n")

    # INITIALIZE TEST DATABASE
    setup_test_database()

    # OVERRIDE DATABASE DEPENDENCY
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            # TEST 1: CORRECT CREDENTIALS
            response = client.post(
                "/api/admin/login",

                data={
                    "username": ACTIVE_USERNAME,
                    "password": ACTIVE_PASSWORD
                }
            )

            check_status(
                response,
                200,
                "Correct Admin Credentials"
            )

            # SAVE VALID TOKEN
            valid_token = response.json()[
                "access_token"
            ]

            # TEST 2: INCORRECT PASSWORD
            response = client.post(
                "/api/admin/login",

                data={
                    "username": ACTIVE_USERNAME,
                    "password": "WrongPassword123!"
                }
            )

            check_status(
                response,
                401,
                "Incorrect Password Rejection"
            )

            # TEST 3: UNKNOWN USERNAME
            response = client.post(
                "/api/admin/login",

                data={
                    "username": "unknown_admin",
                    "password": "RandomPassword123!"
                }
            )

            check_status(
                response,
                401,
                "Unknown Username Rejection"
            )

            # TEST 4: INACTIVE ADMIN LOGIN
            response = client.post(
                "/api/admin/login",

                data={
                    "username": INACTIVE_USERNAME,
                    "password": INACTIVE_PASSWORD
                }
            )

            check_status(
                response,
                403,
                "Inactive Admin Login Rejection"
            )

            # TEST 5: INVALID JWT TOKEN
            response = client.get(
                "/api/admin/me",

                headers={
                    "Authorization": "Bearer invalid.jwt.token"
                }
            )

            check_status(
                response,
                401,
                "Invalid JWT Rejection"
            )

            # TEST 6: EXPIRED JWT TOKEN
            expired_token = create_access_token(
                data={

                    "sub": ACTIVE_USERNAME
                },
                expires_delta=timedelta(
                    seconds=-1
                )
            )

            response = client.get(
                "/api/admin/me",

                headers={
                    "Authorization": f"Bearer {expired_token}"
                }
            )

            check_status(
                response,
                401,
                "Expired JWT Rejection"
            )

            # TEST 7: INACTIVE ADMIN PROTECTED ACCESS
            inactive_token = create_access_token(
                data={
                    "sub": INACTIVE_USERNAME
                }
            )

            response = client.get(
                "/api/admin/me",

                headers={
                    "Authorization": f"Bearer {inactive_token}"
                }
            )

            check_status(
                response,
                403,
                "Inactive Admin Protected Access Rejection"
            )

            # ADDITIONAL TEST: VALID JWT ACCESS
            response = client.get(
                "/api/admin/me",

                headers={
                    "Authorization": f"Bearer {valid_token}"
                }
            )

            check_status(
                response,
                200,
                "Valid Admin JWT Access"
            )

            # VERIFY ADMIN INFORMATION
            admin_data = response.json()
            assert admin_data["username"] == ACTIVE_USERNAME
            assert admin_data["is_active"] is True

            print("Admin Profile Verification: PASSED")

        print("\n===================================")
        print("ALL ADMIN SECURITY TESTS PASSED!")
        print("===================================\n")

    finally:
        # REMOVE DEPENDENCY OVERRIDE
        app.dependency_overrides.clear()

        # CLOSE TEST DATABASE
        Base.metadata.drop_all(
            bind=test_engine
        )

        test_engine.dispose()


# RUN TESTS
if __name__ == "__main__":
    test_admin_security()