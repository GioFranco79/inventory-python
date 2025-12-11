from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, schemas, auth, database

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}},
)

get_db = database.get_db

@router.post("/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    # Provide default values as dict unpack for User model 
    # (assuming UserCreate has all needed fields or defaulting in model)
    # For owner registration (which is what /api/users/ usually is for public)
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role, # Should be validated or defaulted
        tier=user.tier, # Should be validated
        is_active=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/sub-account", response_model=schemas.UserResponse)
def create_sub_account(
    user: schemas.UserCreate, 
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Only owners can create sub-accounts
    if current_user.role != models.UserRole.OWNER:
        raise HTTPException(status_code=403, detail="Only owners can create sub-accounts")
    
    # Check if role is valid for sub-account
    if user.role not in [models.UserRole.INVENTORY, models.UserRole.SALES, models.UserRole.CONTROL]:
        raise HTTPException(status_code=400, detail="Invalid role for sub-account")
    
    # Check if sub-account of this type already exists for this owner
    existing_sub = db.query(models.User).filter(
        models.User.owner_id == current_user.id,
        models.User.role == user.role
    ).first()
    
    if existing_sub:
        raise HTTPException(status_code=400, detail=f"Sub-account of type {user.role} already exists")

    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role,
        owner_id=current_user.id,
        is_active=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
