from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from backend.config import SECRET_KEY, ALGORITHM
from backend.database import get_db
from backend.models.user import User
from backend.schemas.user import TokenData
from backend.utils.enums import UserRole

# Configured OAuth2PasswordBearer scheme to extract standard Authorization Bearer header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Decodes the JWT token and fetches the current authenticated user context."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        role: str = payload.get("role")
        if user_id is None:
            raise credentials_exception
        token_data = TokenData(user_id=int(user_id), role=UserRole(role) if role else None)
    except (JWTError, ValueError):
        raise credentials_exception
        
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Guards route access to make sure the user profile is active."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="User account is deactivated. Please contact support."
        )
    return current_user

class RoleChecker:
    """Enforces role boundaries dynamically as a route dependency guard."""
    def __init__(self, allowed_roles: list[UserRole]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Role '{current_user.role.value}' does not have access."
            )
        return current_user

# Predefined reusable role guard interfaces
require_citizen = RoleChecker([UserRole.CITIZEN])
require_staff = RoleChecker([UserRole.STAFF])
require_admin = RoleChecker([UserRole.ADMIN])
require_staff_or_admin = RoleChecker([UserRole.STAFF, UserRole.ADMIN])
