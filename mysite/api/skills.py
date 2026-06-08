from fastapi import APIRouter, HTTPException, Depends
from mysite.database.models import Skill, UserProfile
from mysite.database.schema import SkillOutSchema, SkillInputSchema
from mysite.database.db import SessionLocal
from mysite.api.auth import get_current_user
from sqlalchemy.orm import Session
from typing import List

skills_router = APIRouter(prefix='/skill', tags=['Skill'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@skills_router.post('/', response_model=SkillOutSchema)
async def create_skill(skill: SkillInputSchema, current_user: UserProfile = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    # Навык автоматически привязывается к id того, кто отправил запрос (owner_id)
    skill_db = Skill(**skill.dict(), owner_id=current_user.id)
    db.add(skill_db)
    db.commit()
    db.refresh(skill_db)
    return skill_db


@skills_router.get('/', response_model=List[SkillOutSchema])
async def list_skills(db: Session = Depends(get_db)):
    return db.query(Skill).all()


@skills_router.get('/', response_model=SkillOutSchema)
async def get_skill(skill_id: int, db: Session = Depends(get_db)):
    skill_db = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill_db:
        raise HTTPException(detail="Навык не найден", status_code=404)
    return skill_db


@skills_router.put('/', response_model=dict)
async def update_skill(skill_id: int, skill: SkillInputSchema, current_user: UserProfile = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    skill_db = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill_db:
        raise HTTPException(detail="Навык не найден", status_code=404)

    # Проверка: редактировать навык может только его владелец
    if skill_db.owner_id != current_user.id:
        raise HTTPException(detail="У вас нет прав на редактирование чужого навыка", status_code=403)

    for skill_key, skill_value in skill.dict().items():
        setattr(skill_db, skill_key, skill_value)

    db.commit()
    db.refresh(skill_db)
    return {'message': 'Навык был успешно изменен!'}


@skills_router.delete('/', response_model=dict)
async def delete_skill(skill_id: int, current_user: UserProfile = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    skill_db = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill_db:
        raise HTTPException(detail="Навык не найден", status_code=404)

    # Проверка: удалить навык может только его владелец
    if skill_db.owner_id != current_user.id:
        raise HTTPException(detail="У вас нет прав на удаление чужого навыка", status_code=403)

    db.delete(skill_db)
    db.commit()
    return {'message': 'Навык был успешно удален!'}