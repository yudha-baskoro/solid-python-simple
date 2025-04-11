from sqlalchemy import Column, Integer, String, Index
from sqlalchemy.dialects.postgresql import CITEXT
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(CITEXT, unique=True, nullable=False)
    email = Column(CITEXT, unique=True, nullable=False)
    password = Column(String)

    __table_args__ = (
        Index('idx_users_name', 'name'),
        Index('idx_users_email', 'email')
    )
