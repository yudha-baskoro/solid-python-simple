# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.material_category_repository import MaterialCategoryRepository
from app.models.material_category_model import MaterialCategory
from app.schemas.material_category_schema import MaterialCategoryCreate, MaterialCategoryUpdate
from app.services.material_category_item_service import MaterialCategoryItemService
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

class MaterialCategoryService:
    def __init__(self, db: Session):
        self.repository = MaterialCategoryRepository(db)
        self.item_service = MaterialCategoryItemService(db)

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
        create_data = data.model_dump(exclude_unset=True)

        parent_id = create_data.get("parent_id")
        if parent_id:
            parent = self.repository.find_by_id(parent_id)
            if not parent:
                raise HTTPException(status_code=404, detail="Parent category not found")
            create_data["level"] = (parent.level or 1) + 1
        else:
            create_data["level"] = 1

        items_data = create_data.pop("items", None)
        new_category = self.repository.create(create_data)

        if items_data:
            self.item_service.sync_items(new_category, items_data)
            self.repository.save(new_category)

        return new_category
    
    def update(self, material_category_id: int, data: MaterialCategoryUpdate) -> Optional[MaterialCategory]:
        existing = self.repository.find_by_id(material_category_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Material category not found")
        
        update_data = data.model_dump(exclude_unset=True)
        
        if "parent_id" in update_data and update_data["parent_id"] != existing.parent_id:
            self._validate_parent(material_category_id, update_data["parent_id"])
            parent = self.repository.find_by_id(update_data["parent_id"]) if update_data["parent_id"] else None
            update_data["level"] = (parent.level or 1) + 1 if parent else 1
        
        items_data = update_data.pop("items", None)

        updated = self.repository.update_fields(material_category_id, update_data)

        if items_data is not None:
            self.item_service.sync_items(updated, items_data)

        self.repository.save(updated)
        return updated
    
    def _validate_parent(self, category_id: int, new_parent_id: Optional[int]):
        if new_parent_id == category_id:
            raise HTTPException(status_code=400, detail="Cannot set itself as parent")
        children = self.repository.find_children(category_id)
        if children:
            raise HTTPException(status_code=400, detail="Cannot change the parent because it has a child")
        if new_parent_id:
            parent = self.repository.find_by_id(new_parent_id)
            if not parent:
                raise HTTPException(status_code=404, detail="Parent category not found")
    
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
        writer.writerow(["id", "code", "description", "details", "parent"])

        for material_category in material_categories:
            writer.writerow([
                material_category.id, 
                material_category.code, 
                material_category.description, 
                material_category.details, 
                material_category.parent.code if material_category.parent else ""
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
            existing_codes = {item.code.lower(): item.id for item in existing_items}
            existing_descriptions = {item.description.lower() for item in existing_items}

            temp_code_id_map = {}

            for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
                code = str(row.get("code", "")).strip()
                desc = str(row.get("description", "")).strip()
                details = str(row.get("details", "")).strip()
                parent_code = str(row.get("parent", "")).strip().lower()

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

                parent_id = None
                if parent_code:
                    parent_id = existing_codes.get(parent_code)
                    if not parent_id:
                        parent_id = temp_code_id_map.get(parent_code)
                    if not parent_id:
                        errors.append(f"Row {row_number}: Parent code '{parent_code}' not found in existing or new records.")

                item = MaterialCategory(
                    code=code,
                    description=desc,
                    details=details,
                    parent_id=parent_id
                )
                new_items.append(item)

                temp_code_id_map[code.lower()] = len(temp_code_id_map) + 100000

            if errors:
                raise HTTPException(status_code=400, detail=str(errors))
            
            self.repository.bulk_create(new_items)

            return {"message": f"{len(new_items)} items imported successfully."}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))