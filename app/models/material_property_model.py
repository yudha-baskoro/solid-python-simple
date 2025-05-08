# Author: Yudha Baskoro <yudha.baskoro@outlook.com>
# Copyright (c) 2025, Yudha Baskoro / PT. Bumi Mandiri Resources

import enum
from sqlalchemy import Column, Integer, String, Index, BigInteger, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class MaterialPropertyFormat(enum.Enum):
    Code = "Code"
    Text = "Text"
    Number = "Number"
    Boolean = "Boolean"
    FreeText = "FreeText"

class MaterialProperty(Base):
    __tablename__ = "material_properties"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(CITEXT, unique=True, nullable=False)
    description = Column(CITEXT, unique=True, nullable=False)
    format = Column(Enum(MaterialPropertyFormat, name="material_property_format"), nullable=False, default=MaterialPropertyFormat.Text)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_by = Column(Integer, ForeignKey("users.id"))
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index('idx_material_properties_code', 'code'),
        Index('idx_material_properties_description', 'description'),
        Index('idx_material_properties_format', 'format')
    )

    created_by_user = relationship("User", foreign_keys=[created_by])
    updated_by_user = relationship("User", foreign_keys=[updated_by])

    @property
    def created_by_name(self):
        return self.created_by_user.name if self.created_by_user else None

    @property
    def updated_by_name(self):
        return self.updated_by_user.name if self.updated_by_user else None
 