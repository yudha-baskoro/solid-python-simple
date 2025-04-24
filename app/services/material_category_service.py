# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_category_repository import MaterialCategoryRepository
from app.models.material_category_model import MaterialCategory
from app.schemas.material_category_schema import MaterialCategoryCreate, MaterialCategoryUpdate
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

class MaterialCategoryService:
    def __init__(self, db: Session):
        self.repository = MaterialCategoryRepository(db)

    def find(self, keyword: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[MaterialCategory]:
        return self.repository.find(keyword, limit, skip, sorts)
    
    def find_parent_options(
        self, 
        exclude_id: Optional[int] = None, 
        keyword: str = None, 
        limit: int = 20, 
        skip: int = 0, 
        sorts: List[Dict[str, str]] = None
    ) -> List[MaterialCategory]:
        max_level = None
        if exclude_id:
            current = self.repository.find_by_id(exclude_id)
            if current:
                max_level = current.level

        return self.repository.find_parent_options(exclude_id, keyword, limit, skip, sorts, max_level)
    
    def find_by_id(self, material_category_id: int) -> Optional[MaterialCategory]:
        return self.repository.find_by_id(material_category_id)
    
    def create(self, data: MaterialCategoryCreate) -> MaterialCategory:
        level = 1

        if data.parent_id:
            parent = self.repository.find_by_id(data.parent_id)
            if not parent:
                raise HTTPException(status_code=404, detail="Parent category not found")
            level = (parent.level or 1) + 1

        material_category_data = data.model_dump()
        material_category_data["level"] = level

        return self.repository.create(material_category_data)
    
    def update(self, material_category_id: int, data: MaterialCategoryUpdate) -> Optional[MaterialCategory]:
        existing = self.repository.find_by_id(material_category_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Material category not found")
        
        update_data = data.model_dump(exclude_unset=True)

        if "parent_id" in update_data:
            new_parent_id = update_data["parent_id"]
            if new_parent_id:
                if new_parent_id == material_category_id:
                    raise HTTPException(status_code=400, detail="Cannot set itself as parent")
                
                parent = self.repository.find_by_id(new_parent_id)
                if not parent:
                    raise HTTPException(status_code=404, detail="Parent category not found")
                
                update_data["level"] = (parent.level or 1) + 1
            else:
                update_data["level"] = 1

        return self.repository.update(material_category_id, update_data)
    
    def delete(self, material_category_id: int) -> bool:
        result = self.repository.delete(material_category_id)
        if not result:
            raise HTTPException(status_code=404, detail=f"Material Category ID's {material_category_id} not found.")
        return {"message": "Material Category has been deleted."}
    
    def export_csv(self):
        material_categories = self.repository.find_all()

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output, delimiter=';')
        writer.writerow(["ID", "Code", "Description", "Details", "Base Parent", "Parent"])

        for material_category in material_categories:
            writer.writerow([
                material_category.id, 
                material_category.code, 
                material_category.description, 
                material_category.details, 
                material_category.base_parent_id, 
                material_category.parent_id
            ])

        output.seek(0)
        return StreamingResponse(output, media_type="text/csv", headers={
            "Content-Disposition": "attachment; filename=material_categories.csv"
        })
    
    def generate_template_excel(self) -> io.BytesIO:
        df = pd.DataFrame(columns=["code", "description", "details", "parent"])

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

            required_columns = {"code", "description"}
            if not required_columns.issubset(df.columns):
                raise HTTPException(status_code=400, detail="The file must have 'code' and 'description' columns.")
            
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
                details = str(row.get("details", "")).strip()
                parent = int(row.get("parent", None))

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

                new_items.append(MaterialCategory(
                    code=code,
                    description=desc,
                    details=details,
                    parent_id=parent
                ))

            if errors:
                raise HTTPException(status_code=400, detail=str(errors))
            
            self.repository.bulk_create(new_items)

            return {"message": f"{len(new_items)} items imported successfully."}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))