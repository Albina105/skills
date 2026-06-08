from fastapi import APIRouter, HTTPException, Depends
from mysite.database.models import SkillCategory
from mysite.database.schema import SkillCategoryOutSchema, SkillCategoryInputSchema
from mysite.database.db import SessionLocal
from sqlalchemy.orm import Session
from typing import List

category_router = APIRouter(prefix='/category', tags=['Category'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@category_router.post('/', response_model=SkillCategoryOutSchema)
async def create_category(category: SkillCategoryInputSchema, db: Session = Depends(get_db)):
    category_db = SkillCategory(**category.dict())
    db.add(category_db)
    db.commit()
    db.refresh(category_db)
    return category_db

@category_router.get('/', response_model=List[SkillCategoryOutSchema])
async def list_categories(db: Session = Depends(get_db)):
    return db.query(SkillCategory).all()

@category_router.get('/', response_model=SkillCategoryOutSchema)
async def get_category(category_id: int, db: Session = Depends(get_db)):
    category_db = db.query(SkillCategory).filter(SkillCategory.id == category_id).first()
    if not category_db:
        raise HTTPException(detail="Категория не найдена", status_code=404)
    return category_db

@category_router.put('/', response_model=dict)
async def update_category(category_id: int, category: SkillCategoryInputSchema, db: Session = Depends(get_db)):
    category_db = db.query(SkillCategory).filter(SkillCategory.id == category_id).first()
    if not category_db:
        raise HTTPException(detail="Категория не найдена", status_code=404)

    for category_key, category_value in category.dict().items():
        setattr(category_db, category_key, category_value)

    db.commit()
    db.refresh(category_db)
    return {'message': 'Категория была успешно изменена!'}

@category_router.delete('/', response_model=dict)
async def delete_category(category_id: int, db: Session = Depends(get_db)):
    category_db = db.query(SkillCategory).filter(SkillCategory.id == category_id).first()
    if not category_db:
        raise HTTPException(detail="Категория не найдена", status_code=404)
    db.delete(category_db)
    db.commit()
    return {'message': 'Категория была успешно удалена!'}