from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Dict, Any
import models, schemas, auth, database

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    responses={404: {"description": "Not found"}},
)

get_db = database.get_db

@router.get("/metrics/{store_id}")
def get_store_metrics(
    store_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Verify access (Owner or Control sub-account)
    if current_user.role not in [models.UserRole.OWNER, models.UserRole.CONTROL]:
        raise HTTPException(status_code=403, detail="Not authorized to view metrics")
        
    owner_id = current_user.id if current_user.role == models.UserRole.OWNER else current_user.owner_id
    store = db.query(models.Store).filter(models.Store.id == store_id, models.Store.owner_id == owner_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Store not found or access denied")

    # 1. Most sold product
    most_sold = db.query(
        models.Product.name, 
        func.sum(models.Sale.quantity).label('total_sold')
    ).join(models.Sale).filter(models.Sale.store_id == store_id)\
    .group_by(models.Product.id)\
    .order_by(desc('total_sold')).first()

    # 2. Least sold product (of those that have sold)
    least_sold = db.query(
        models.Product.name, 
        func.sum(models.Sale.quantity).label('total_sold')
    ).join(models.Sale).filter(models.Sale.store_id == store_id)\
    .group_by(models.Product.id)\
    .order_by('total_sold').first()

    # 3. Highest stock
    highest_stock = db.query(models.Product).filter(models.Product.store_id == store_id)\
    .order_by(desc(models.Product.quantity)).first()

    # 4. Lowest stock
    lowest_stock = db.query(models.Product).filter(models.Product.store_id == store_id)\
    .order_by(models.Product.quantity).first()

    # 5. Average sales per day (simple approximation)
    # In a real app, you'd group by date. Here we just take total sales / distinct days
    total_sales = db.query(func.count(models.Sale.id)).filter(models.Sale.store_id == store_id).scalar()
    distinct_days = db.query(func.count(func.distinct(func.date(models.Sale.timestamp)))).filter(models.Sale.store_id == store_id).scalar()
    
    avg_sales_per_day = 0
    if distinct_days and distinct_days > 0:
        avg_sales_per_day = total_sales / distinct_days

    return {
        "most_sold": most_sold._asdict() if most_sold else None,
        "least_sold": least_sold._asdict() if least_sold else None,
        "highest_stock": {"name": highest_stock.name, "quantity": highest_stock.quantity} if highest_stock else None,
        "lowest_stock": {"name": lowest_stock.name, "quantity": lowest_stock.quantity} if lowest_stock else None,
        "avg_sales_per_day": avg_sales_per_day
    }
