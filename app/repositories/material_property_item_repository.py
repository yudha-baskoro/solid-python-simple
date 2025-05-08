# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy.orm import Session, joinedload
from app.models.material_property_item_model import MaterialPropertyItem
from app.schemas.material_property_item_schema import MaterialPropertyItemCreate, MaterialPropertyItemUpdate
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from typing import List, Dict, Optional

class MaterialPropertyItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, material_property_id: int, keyword: Optional[str] = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None):
        query = self.db.query(MaterialPropertyItem).filter(MaterialPropertyItem.material_property_id == material_property_id).options(
            joinedload(MaterialPropertyItem.created_by_user),
            joinedload(MaterialPropertyItem.updated_by_user),
        )
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialPropertyItem.code.ilike(f"%{keyword}%"),
                    MaterialPropertyItem.description.ilike(f"%{keyword}%")
                )
            )
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialPropertyItem, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialPropertyItem.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_by_id(self, material_property_item_id: int) -> Optional[MaterialPropertyItem]:
        return self.db.query(MaterialPropertyItem).filter(MaterialPropertyItem.id == material_property_item_id).options(
            joinedload(MaterialPropertyItem.created_by_user),
            joinedload(MaterialPropertyItem.updated_by_user),
        ).first()
    
    def find_by_material_property_id(self, material_property_id: int):
        return self.db.query(MaterialPropertyItem).filter(
            MaterialPropertyItem.material_property_id == material_property_id
        ).options(
            joinedload(MaterialPropertyItem.created_by_user),
            joinedload(MaterialPropertyItem.updated_by_user),
        ).all()
    
    def create(self, material_property_id: int, data: MaterialPropertyItemCreate) -> MaterialPropertyItem:
        try:
            item_data = data.model_dump(exclude_unset=True)
            item_data["material_property_id"] = material_property_id

            material_property_item = MaterialPropertyItem(**item_data)
            
            self.db.add(material_property_item)
            self.db.commit()
            self.db.refresh(material_property_item)
            
            return material_property_item
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    def update(self, material_property_item_id: int, data: MaterialPropertyItemUpdate) -> Optional[MaterialPropertyItem]:
        try:
            material_property_item = self.db.query(MaterialPropertyItem).filter(MaterialPropertyItem.id == material_property_item_id).first()

            if not material_property_item:
                return None

            update_data = data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(material_property_item, field, value)
            
            self.db.commit()
            self.db.refresh(material_property_item)

            return material_property_item
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete(self, material_property_item_id: int) -> bool:
        try:
            material_property_item = self.find_by_id(material_property_item_id)
            if not material_property_item:
                return False
            
            self.db.delete(material_property_item)
            self.db.commit()
            
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def bulk_create(self, items: List[MaterialPropertyItem]):
        try:
            self.db.add_all(items)
            self.db.commit()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))