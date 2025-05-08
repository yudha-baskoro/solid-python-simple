# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
import json

from app.core.database import get_db
from app.services.material_category_service import MaterialCategoryService
from app.schemas.material_category_schema import MaterialCategoryCreate, MaterialCategoryUpdate, MaterialCategoryResponse, MaterialCategoryListResponse, MaterialCategoryParentListResponse

router = APIRouter(
    prefix="/material-category",
    tags=["Material Category"]
)

# Export to CSV
@router.get("/export", response_class=StreamingResponse)
def export_material_category_csv(
    db: Session = Depends(get_db)
):
    service = MaterialCategoryService(db)
    return service.export_csv()


# Import from Excel
@router.post("/import")
def import_material_category(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    service = MaterialCategoryService(db)
    return service.import_excel(file)


# Download Excel Template
@router.get("/template/download", response_class=StreamingResponse)
def download_template():
    service = MaterialCategoryService(Depends(get_db))
    stream = service.generate_template_excel()
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=material_category_template.xlsx"}
    )


# Get List of Material Category Parent Options with Pagination & Sorting
@router.get("/parent-options", response_model=MaterialCategoryParentListResponse)
def get_material_properties(
    db: Session = Depends(get_db),
    exclude_id: Optional[int] = None,
    keyword: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = MaterialCategoryService(db)
    material_properties, total_count = service.find_parent_options(exclude_id, keyword, limit, skip, sorts)

    return MaterialCategoryListResponse(data=material_properties, totalCount=total_count)


# Get List of Material Categories with Pagination & Sorting
@router.get("/", response_model=MaterialCategoryListResponse)
def get_material_properties(
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = MaterialCategoryService(db)
    material_properties, total_count = service.find(keyword, limit, skip, sorts)

    return MaterialCategoryListResponse(data=material_properties, totalCount=total_count)


# Create Material Category
@router.post("/", response_model=MaterialCategoryResponse)
def create_material_category(
    data: MaterialCategoryCreate, 
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryService(db)
        return service.create(data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Update Material Category by ID
@router.put("/{material_category_id}", response_model=MaterialCategoryResponse)
def update_material_category(
    material_category_id: int,
    data: MaterialCategoryUpdate,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryService(db)
        return service.update(material_category_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Delete Material Category by ID
@router.delete("/{material_category_id}")
def delete_material_category(
    material_category_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryService(db)
        return service.delete(material_category_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Get Material Category by ID
@router.get("/{material_category_id}", response_model=MaterialCategoryResponse)
def get_material_category_by_id(
    material_category_id: int,
    db: Session = Depends(get_db)
):
    service = MaterialCategoryService(db)
    material_category = service.find_by_id(material_category_id)
    if not material_category:
        raise HTTPException(status_code=404, detail="Material Category not found")
    return material_category