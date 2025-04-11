# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

import enum
from sqlalchemy import Column, Integer, String, Index, BigInteger, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import CITEXT
from datetime import datetime
from app.core.database import Base

class UomType(enum.Enum):
    Time = "Time"
    Quantity = "Quantity"

class Uom(Base):
    __tablename__ = "uom"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(CITEXT, unique=True, nullable=False)
    name = Column(CITEXT, unique=True, nullable=False)
    type = Column(Enum(UomType, name="uom_type"), nullable=False, default=UomType.Quantity)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_uom_code', 'code'),
        Index('idx_uom_name', 'name'),
        Index('idx_uom_type', 'type')
    )