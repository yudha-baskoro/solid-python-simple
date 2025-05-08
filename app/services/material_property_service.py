# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.material_property_model import MaterialPropertyFormat
from app.repositories.material_property_repository import MaterialPropertyRepository
from app.models.material_property_model import MaterialProperty
from app.schemas.material_property_schema import MaterialPropertyCreate, MaterialPropertyUpdate
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

class MaterialPropertyService:
    def __init__(self, db: Session):
        self.repository = MaterialPropertyRepository(db)

    def find(self, keyword: str = None, format: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialProperty]:
        return self.repository.find(keyword, format, limit, skip, sorts)
    
    def find_options(self, exclude_ids: Optional[List[int]] = None, keyword: str = None, format: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialProperty]:
        return self.repository.find_options(exclude_ids, keyword, format, limit, skip, sorts)
    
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
    
    def export_csv(self):
        material_properties = self.repository.find_all()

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
    
    def generate_template_excel(self) -> io.BytesIO:
        df = pd.DataFrame(columns=["code", "description", "format"])

        stream = io.BytesIO()
        with pd.ExcelWriter(stream, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name="Template")

        stream.seek(0)
        return stream
    
    def import_excel(self, file: UploadFile):
        try:
            contents = file.file.read()
            excel_buffer = BytesIO(contents)

            df = pd.read_excel(excel_buffer)

            if df.empty or df.dropna(how='all').empty:
                raise HTTPException(status_code=400, detail="Uploaded file is empty or contains only headers.")

            required_columns = {"code", "description", "format"}
            if not required_columns.issubset(df.columns):
                raise HTTPException(status_code=400, detail="The file must have 'code', 'description', and 'format' columns.")
            
            errors = []
            new_items = []
            seen_codes = set()
            seen_descriptions = set()

            existing_items = self.repository.find_all()
            existing_codes = {item.code.lower() for item in existing_items}
            existing_descriptions = {item.description.lower() for item in existing_items}

            for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
                code = str(row.get("code", "")).strip()
                desc = str(row.get("description", "")).strip()
                format = str(row.get("format", "")).strip()

                if not code or not desc or not format:
                    errors.append(f"Row {row_number}: 'code', 'description', and 'format' must not be empty.")
                    continue

                try:
                    format_enum = MaterialPropertyFormat(format)
                except ValueError:
                    allowed_values = [e.value for e in MaterialPropertyFormat]
                    errors.append(f"Row {row_number}: Invalid 'format' '{format}'. Allowed values are: {', '.join(allowed_values)}")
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

                new_items.append(MaterialProperty(
                    code=code,
                    description=desc,
                    format=format_enum.value
                ))

            if errors:
                raise HTTPException(status_code=400, detail=str(errors))
            
            self.repository.bulk_create(new_items)

            return {"message": f"{len(new_items)} items imported successfully."}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))