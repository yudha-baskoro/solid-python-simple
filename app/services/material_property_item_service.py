# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_property_item_repository import MaterialPropertyItemRepository
from app.models.material_property_item_model import MaterialPropertyItem
from app.schemas.material_property_item_schema import MaterialPropertyItemCreate, MaterialPropertyItemUpdate
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
import csv
import io

class MaterialPropertyItemService:
    def __init__(self, db: Session):
        self.repository = MaterialPropertyItemRepository(db)

    def find(self, material_property_id: int, keyword: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialPropertyItem]:
        return self.repository.find(material_property_id, keyword, limit, skip, sorts)
    
    def find_by_id(self, material_property_item_id: int) -> Optional[MaterialPropertyItem]:
        return self.repository.find_by_id(material_property_item_id)
    
    def create(self, material_property_id: int, data: MaterialPropertyItemCreate) -> MaterialPropertyItem:
        return self.repository.create(material_property_id, data)
    
    def update(self, material_property_item_id: int, data: MaterialPropertyItemUpdate) -> Optional[MaterialPropertyItem]:
        return self.repository.update(material_property_item_id, data)
    
    def delete(self, material_property_item_id: int) -> bool:
        result = self.repository.delete(material_property_item_id)
        if not result:
            raise HTTPException(status_code=404, detail=f"Material Property Item ID's {material_property_item_id} not found.")
        return {"message": "Material Property Item has been deleted."}
    
    def export_csv(self, material_property_id: int, keyword: str = None):
        material_property_items, _ = self.repository.find(material_property_id, keyword)

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output, delimiter=';')
        writer.writerow(["ID", "Property ID", "Code", "Description"])

        for material_property_item in material_property_items:
            writer.writerow([material_property_item.id, material_property_item.material_property_id, material_property_item.code, material_property_item.description])

        output.seek(0)
        return StreamingResponse(output, media_type="text/csv", headers={
            "Content-Disposition": "attachment; filename=material_property_items.csv"
        })