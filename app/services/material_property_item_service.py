# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_property_item_repository import MaterialPropertyItemRepository
from app.models.material_property_item_model import MaterialPropertyItem
from app.schemas.material_property_item_schema import MaterialPropertyItemCreate, MaterialPropertyItemUpdate
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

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
    
    def export_csv(self, material_property_id: int):
        material_property_items = self.repository.find_by_material_property_id(material_property_id)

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
    

    def generate_template_excel(self) -> io.BytesIO:
        df = pd.DataFrame(columns=["code", "description"])

        stream = io.BytesIO()
        with pd.ExcelWriter(stream, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="Template")

        stream.seek(0)
        return stream
    
    
    def import_excel(self, material_property_id: int, file: UploadFile):
        try:
            contents = file.file.read()
            excel_buffer = BytesIO(contents)

            df = pd.read_excel(excel_buffer)

            if df.empty or df.dropna(how='all').empty:
                raise HTTPException(status_code=400, detail="Uploaded file is empty or contains only headers.")

            required_columns = {"code", "description"}
            if not required_columns.issubset(df.columns):
                raise HTTPException(status_code=400, detail="The file must have 'code' and 'description' columns.")
            
            errors = []
            new_items = []
            seen_codes = set()
            seen_descriptions = set()

            existing_items = self.repository.find_by_material_property_id(material_property_id)
            existing_codes = {item.code.lower() for item in existing_items}
            existing_descriptions = {item.description.lower() for item in existing_items}

            for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
                code = str(row.get("code", "")).strip()
                desc = str(row.get("description", "")).strip()

                if not code or not desc:
                    errors.append(f"Row {row_number}: 'code' and 'description' must not be empty.")
                    continue

                if code.lower() in seen_codes:
                    errors.append(f"Row {row_number}: Duplicate 'code' '{code}' found within the file.")
                if desc.lower() in seen_descriptions:
                    errors.append(f"Row {row_number}: Duplicate 'description' '{desc}' found within the file.")

                if code.lower() in existing_codes:
                    errors.append(f"Row {row_number}: 'code' '{code}' already exists in database.")
                if desc.lower() in existing_descriptions:
                    errors.append(f"Row {row_number}: 'description' '{desc}' already exists in database.")

                seen_codes.add(code.lower())
                seen_descriptions.add(desc.lower())

                new_items.append(MaterialPropertyItem(
                    material_property_id=material_property_id,
                    code=code,
                    description=desc
                ))

            if errors:
                raise HTTPException(status_code=400, detail=str(errors))
            
            self.repository.bulk_create(new_items)

            return {"message": f"{len(new_items)} items imported successfully."}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))