# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_property_repository import MaterialPropertyRepository
from app.models.material_property_model import MaterialProperty
from app.schemas.material_property_schema import MaterialPropertyCreate, MaterialPropertyUpdate
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
import csv
import io

class MaterialPropertyService:
    def __init__(self, db: Session):
        self.repository = MaterialPropertyRepository(db)

    def find(self, keyword: str = None, format: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialProperty]:
        return self.repository.find(keyword, format, limit, skip, sorts)
    
    def find_by_id(self, material_property_id: int) -> Optional[MaterialProperty]:
        return self.repository.find_by_id(material_property_id)
    
    def create(self, data: MaterialPropertyCreate) -> MaterialProperty:
        return self.repository.create(data)
    
    def update(self, material_property_id: int, data: MaterialPropertyUpdate) -> Optional[MaterialProperty]:
        return self.repository.update(material_property_id, data)
    
    def delete(self, material_property_id: int) -> bool:
        result = self.repository.delete(material_property_id)
        if not result:
            raise HTTPException(status_code=404, detail=f"Material Property ID's {material_property_id} not found.")
        return {"message": "Material Property has been deleted."}
    
    def export_csv(self, keyword: str = None, format: str = None):
        material_properties, _ = self.repository.find(keyword, format)

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output, delimiter=';')
        writer.writerow(["ID", "Code", "Description", "Format"])

        for material_property in material_properties:
            writer.writerow([material_property.id, material_property.code, material_property.description, material_property.format.name])

        output.seek(0)
        return StreamingResponse(output, media_type="text/csv", headers={
            "Content-Disposition": "attachment; filename=material_properties.csv"
        })