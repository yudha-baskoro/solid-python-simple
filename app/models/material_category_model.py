# Copyright(c) Safeway Group in 2025
# @author Yudha Baskoro <yudha.baskoro@outlook.com>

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
    details = Column(CITEXT)
    base_parent_id = Column(BigInteger, ForeignKey("material_categories.id"))
    parent_id = Column(BigInteger, ForeignKey("material_categories.id"))
    level = Column(SmallInteger)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_material_categories_code', 'code'),
        Index('idx_material_categories_description', 'description')
    )

    created_by_user = relationship("User", foreign_keys=[created_by])
    updated_by_user = relationship("User", foreign_keys=[updated_by])

    @property
    def created_by_name(self):
        return self.created_by_user.name if self.created_by_user else None

    @property
    def updated_by_name(self):
        return self.updated_by_user.name if self.updated_by_user else None
 