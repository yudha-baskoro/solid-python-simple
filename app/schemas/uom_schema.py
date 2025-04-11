# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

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

    class Config:
        from_attributes = True

class UomListResponse(BaseModel):
    data: List[UomResponse]
    totalCount: int