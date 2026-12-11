from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app import crud
from app.auth import decode_access_token

# OAUTH2 CONFIGURATION
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/admin/login"
)

# GET CURRENT ADMIN
def get_current_admin(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
):
    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    # Decode JWT Token
    username = decode_access_token(token)

    if username is None:
        raise unauthorized_exception

    # Find Admin In Database
    admin = crud.get_admin_by_username(
        db,
        username
    )

    if admin is None:
        raise unauthorized_exception

    # Check Admin Status
    if not admin.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive."
        )

    return admin