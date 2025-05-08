# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
import json

from app.core.database import get_db
from app.services.material_property_service import MaterialPropertyService
from app.schemas.material_property_schema import MaterialPropertyCreate, MaterialPropertyResponse, MaterialPropertyListResponse, MaterialPropertyOptionListResponse

router = APIRouter(
    prefix="/material-property",
    tags=["Material Property"]
)

# Export to CSV
@router.get("/export", response_class=StreamingResponse)
def export_material_property_csv(
    db: Session = Depends(get_db)
):
    service = MaterialPropertyService(db)
    return service.export_csv()


# Import from Excel
@router.post("/import")
def import_material_property(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    service = MaterialPropertyService(db)
    return service.import_excel(file)


# Download Excel Template
@router.get("/template/download", response_class=StreamingResponse)
def download_template():
    service = MaterialPropertyService(Depends(get_db))
    stream = service.generate_template_excel()
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=material_property_template.xlsx"}
    )

# Get List of Material Property options with Pagination & Sorting
@router.get("/options", response_model=MaterialPropertyOptionListResponse)
def get_material_properties(
    db: Session = Depends(get_db),
    exclude_ids: Optional[List[int]] = Query(None),
    keyword: Optional[str] = None,
    format: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)
    
    service = MaterialPropertyService(db)
    material_properties, total_count = service.find_options(exclude_ids, keyword, format, limit, skip, sorts)

    return MaterialPropertyListResponse(data=material_properties, totalCount=total_count)

# Get List of Material Properties with Pagination & Sorting
@router.get("/", response_model=MaterialPropertyListResponse)
def get_material_properties(
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
    format: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = MaterialPropertyService(db)
    material_properties, total_count = service.find(keyword, format, limit, skip, sorts)

    return MaterialPropertyListResponse(data=material_properties, totalCount=total_count)


# Create Material Property
@router.post("/", response_model=MaterialPropertyResponse)
def create_material_property(
    data: MaterialPropertyCreate, 
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyService(db)
        return service.create(data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Update Material Property by ID
@router.put("/{material_property_id}", response_model=MaterialPropertyResponse)
def update_material_property(
    material_property_id: int,
    data: MaterialPropertyCreate,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyService(db)
        return service.update(material_property_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Delete Material Property by ID
@router.delete("/{material_property_id}")
def delete_material_property(
    material_property_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyService(db)
        return service.delete(material_property_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Get Material Property by ID
@router.get("/{material_property_id}", response_model=MaterialPropertyResponse)
def get_material_property_by_id(
    material_property_id: int,
    db: Session = Depends(get_db)
):
    service = MaterialPropertyService(db)
    material_property = service.find_by_id(material_property_id)
    if not material_property:
        raise HTTPException(status_code=404, detail="Material Property not found")
    return material_property