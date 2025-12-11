from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from models import UserRole, UserTier

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

# User Schemas
class UserBase(BaseModel):
    email: str
    full_name: str | None = None

class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.OWNER
    tier: Optional[UserTier] = None # Only for owners

class UserResponse(UserBase):
    id: int
    role: UserRole
    tier: Optional[UserTier] = None
    is_active: bool
    owner_id: Optional[int] = None

    class Config:
        orm_mode = True

# Store Schemas
class StoreBase(BaseModel):
    name: str
    address: str

class StoreCreate(StoreBase):
    pass

class StoreResponse(StoreBase):
    id: int
    owner_id: int

    class Config:
        orm_mode = True

# Product Schemas
class ProductBase(BaseModel):
    barcode: str
    name: str
    photo_url: Optional[str] = None
    is_perishable: bool = False
    expiry_date: Optional[date] = None
    quantity: int = 0
    price: float = 0.0

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    store_id: int

    class Config:
        orm_mode = True

# Sale Schemas
class SaleCreate(BaseModel):
    product_id: int
    quantity: int

class SaleResponse(BaseModel):
    id: int
    store_id: int
    product_id: int
    quantity: int
    total_price: float
    timestamp: datetime

    class Config:
        orm_mode = True
