# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

from sqlalchemy import Column, Integer, String, Index, BigInteger, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import CITEXT
from datetime import datetime
from app.core.database import Base

class MaterialPropertyItem(Base):
    __tablename__ = "material_property_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    material_property_id = Column(BigInteger, ForeignKey("material_properties.id"), nullable=False)
    code = Column(CITEXT, unique=True, nullable=False)
    description = Column(CITEXT, unique=True, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_material_property_item_material_property_id', 'material_property_id'),
        Index('idx_material_property_item_code', 'code'),
        Index('idx_material_property_description', 'description')
    )
 