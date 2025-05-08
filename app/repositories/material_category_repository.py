# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy.orm import Session, joinedload
from app.models.material_category_model import MaterialCategory
from app.models.material_category_item_model import MaterialCategoryItem
from app.schemas.material_category_schema import MaterialCategoryCreate, MaterialCategoryUpdate
from app.schemas.material_category_item_schema import MaterialCategoryItemCreate
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from typing import List, Dict, Optional, Any

class MaterialCategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, keyword: Optional[str] = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None):
        query = self.db.query(MaterialCategory).options(
            joinedload(MaterialCategory.parent),
            joinedload(MaterialCategory.created_by_user),
            joinedload(MaterialCategory.updated_by_user)
        )
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialCategory.code.ilike(f"%{keyword}%"),
                    MaterialCategory.description.ilike(f"%{keyword}%")
                )
            )
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialCategory, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialCategory.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_parent_options(
        self, 
        exclude_id: Optional[int] = None, 
        keyword: Optional[str] = None, 
        limit: int = 20, 
        skip: int = 0, 
        sorts: List[Dict[str, str]] = None,
        max_level: Optional[int] = None
    ):
        query = self.db.query(MaterialCategory)

        if exclude_id:
            query = query.filter(MaterialCategory.id != exclude_id)

        if max_level is not None:
            query = query.filter(MaterialCategory.level <= max_level)
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialCategory.code.ilike(f"%{keyword}%"),
                    MaterialCategory.description.ilike(f"%{keyword}%")
                )
            )
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialCategory, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialCategory.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_all(self):
        return self.db.query(MaterialCategory).options(
            joinedload(MaterialCategory.parent),
            joinedload(MaterialCategory.created_by_user),
            joinedload(MaterialCategory.updated_by_user)
        ).all()
    
    def find_by_id(self, id: int) -> Optional[MaterialCategory]:
        return self.db.query(MaterialCategory).options(
            joinedload(MaterialCategory.parent),
            joinedload(MaterialCategory.created_by_user),
            joinedload(MaterialCategory.updated_by_user)
        ).filter(MaterialCategory.id == id).first()
    
    def find_children(self, parent_id: int) -> List[MaterialCategory]:
        return self.db.query(MaterialCategory).filter(MaterialCategory.parent_id == parent_id).all()
    
    def create(self, data: Dict[str, Any]) -> MaterialCategory:
        obj = MaterialCategory(**data)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
        
    def find_children(self, parent_id: int) -> list:
        return self.db.query(MaterialCategory).filter(MaterialCategory.parent_id == parent_id).all()
        
    def update_fields(self, id: int, data: Dict[str, Any]) -> Optional[MaterialCategory]:
        obj = self.find_by_id(id)
        if not obj:
            return None
        for field, value in data.items():
            setattr(obj, field, value)
        return obj
        
    def save(self, obj: MaterialCategory):
        try:
            self.db.commit()
            self.db.refresh(obj)
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete(self, material_category_id: int) -> bool:
        try:
            material_category = self.find_by_id(material_category_id)
            if not material_category:
                return False
            
            self.db.delete(material_category)
            self.db.commit()
            
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def bulk_create(self, items: List[MaterialCategory]):
        try:
            self.db.add_all(items)
            self.db.commit()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))