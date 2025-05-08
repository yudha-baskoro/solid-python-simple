# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
import json

from app.core.database import get_db
from app.services.material_category_item_service import MaterialCategoryItemService
from app.schemas.material_category_item_schema import MaterialCategoryItemCreate, MaterialCategoryItemResponse, MaterialCategoryItemListResponse

router = APIRouter(
    prefix="/material-category-item",
    tags=["Material Category Item"]
)

# Export to CSV
@router.get("/export/{material_category_id}", response_class=StreamingResponse)
def export_material_category_item(
    material_category_id: int,
    db: Session = Depends(get_db)
):
    service = MaterialCategoryItemService(db)
    return service.export_csv(material_category_id)


# Import from Excel
@router.post("/import/{material_category_id}")
def import_material_category_item(
    material_category_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    service = MaterialCategoryItemService(db)
    return service.import_excel(material_category_id, file)


# Download Excel Template
@router.get("/template/download", response_class=StreamingResponse)
def download_template():
    service = MaterialCategoryItemService(Depends(get_db))
    stream = service.generate_template_excel()
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=material_category_item_template.xlsx"}
    )


# Get List of Material Category Items with Pagination & Sorting
@router.get("/find/{material_category_id}", response_model=MaterialCategoryItemListResponse)
def get_material_category_items(
    material_category_id: int,
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = MaterialCategoryItemService(db)
    material_category_items, total_count = service.find(material_category_id, keyword, limit, skip, sorts)

    return MaterialCategoryItemListResponse(data=material_category_items, totalCount=total_count)


# Create Material Category Item
@router.post("/{material_category_id}", response_model=MaterialCategoryItemResponse)
def create_material_category_item(
    material_category_id: int,
    data: MaterialCategoryItemCreate, 
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryItemService(db)
        return service.create(material_category_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Update Material Category Item by ID
@router.put("/{material_category_item_id}", response_model=MaterialCategoryItemResponse)
def update_material_category_item(
    material_category_item_id: int,
    data: MaterialCategoryItemCreate,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryItemService(db)
        return service.update(material_category_item_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Delete Material Category by ID
@router.delete("/{material_category_item_id}")
def delete_material_category_item(
    material_category_item_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialCategoryItemService(db)
        return service.delete(material_category_item_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Get Material Category Item by ID
@router.get("/{material_category_item_id}", response_model=MaterialCategoryItemResponse)
def get_material_category_item_by_id(
    material_category_item_id: int,
    db: Session = Depends(get_db)
):
    service = MaterialCategoryItemService(db)
    material_category_item = service.find_by_id(material_category_item_id)
    if not material_category_item:
        raise HTTPException(status_code=404, detail="Material Category Item not found")
    return material_category_item