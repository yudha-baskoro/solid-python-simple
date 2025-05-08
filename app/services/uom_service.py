# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.uom_repository import UomRepository
from app.models.uom_model import Uom, UomType
from app.schemas.uom_schema import UomCreate, UomUpdate
from fastapi import HTTPException, UploadFile
from fastapi.responses import StreamingResponse
import csv
import io
import pandas as pd
from io import BytesIO

class UomService:
    def __init__(self, db: Session):
        self.repository = UomRepository(db)

    def find(self, keyword: str = None, type: str = None, limit: int = 20, skip: int = 0, sorts: List[Dict[str, str]] = None) -> List[Uom]:
        return self.repository.find(keyword, type, limit, skip, sorts)
    
    def find_by_id(self, uom_id: int) -> Optional[Uom]:
        return self.repository.find_by_id(uom_id)
    
    def create(self, data: UomCreate) -> Uom:
        return self.repository.create(data)
    
    def update(self, uom_id: int, data: UomUpdate) -> Optional[Uom]:
        return self.repository.update(uom_id, data)
    
    def delete(self, uom_id: int) -> bool:
        result = self.repository.delete(uom_id)
        if not result:
            raise HTTPException(status_code=404, detail=f"UoM ID's {uom_id} not found.")
        return {"message": "UoM has been deleted."}
    
    def export_csv(self):
        uoms = self.repository.find_all()

        output = io.StringIO()
        output.write('\ufeff')
        writer = csv.writer(output, delimiter=';')
        writer.writerow(["ID", "Code", "Name", "Type"])

        for uom in uoms:
            writer.writerow([uom.id, uom.code, uom.name, uom.type.name])

        output.seek(0)
        return StreamingResponse(output, media_type="text/csv", headers={
            "Content-Disposition": "attachment; filename=uoms.csv"
        })
    
    def generate_template_excel(self) -> io.BytesIO:
        df = pd.DataFrame(columns=["code", "name", "type"])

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

            required_columns = {"code", "name", "type"}
            if not required_columns.issubset(df.columns):
                raise HTTPException(status_code=400, detail="The file must have 'code', 'name', and 'type' columns.")
            
            errors = []
            new_items = []
            seen_codes = set()
            seen_names = set()

            existing_items = self.repository.find_all()
            existing_codes = {item.code.lower() for item in existing_items}
            existing_names = {item.name.lower() for item in existing_items}

            for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
                code = str(row.get("code", "")).strip()
                name = str(row.get("name", "")).strip()
                type = str(row.get("type", "")).strip()

                if not code or not name or not type:
                    errors.append(f"Row {row_number}: 'code', 'name', and 'type' must not be empty.")
                    continue

                try:
                    type_enum = UomType(type)
                except ValueError:
                    allowed_values = [e.value for e in UomType]
                    errors.append(f"Row {row_number}: Invalid 'format' '{type}'. Allowed values are: {', '.join(allowed_values)}")
                    continue

                if code.lower() in seen_codes:
                    errors.append(f"Row {row_number}: Duplicate 'code' '{code}' found within the file.")
                if name.lower() in seen_names:
                    errors.append(f"Row {row_number}: Duplicate 'name' '{name}' found within the file.")

                if code.lower() in existing_codes:
                    errors.append(f"Row {row_number}: 'code' '{code}' already exists in database.")
                if name.lower() in existing_names:
                    errors.append(f"Row {row_number}: 'name' '{name}' already exists in database.")

                seen_codes.add(code.lower())
                seen_names.add(name.lower())

                new_items.append(Uom(
                    code=code,
                    name=name,
                    type=type_enum.value
                ))

            if errors:
                raise HTTPException(status_code=400, detail=str(errors))
            
            self.repository.bulk_create(new_items)

            return {"message": f"{len(new_items)} items imported successfully."}
        
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))