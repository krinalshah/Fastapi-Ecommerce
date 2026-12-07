

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from database.session import get_db
from models.models import Product, Category
from schemas.product import (
    ProductCreate,
    ProductResponse
)

router = APIRouter()

@router.post("/create", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):

    existing = db.query(Product).filter(Product.name == product.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Product already exists")

    new_product = Product(
        category_id=product.category_id,
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        status=product.status,
        image=product.image
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product