# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional

class UomBase(BaseModel):
    code: str
    name: str
    type: str

class UomCreate(UomBase):
    pass

class UomUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    type: Optional[str] = None

class UomResponse(UomBase):
    id: int
    created_by_name: Optional[str]
    created_at: Optional[datetime]
    updated_by_name: Optional[str]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class UomListResponse(BaseModel):
    data: List[UomResponse]
    totalCount: int