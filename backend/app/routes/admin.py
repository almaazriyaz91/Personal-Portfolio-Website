from  fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud, schemas
from app.auth import (
    verify_password,
    create_access_token
)
from app.dependencies import get_current_admin

# ROUTER CONFIGURATION
router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Authentication"]
)

# ADMIN LOGIN
@router.post(
    "/login",
    response_model=schemas.TokenResponse
)
def admin_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # Find Admin
    admin = crud.get_admin_by_username(
        db,
        form_data.username
    )

    # Verify Credentials
    if (
        admin is None
        or not verify_password(
            form_data.password,
            admin.password_hash
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
            headers={
                "WWW-Authenticate" : "Bearer"
            }
        )

    # CHECK ADMIN ACCOUNT STATUS
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive."
        )

    # Generate JWT
    access_token = create_access_token(
        data={
            "sub" : admin.username
        }
    )

    return {
        "access_token" : access_token,
        "token_type" : "bearer"
    }

# GET CURRENT ADMIN
@router.get(
    "/me",
    response_model=schemas.AdminResponse
)
def get_admin_profile(
    current_admin = Depends(get_current_admin)
):
    return current_admin