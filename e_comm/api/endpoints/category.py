
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from e_comm.database.session import get_db
from e_comm.models.models import Category
from e_comm.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse

router = APIRouter()


# CREATE CATEGORY
@router.post("/create", response_model=CategoryResponse)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):

    existing = db.query(Category).filter(Category.name == category.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    
    new_category = Category(name=category.name, description=category.description)

    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


# GET ALL
@router.get("/all", response_model=list[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.id).all()


# Get CATEGORY BY ID
@router.get("/get/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


# @router.patch("/{category_id}", response_model=CategoryResponse)
# def update_category(category_id: int, category_update: CategoryUpdate, db: Session = Depends(get_db)):

#     category = db.query(Category).filter(
#         Category.id == category_id
#     ).first()

#     if not category:
#         raise HTTPException(
#             status_code=404,
#             detail="Category not found"
#         )

#     update_data = category_update.model_dump(exclude_unset=True)

#       # Debugging point to inspect the update_data
#     print("Update Data:", update_data)
#     for key, value in update_data.items():
#         setattr(category, key, value)

#     db.commit()
#     db.refresh(category)

#     return category

@router.delete("/delete/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(category)
    db.commit()
    return {"detail": "Category deleted successfully"}

'''
Optmized version
'''
# CREATE
@router.post("/create", response_model=CategoryResponse)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    if db.query(Category).filter(Category.name == data.name).first():
        raise HTTPException(400, "Category already exists")

    category = Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


# UPDATE
@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    category = db.get(Category, category_id)
    if not category:
        raise HTTPException(404, "Category not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(category, key, value)

    db.commit()
    db.refresh(category)
    return category