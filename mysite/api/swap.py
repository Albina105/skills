from fastapi import APIRouter, HTTPException, Depends
from mysite.database.models import SkillSwapTransaction, UserProfile, SwapStatusChoices, Skill
from mysite.database.schema import SwapTransactionOutSchema, SwapTransactionInputSchema
from mysite.database.db import SessionLocal
from mysite.api.auth import get_current_user
from sqlalchemy.orm import Session
from typing import List

swap_router = APIRouter(prefix='/swap', tags=['Time Swap Transactions'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@swap_router.post('/', response_model=SwapTransactionOutSchema)
async def create_swap_transaction(payload: SwapTransactionInputSchema,
                                  current_user: UserProfile = Depends(get_current_user), db: Session = Depends(get_db)):
    """Создание предложения обмена временем (Ученик запрашивает урок)"""
    if current_user.id == payload.provider_id:
        raise HTTPException(status_code=400, detail="Вы не можете заказать урок у самого себя!")

    if current_user.time_balance < payload.hours_duration:
        raise HTTPException(status_code=400, detail="У вас недостаточно часов на балансе!")

    # Проверяем, существует ли такой навык
    skill_db = db.query(Skill).filter(Skill.id == payload.skill_id).first()
    if not skill_db:
        raise HTTPException(status_code=404, detail="Указанный навык не найден")

    new_swap = SkillSwapTransaction(
        provider_id=payload.provider_id,
        receiver_id=current_user.id,
        skill_id=payload.skill_id,
        hours_duration=payload.hours_duration,
        status=SwapStatusChoices.pending
    )
    db.add(new_swap)
    db.commit()
    db.refresh(new_swap)
    return new_swap


@swap_router.get('/', response_model=List[SwapTransactionOutSchema])
async def list_swap_transactions(db: Session = Depends(get_db)):
    """Получить список вообще всех транзакций в системе"""
    return db.query(SkillSwapTransaction).all()


@swap_router.get('/', response_model=SwapTransactionOutSchema)
async def get_swap_transaction(swap_id: int, db: Session = Depends(get_db)):
    """Получить информацию о конкретной сделке"""
    transaction = db.query(SkillSwapTransaction).filter(SkillSwapTransaction.id == swap_id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Сделка не найдена")
    return transaction


@swap_router.put('/', response_model=dict)
async def confirm_swap_transaction(swap_id: int, current_user: UserProfile = Depends(get_current_user),
                                   db: Session = Depends(get_db)):
    """Подтверждение успешного выполнения урока (Списание баланса)"""
    transaction = db.query(SkillSwapTransaction).filter(SkillSwapTransaction.id == swap_id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Сделка не найдена")

    if transaction.status != SwapStatusChoices.pending:
        raise HTTPException(status_code=400, detail="Эта сделка уже закрыта или отменена")

    # Сделку закрывает либо Учитель (provider), либо Ученик (receiver)
    if current_user.id != transaction.provider_id and current_user.id != transaction.receiver_id:
        raise HTTPException(status_code=403, detail="Вы не являетесь участником этой сделки")

    provider = db.query(UserProfile).filter(UserProfile.id == transaction.provider_id).first()
    receiver = db.query(UserProfile).filter(UserProfile.id == transaction.receiver_id).first()

    if receiver.time_balance < transaction.hours_duration:
        transaction.status = SwapStatusChoices.cancelled
        db.commit()
        raise HTTPException(status_code=400, detail="Сделка сорвана: у ученика закончились часы.")

    # Безопасный перевод игрового времени
    receiver.time_balance -= transaction.hours_duration
    provider.time_balance += transaction.hours_duration
    transaction.status = SwapStatusChoices.completed

    db.commit()
    return {'message': 'Сделка успешно завершена! Часы переведены учителю.'}


@swap_router.delete('/', response_model=dict)
async def cancel_swap_transaction(swap_id: int, current_user: UserProfile = Depends(get_current_user),
                                  db: Session = Depends(get_db)):
    """Отмена сделки (Отклонение запроса на урок)"""
    transaction = db.query(SkillSwapTransaction).filter(SkillSwapTransaction.id == swap_id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Сделка не найдена")

    if transaction.status != SwapStatusChoices.pending:
        raise HTTPException(status_code=400, detail="Нельзя отменить уже закрытую сделку")

    if current_user.id != transaction.provider_id and current_user.id != transaction.receiver_id:
        raise HTTPException(status_code=403, detail="Вы не можете отменить чужую сделку")

    transaction.status = SwapStatusChoices.cancelled
    db.commit()
    return {'message': 'Сделка была успешно отменена!'}