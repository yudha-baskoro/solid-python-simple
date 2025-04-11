# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.repositories.uom_repository import UomRepository
from app.models.uom_model import Uom
from app.schemas.uom_schema import UomCreate, UomUpdate
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
import csv
import io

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
    
    def export_csv(self, keyword: str = None, type: str = None):
        uoms, _ = self.repository.find(keyword, type)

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