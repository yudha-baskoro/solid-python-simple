# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
import json

from app.core.database import get_db
from app.services.material_property_item_service import MaterialPropertyItemService
from app.schemas.material_property_item_schema import MaterialPropertyItemCreate, MaterialPropertyItemResponse, MaterialPropertyItemListResponse

router = APIRouter(
    prefix="/material-property-item",
    tags=["Material Property Item"]
)

# Export to CSV
@router.get("/export/{material_property_id}", response_class=StreamingResponse)
def export_material_property_item_csv(
    material_property_id: int,
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
):
    service = MaterialPropertyItemService(db)
    return service.export_csv(material_property_id, keyword)


# Get List of Material Property Items with Pagination & Sorting
@router.get("/find/{material_property_id}", response_model=MaterialPropertyItemListResponse)
def get_material_property_items(
    material_property_id: int,
    db: Session = Depends(get_db),
    keyword: Optional[str] = None,
    limit: int = 20,
    skip: int = 0,
    sorts: Optional[str] = None
):
    if sorts:
        sorts = json.loads(sorts)

    service = MaterialPropertyItemService(db)
    material_property_items, total_count = service.find(material_property_id, keyword, limit, skip, sorts)

    return MaterialPropertyItemListResponse(data=material_property_items, totalCount=total_count)


# Create Material Property Item
@router.post("/{material_property_id}", response_model=MaterialPropertyItemResponse)
def create_material_property_item(
    material_property_id: int,
    data: MaterialPropertyItemCreate, 
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyItemService(db)
        return service.create(material_property_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Update Material Property Item by ID
@router.put("/{material_property_item_id}", response_model=MaterialPropertyItemResponse)
def update_material_property_item(
    material_property_item_id: int,
    data: MaterialPropertyItemCreate,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyItemService(db)
        return service.update(material_property_item_id, data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Delete Material Property by ID
@router.delete("/{material_property_item_id}")
def delete_material_property_item(
    material_property_item_id: int,
    db: Session = Depends(get_db)
):
    try:
        service = MaterialPropertyItemService(db)
        return service.delete(material_property_item_id)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# Get Material Property Item by ID
@router.get("/{material_property_item_id}", response_model=MaterialPropertyItemResponse)
def get_material_property_item_by_id(
    material_property_item_id: int,
    db: Session = Depends(get_db)
):
    service = MaterialPropertyItemService(db)
    material_property_item = service.find_by_id(material_property_item_id)
    if not material_property_item:
        raise HTTPException(status_code=404, detail="Material Property Item not found")
    return material_property_item