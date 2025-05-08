# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

from sqlalchemy import Column, Integer, String, Index, BigInteger, Enum, ForeignKey, DateTime, UniqueConstraint, Boolean, SmallInteger
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class MaterialCategoryItem(Base):
    __tablename__ = "material_category_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    material_category_id = Column(BigInteger, ForeignKey("material_categories.id", ondelete="CASCADE"), nullable=False)
    material_property_id = Column(BigInteger, ForeignKey("material_properties.id"), nullable=False)
    parent = Column(Boolean, nullable=False, default=False)
    required = Column(Boolean, nullable=False, default=False)
    sequence = Column(SmallInteger, nullable=False, default=1)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_material_category_item_material_category_id', 'material_category_id'),
        Index('idx_material_category_item_material_property_id', 'material_property_id'),

        UniqueConstraint('material_category_id', 'material_property_id', name='material_category_items_material_property_id_key'),
    )

    material_property = relationship("MaterialProperty", foreign_keys=[material_property_id])
    category = relationship("MaterialCategory", back_populates="items")
    created_by_user = relationship("User", foreign_keys=[created_by])
    updated_by_user = relationship("User", foreign_keys=[updated_by])

    @property
    def created_by_name(self):
        return self.created_by_user.name if self.created_by_user else None

    @property
    def updated_by_name(self):
        return self.updated_by_user.name if self.updated_by_user else None
 