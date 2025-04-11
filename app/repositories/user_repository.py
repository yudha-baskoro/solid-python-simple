from sqlalchemy.orm import Session
from app.models.user_model import User
from app.utils.security import hash_password

class UserRepository:
    def get_user_by_email(self, db: Session, email: str):
        return db.query(User).filter(User.email == email).first()

    def create_user(self, db: Session, name: str, email: str, password: str):
        hashed_passwd = hash_password(password)
        
        user = User(
            name=name, 
            email=email, 
            password=hashed_passwd
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user
