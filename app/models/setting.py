from sqlalchemy import Column, Integer, String, Text, Boolean
from app.db.base import Base

class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False)
    value = Column(Text, nullable=True)
    description = Column(String, nullable=True)
    is_encrypted = Column(Boolean, default=False)
