# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

import enum
from sqlalchemy import Column, Integer, String, Index, BigInteger, SmallInteger, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class MaterialCategory(Base):
    __tablename__ = "material_categories"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(CITEXT, unique=True, nullable=False)
    description = Column(CITEXT, unique=True, nullable=False)
    details = Column(CITEXT, nullable=True)
    parent_id = Column(BigInteger, ForeignKey("material_categories.id"), nullable=True)
    level = Column(SmallInteger, default=1)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_material_categories_code', 'code'),
        Index('idx_material_categories_description', 'description')
    )

    parent = relationship("MaterialCategory", foreign_keys=[parent_id], remote_side=[id], backref="children")
    items = relationship("MaterialCategoryItem", back_populates="category", cascade="all, delete-orphan")
    created_by_user = relationship("User", foreign_keys=[created_by])
    updated_by_user = relationship("User", foreign_keys=[updated_by])

    @property
    def created_by_name(self):
        return self.created_by_user.name if self.created_by_user else None

    @property
    def updated_by_name(self):
        return self.updated_by_user.name if self.updated_by_user else None
 