from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def get_users(self, db: Session):
        return self.repo.get_users(db)

    def create_user(self, db: Session, name: str, email: str, password: str):
        return self.repo.create_user(db, name, email, password)
