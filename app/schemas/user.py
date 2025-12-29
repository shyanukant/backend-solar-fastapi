from typing import Optional
from pydantic import BaseModel, EmailStr

class UserBase(BaseModel):
    email: EmailStr
    is_active: Optional[bool] = True
    full_name: Optional[str] = None
    role: Optional[str] = "solar_client"

class UserCreate(UserBase):
    password: str
    phone_number: Optional[str] = None
    
    # Address
    city: Optional[str] = None
    state: Optional[str] = None
    
    # Vendor
    purchased_states: Optional[list] = None
    gst_number: Optional[str] = None
    aadhaar_number: Optional[str] = None
    pan_number: Optional[str] = None
    business_license: Optional[str] = None
    
    # Hierarchy
    assigned_area_manager_id: Optional[int] = None

class UserUpdate(UserBase):
    password: Optional[str] = None
    phone_number: Optional[str] = None
    
    is_approved_vendor: Optional[bool] = None
    subscription_status: Optional[str] = None
    
    city: Optional[str] = None
    state: Optional[str] = None
    purchased_states: Optional[list] = None
    
    gst_number: Optional[str] = None
    aadhaar_number: Optional[str] = None
    
    assigned_area_manager_id: Optional[int] = None

class UserInDBBase(UserBase):
    id: Optional[int] = None
    
    class Config:
        from_attributes = True

class User(UserInDBBase):
    pass

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    sub: Optional[int] = None

class Msg(BaseModel):
    msg: str
