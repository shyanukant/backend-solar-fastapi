from typing import Optional
from pydantic import BaseModel, ConfigDict

class SettingBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None
    is_encrypted: Optional[bool] = False

class SettingCreate(SettingBase):
    pass

class SettingUpdate(BaseModel):
    value: str

class SettingInDB(SettingBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class Setting(SettingInDB):
    pass
