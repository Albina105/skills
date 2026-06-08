from fastapi import APIRouter, HTTPException, Depends
from mysite.database.models import UserProfile
from mysite.database.schema import UserProfileOutSchema, UserProfileInputSchema
from mysite.database.db import SessionLocal
from mysite.api.auth import get_current_user, get_password_hash
from sqlalchemy.orm import Session
from typing import List

user_router = APIRouter(prefix='/user', tags=['User Profiles'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@user_router.get('/', response_model=List[UserProfileOutSchema])
async def list_users(db: Session = Depends(get_db)):
    """Получить список всех зарегистрированных участников системы"""
    return db.query(UserProfile).all()


@user_router.get('/', response_model=UserProfileOutSchema)
async def get_current_profile(current_user: UserProfile = Depends(get_current_user)):
    """Получить данные своего текущего авторизованного аккаунта"""
    return current_user


@user_router.post('/', response_model=UserProfileOutSchema)
async def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    """Посмотреть публичный профиль любого пользователя по его ID"""
    user_db = db.query(UserProfile).filter(UserProfile.id == user_id).first()
    if not user_db:
        raise HTTPException(detail="Пользователь не найден", status_code=404)
    return user_db


@user_router.put('/', response_model=dict)
async def update_my_profile(payload: UserProfileInputSchema, current_user: UserProfile = Depends(get_current_user),
                            db: Session = Depends(get_db)):
    """Обновить данные своего профиля"""
    # Проверяем занятость новых username/email кем-то другим
    existing_user = db.query(UserProfile).filter(
        ((UserProfile.username == payload.username) | (UserProfile.email == payload.email)) &
        (UserProfile.id != current_user.id)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Этот username или email уже заняты другим пользователем")

    # Обновляем поля динамически
    for key, value in payload.dict().items():
        if key == "password":
            setattr(current_user, key, get_password_hash(value))  # Хэшируем новый пароль, если он меняется
        else:
            setattr(current_user, key, value)

    db.commit()
    db.refresh(current_user)
    return {'message': 'Ваш профиль был успешно обновлен!'}


@user_router.delete('/', response_model=dict)
async def delete_my_account(current_user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    """Удалить свой аккаунт из системы Time Swap"""
    db.delete(current_user)
    db.commit()
    return {'message': 'Ваш аккаунт был навсегда удален из системы!'}