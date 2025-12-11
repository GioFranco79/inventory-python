from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Enum, Date, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OWNER = "owner"
    INVENTORY = "inventory"
    SALES = "sales"
    CONTROL = "control"

class UserTier(str, enum.Enum):
    BASIC = "basic"
    INTERMEDIATE = "intermediate"
    PREMIUM = "premium"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(Enum(UserRole), default=UserRole.OWNER)
    tier = Column(Enum(UserTier), nullable=True) # Only for owners
    is_active = Column(Boolean, default=True)
    
    # For sub-accounts
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Relationships
    stores = relationship("Store", back_populates="owner")
    sub_accounts = relationship("User", remote_side=[id], backref="owner_account")

class Store(Base):
    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    address = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="stores")
    products = relationship("Product", back_populates="store")
    sales = relationship("Sale", back_populates="store")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    barcode = Column(String, index=True)
    name = Column(String, index=True)
    photo_url = Column(String, nullable=True)
    is_perishable = Column(Boolean, default=False)
    expiry_date = Column(Date, nullable=True)
    quantity = Column(Integer, default=0)
    price = Column(Float, default=0.0)
    store_id = Column(Integer, ForeignKey("stores.id"))

    store = relationship("Store", back_populates="products")

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    total_price = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    store = relationship("Store", back_populates="sales")
    product = relationship("Product")
