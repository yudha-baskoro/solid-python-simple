# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy.orm import Session, joinedload
from app.models.uom_model import Uom, UomType
from app.schemas.uom_schema import UomCreate, UomUpdate
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from typing import List, Dict, Optional

class UomRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, keyword: Optional[str] = None, type: Optional[UomType] = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None):
        query = self.db.query(Uom).options(
            joinedload(Uom.created_by_user),
            joinedload(Uom.updated_by_user),
        )

        if keyword:
            query = query.filter(
                or_(
                    Uom.code.ilike(f"%{keyword}%"),
                    Uom.name.ilike(f"%{keyword}%")
                )
            )

        if type:
            query = query.filter(Uom.type == type)
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(Uom, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(Uom.id))

        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()

        return data, total_count
    
    def find_all(self):
        return self.db.query(Uom).options(
            joinedload(Uom.created_by_user),
            joinedload(Uom.updated_by_user),
        ).all()
    
    def find_by_id(self, uom_id: int) -> Optional[Uom]:
        return self.db.query(Uom).options(
            joinedload(Uom.created_by_user),
            joinedload(Uom.updated_by_user),
        ).filter(Uom.id == uom_id).first()
    
    def create(self, data: UomCreate) -> Uom:
        try:
            uom = Uom(**data.model_dump())
            
            self.db.add(uom)
            self.db.commit()
            self.db.refresh(uom)
            
            return uom
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def update(self, uom_id: int, data: UomUpdate) -> Optional[Uom]:
        try:
            uom = self.db.query(Uom).filter(Uom.id == uom_id).first()

            if not uom:
                return None

            update_data = data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(uom, field, value)
            
            self.db.commit()
            self.db.refresh(uom)

            return uom
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete(self, uom_id: int) -> bool:
        try:
            uom = self.find_by_id(uom_id)
            if not uom:
                return False
            
            self.db.delete(uom)
            self.db.commit()
            
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def bulk_create(self, items: List[Uom]):
        try:
            self.db.add_all(items)
            self.db.commit()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))