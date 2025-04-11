from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.utils.security import verify_password
from app.utils.jwt_handler import create_access_token

class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def authenticate_user(self, db: Session, email: str, password: str):
        user = self.user_repo.get_user_by_email(db, email)
        if not user or not verify_password(password, user.password):
            return None
        return create_access_token({"sub": user.email})
