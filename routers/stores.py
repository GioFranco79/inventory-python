from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, schemas, auth, database

router = APIRouter(
    prefix="/stores",
    tags=["stores"],
    responses={404: {"description": "Not found"}},
)

get_db = database.get_db

def check_store_limit(user: models.User, db: Session):
    store_count = db.query(models.Store).filter(models.Store.owner_id == user.id).count()
    
    limit = 0
    if user.tier == models.UserTier.BASIC:
        limit = 1
    elif user.tier == models.UserTier.INTERMEDIATE:
        limit = 3
    elif user.tier == models.UserTier.PREMIUM:
        limit = 10
        
    if store_count >= limit:
        raise HTTPException(status_code=400, detail=f"Store limit reached for {user.tier} tier")

@router.post("/", response_model=schemas.StoreResponse)
def create_store(
    store: schemas.StoreCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != models.UserRole.OWNER:
        raise HTTPException(status_code=403, detail="Only owners can create stores")
    
    check_store_limit(current_user, db)
    
    db_store = models.Store(**store.dict(), owner_id=current_user.id)
    db.add(db_store)
    db.commit()
    db.refresh(db_store)
    return db_store

@router.get("/", response_model=List[schemas.StoreResponse])
def read_stores(
    skip: int = 0, 
    limit: int = 100, 
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # If owner, return their stores. If sub-account, return owner's stores.
    owner_id = current_user.id if current_user.role == models.UserRole.OWNER else current_user.owner_id
    if not owner_id:
         # Should not happen for valid sub-accounts, but safe check
         return []
         
    stores = db.query(models.Store).filter(models.Store.owner_id == owner_id).offset(skip).limit(limit).all()
    return stores
