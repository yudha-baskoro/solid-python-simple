# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MaterialPropertyBase(BaseModel):
    code: str
    description: str
    format: str

class MaterialPropertyCreate(MaterialPropertyBase):
    pass

class MaterialPropertyUpdate(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    format: Optional[str] = None

class MaterialPropertyResponse(MaterialPropertyBase):
    id: int
    created_by_name: Optional[str]
    created_at: Optional[datetime]
    updated_by_name: Optional[str]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class MaterialPropertyListResponse(BaseModel):
    data: List[MaterialPropertyResponse]
    totalCount: int