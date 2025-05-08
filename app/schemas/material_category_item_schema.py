# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.material_property_schema import MaterialPropertyOptionResponse

class MaterialCategoryItemBase(BaseModel):
    material_property_id: int
    parent: bool
    required: bool
    sequence: int

class MaterialCategoryItemCreate(MaterialCategoryItemBase):
    pass

class MaterialCategoryItemUpdate(BaseModel):
    id: Optional[int] = None
    material_property_id: int
    parent: Optional[bool] = None
    required: Optional[bool] = None
    sequence: Optional[int] = None

class MaterialCategoryItemResponse(MaterialCategoryItemBase):
    id: int
    material_property: Optional[MaterialPropertyOptionResponse]
    created_by_name: Optional[str]
    created_at: Optional[datetime]
    updated_by_name: Optional[str]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class MaterialCategoryItemListResponse(BaseModel):
    data: List[MaterialCategoryItemResponse]
    totalCount: int