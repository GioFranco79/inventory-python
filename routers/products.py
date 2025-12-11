from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, schemas, auth, database

router = APIRouter(
    prefix="/products",
    tags=["products"],
    responses={404: {"description": "Not found"}},
)

get_db = database.get_db

def check_product_limit(store_id: int, user: models.User, db: Session):
    product_count = db.query(models.Product).filter(models.Product.store_id == store_id).count()
    
    limit = 0
    if user.tier == models.UserTier.BASIC:
        limit = 500
    elif user.tier == models.UserTier.INTERMEDIATE:
        limit = 1000
    elif user.tier == models.UserTier.PREMIUM:
        limit = 5000
        
    if product_count >= limit:
        raise HTTPException(status_code=400, detail=f"Product limit reached for {user.tier} tier in this store")

@router.post("/", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    store_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Check permissions
    if current_user.role not in [models.UserRole.OWNER, models.UserRole.INVENTORY]:
        raise HTTPException(status_code=403, detail="Not authorized to manage inventory")
    
    # Determine owner to check tier
    owner_user = current_user
    if current_user.role != models.UserRole.OWNER:
        owner_user = db.query(models.User).filter(models.User.id == current_user.owner_id).first()
    
    # Verify store belongs to owner
    store = db.query(models.Store).filter(models.Store.id == store_id, models.Store.owner_id == owner_user.id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found or access denied")
        
    check_product_limit(store_id, owner_user, db)
    
    db_product = models.Product(**product.dict(), store_id=store_id)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.get("/{store_id}", response_model=List[schemas.ProductResponse])
def read_products(
    store_id: int,
    skip: int = 0, 
    limit: int = 100, 
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Verify access
    owner_id = current_user.id if current_user.role == models.UserRole.OWNER else current_user.owner_id
    store = db.query(models.Store).filter(models.Store.id == store_id, models.Store.owner_id == owner_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found or access denied")

    products = db.query(models.Product).filter(models.Product.store_id == store_id).offset(skip).limit(limit).all()
    return products
