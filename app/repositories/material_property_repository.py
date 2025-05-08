# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy.orm import Session, joinedload
from app.models.material_property_model import MaterialProperty, MaterialPropertyFormat
from app.schemas.material_property_schema import MaterialPropertyCreate, MaterialPropertyUpdate
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from typing import List, Dict, Optional

class MaterialPropertyRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, keyword: Optional[str] = None, format: Optional[MaterialPropertyFormat] = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None):
        query = self.db.query(MaterialProperty).options(
            joinedload(MaterialProperty.created_by_user),
            joinedload(MaterialProperty.updated_by_user),
        )
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialProperty.code.ilike(f"%{keyword}%"),
                    MaterialProperty.description.ilike(f"%{keyword}%")
                )
            )

        if format:
            query = query.filter(MaterialProperty.format == format)
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialProperty, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialProperty.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_options(
            self, 
            exclude_ids: Optional[List[int]] = None,
            keyword: Optional[str] = None, 
            format: Optional[MaterialPropertyFormat] = None,
            limit: int = 20, 
            skip: int = 0, 
            sorts: List[Dict[str, str]] = None
    ):
        query = self.db.query(MaterialProperty)

        if exclude_ids:
            query = query.filter(~MaterialProperty.id.in_(exclude_ids))
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialProperty.code.ilike(f"%{keyword}%"),
                    MaterialProperty.description.ilike(f"%{keyword}%")
                )
            )

        if format:
            query = query.filter(MaterialProperty.format == format)
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialProperty, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialProperty.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_all(self):
        return self.db.query(MaterialProperty).options(
            joinedload(MaterialProperty.created_by_user),
            joinedload(MaterialProperty.updated_by_user),
        ).all()
    
    def find_by_id(self, material_property_id: int) -> Optional[MaterialProperty]:
        return self.db.query(MaterialProperty).options(
            joinedload(MaterialProperty.created_by_user),
            joinedload(MaterialProperty.updated_by_user),
        ).filter(MaterialProperty.id == material_property_id).first()
    
    def create(self, data: MaterialPropertyCreate) -> MaterialProperty:
        try:
            material_property = MaterialProperty(**data.model_dump())
            
            self.db.add(material_property)
            self.db.commit()
            self.db.refresh(material_property)
            
            return material_property
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def update(self, material_property_id: int, data: MaterialPropertyUpdate) -> Optional[MaterialProperty]:
        try:
            material_property = self.db.query(MaterialProperty).filter(MaterialProperty.id == material_property_id).first()

            if not material_property:
                return None

            update_data = data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(material_property, field, value)
            
            self.db.commit()
            self.db.refresh(material_property)

            return material_property
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete(self, material_property_id: int) -> bool:
        try:
            material_property = self.find_by_id(material_property_id)
            if not material_property:
                return False
            
            self.db.delete(material_property)
            self.db.commit()
            
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def bulk_create(self, items: List[MaterialProperty]):
        try:
            self.db.add_all(items)
            self.db.commit()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))