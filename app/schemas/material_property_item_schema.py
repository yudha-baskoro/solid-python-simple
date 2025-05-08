# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MaterialPropertyItemBase(BaseModel):
    code: str
    description: str

class MaterialPropertyItemCreate(MaterialPropertyItemBase):
    pass

class MaterialPropertyItemUpdate(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None

class MaterialPropertyItemResponse(MaterialPropertyItemBase):
    id: int
    created_by_name: Optional[str]
    created_at: Optional[datetime]
    updated_by_name: Optional[str]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class MaterialPropertyItemListResponse(BaseModel):
    data: List[MaterialPropertyItemResponse]
    totalCount: int