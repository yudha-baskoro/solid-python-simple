# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.user_service import UserService
from app.repositories.user_repository import UserRepository
from app.dependencies.auth import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/")
def get_users(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    service = UserService(UserRepository())
    return service.get_users(db)

@router.post("/")
def create_user(name: str, email: str, password: str, db: Session = Depends(get_db)):
    service = UserService(UserRepository())
    return service.create_user(db, name, email, password)
