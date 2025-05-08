# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_category_item_repository import MaterialCategoryItemRepository
from app.models.material_category_item_model import MaterialCategoryItem
from app.models.material_category_model import MaterialCategory
from app.schemas.material_category_item_schema import MaterialCategoryItemCreate, MaterialCategoryItemUpdate
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

class MaterialCategoryItemService:
    def __init__(self, db: Session):
        self.repository = MaterialCategoryItemRepository(db)

    def find(self, material_category_id: int, keyword: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialCategoryItem]:
        return self.repository.find(material_category_id, keyword, limit, skip, sorts)
    
    def find_by_id(self, id: int) -> Optional[MaterialCategoryItem]:
        return self.repository.find_by_id(id)
    
    def sync_items(self, category: MaterialCategory, items_data: List[Dict[str, any]]):
        existing_items = {item.id: item for item in category.items}
        incoming_ids = set()

        for item_data in items_data:
            item_id = item_data.get("id")
            if item_id and item_id in existing_items:
                item = existing_items[item_id]
                for field, value in item_data.items():
                    if field != "id":
                        setattr(item, field, value)
                incoming_ids.add(item_id)
            else:
                item_data["material_category_id"] = category.id
                new_item = MaterialCategoryItem(**item_data)
                category.items.append(new_item)

        for existing_item in category.items[:]:
            if existing_item.id and existing_item.id not in incoming_ids:
                category.items.remove(existing_item)