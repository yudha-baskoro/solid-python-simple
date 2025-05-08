# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import APIRouter, Depends, File, Query, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.core.database import get_db
from app.services.uom_service import UomService
from app.schemas.uom_schema import UomCreate, UomResponse, UomListResponse

router = APIRouter(
    prefix="/uom",
    tags=["UoM"]
)

# Export to CSV
@router.get("/export", response_class=StreamingResponse)
def export_uom_csv(
    db: Session = Depends(get_db)
):
    service = UomService(db)
    return service.export_csv()


# Import from Excel
@router.post("/import")
def import_uom(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    service = UomService(db)
    return service.import_excel(file)

# Download Excel Template
@router.get("/template/download", response_class=StreamingResponse)
def download_template():
    service = UomService(Depends(get_db))
    stream = service.generate_template_excel()
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=uom_template.xlsx"}
    )


# Get List of UoMs with Pagination & Sorting
@router.get("/", response_model=UomListResponse)
def get_uoms(
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
    type: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = UomService(db)
    uoms, total_count = service.find(keyword, type, limit, skip, sorts)

    return UomListResponse(data=uoms, totalCount=total_count)


# Create UoM
@router.post("/", response_model=UomResponse)
def create_uom(
    data: UomCreate, 
    db: Session = Depends(get_db)
):
    try:
        service = UomService(db)
        return service.create(data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Update UoM by ID
@router.put("/{uom_id}", response_model=UomResponse)
def update_uom(
    uom_id: int,
    data: UomCreate,
    db: Session = Depends(get_db)
):
    try:
        service = UomService(db)
        return service.update(uom_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Delete UoM by ID
@router.delete("/{uom_id}")
def delete_uom(
    uom_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = UomService(db)
        return service.delete(uom_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
# Get UoM by ID
@router.get("/{uom_id}", response_model=UomResponse)
def get_uom_by_id(
    uom_id: int,
    db: Session = Depends(get_db)
):
    service = UomService(db)
    uom = service.find_by_id(uom_id)
    if not uom:
        raise HTTPException(status_code=404, detail="UoM not found")
    return uom