# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy.orm import Session, joinedload
from app.models.material_category_item_model import MaterialCategoryItem
from app.models.material_property_model import MaterialProperty
from app.schemas.material_category_item_schema import MaterialCategoryItemCreate, MaterialCategoryItemUpdate
from sqlalchemy import asc, desc, or_
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from typing import List, Dict, Optional

class MaterialCategoryItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, material_category_id: int, keyword: Optional[str] = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None):
        query = self.db.query(MaterialCategoryItem).filter(MaterialCategoryItem.material_category_id == material_category_id)
        query = query.join(MaterialCategoryItem.material_property)
        query = query.options(
            joinedload(MaterialCategoryItem.material_property),
            joinedload(MaterialCategoryItem.created_by_user),
            joinedload(MaterialCategoryItem.updated_by_user),
        )
        
        if keyword:
            query = query.filter(
                or_(
                    MaterialProperty.code.ilike(f"%{keyword}%"),
                    MaterialProperty.description.ilike(f"%{keyword}%")
                )
            )
        
        order_by_clauses = []

        if sorts:
            for sort in sorts:
                column = getattr(MaterialCategoryItem, sort.get("colId"), None)
                if column is not None:
                    order_by_clauses.append(asc(column) if sort.get("sort", "asc").lower() == "asc" else desc(column))

        if not order_by_clauses:
            order_by_clauses.append(desc(MaterialCategoryItem.id))
        
        query = query.order_by(*order_by_clauses)
        
        total_count = query.count()
        data = query.offset(skip).limit(limit).all()
        
        return data, total_count
    
    def find_by_id(self, material_category_item_id: int) -> Optional[MaterialCategoryItem]:
        return self.db.query(MaterialCategoryItem).filter(MaterialCategoryItem.id == material_category_item_id).options(
            joinedload(MaterialCategoryItem.material_property),
            joinedload(MaterialCategoryItem.created_by_user),
            joinedload(MaterialCategoryItem.updated_by_user),
        ).first()
    
    def find_by_material_category_id(self, material_category_id: int):
        return self.db.query(MaterialCategoryItem).filter(MaterialCategoryItem.material_category_id == material_category_id).options(
            joinedload(MaterialCategoryItem.material_property),
            joinedload(MaterialCategoryItem.created_by_user),
            joinedload(MaterialCategoryItem.updated_by_user),
        ).all()
    
    def create(self, material_category_id: int, data: MaterialCategoryItemCreate) -> MaterialCategoryItem:
        try:
            item_data = data.model_dump(exclude_unset=True)
            item_data["material_category_id"] = material_category_id

            material_category_item = MaterialCategoryItem(**item_data)
            
            self.db.add(material_category_item)
            self.db.commit()
            self.db.refresh(material_category_item)
            
            return material_category_item
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

    def update(self, material_category_item_id: int, data: MaterialCategoryItemUpdate) -> Optional[MaterialCategoryItem]:
        try:
            material_category_item = self.db.query(MaterialCategoryItem).filter(MaterialCategoryItem.id == material_category_item_id).first()

            if not material_category_item:
                return None

            update_data = data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(material_category_item, field, value)
            
            self.db.commit()
            self.db.refresh(material_category_item)

            return material_category_item
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete(self, material_category_item_id: int) -> bool:
        try:
            material_category_item = self.find_by_id(material_category_item_id)
            if not material_category_item:
                return False
            
            self.db.delete(material_category_item)
            self.db.commit()
            
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))
        
    def bulk_create(self, items: List[MaterialCategoryItem]):
        try:
            self.db.add_all(items)
            self.db.commit()
        except SQLAlchemyError as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))