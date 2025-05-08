# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.material_category_item_schema import MaterialCategoryItemCreate, MaterialCategoryItemUpdate

class MaterialCategoryBase(BaseModel):
    code: str
    description: str
    details: Optional[str] = None
    parent_id: Optional[int] = None

class MaterialCategoryCreate(MaterialCategoryBase):
    items: Optional[List[MaterialCategoryItemCreate]] = None

class MaterialCategoryUpdate(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    details: Optional[str] = None
    parent_id: Optional[int] = None
    items: Optional[List[MaterialCategoryItemUpdate]] = None

class MaterialCategoryParentResponse(BaseModel):
    id: int
    code: str
    description: str

    class Config:
        from_attributes = True

class MaterialCategoryResponse(MaterialCategoryBase):
    id: int
    parent: Optional[MaterialCategoryParentResponse]
    created_by_name: Optional[str]
    created_at: Optional[datetime]
    updated_by_name: Optional[str]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class MaterialCategoryListResponse(BaseModel):
    data: List[MaterialCategoryResponse]
    totalCount: int

class MaterialCategoryParentListResponse(BaseModel):
    data: List[MaterialCategoryParentResponse]
    totalCount: int