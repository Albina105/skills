from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Enum, Date, ForeignKey, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from typing import Optional, List
from enum import Enum as PyEnum
from datetime import date, datetime

Base = declarative_base()


class SwapStatusChoices(str, PyEnum):
    pending = 'pending'  # Предложено, ждет выполнения урока
    completed = 'completed'  # Урок прошел, часы переведены
    cancelled = 'cancelled'  # Сделка отменена


class UserProfile(Base):
    __tablename__ = 'profile'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(30))
    last_name: Mapped[str] = mapped_column(String(50))
    username: Mapped[str] = mapped_column(String, unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    phone_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # Кастомная валюта: баланс пользователя в Часах
    time_balance: Mapped[int] = mapped_column(Integer, default=3)
    data_register: Mapped[date] = mapped_column(Date, default=date.today)

    # Связи
    skills: Mapped[List['Skill']] = relationship(back_populates='owner', cascade='all, delete-orphan')
    user_token: Mapped[List['RefreshToken']] = relationship(back_populates='token_user', cascade='all, delete-orphan')

    def __str__(self):
        return f'{self.username} ({self.time_balance} ч.)'


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    token_user: Mapped[UserProfile] = relationship(UserProfile, back_populates='user_token')
    token: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __str__(self):
        return f'{self.token}'


class SkillCategory(Base):
    __tablename__ = 'skill_category'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_name: Mapped[str] = mapped_column(String(40), unique=True)
    skills: Mapped[List['Skill']] = relationship("Skill", back_populates='category', cascade='all, delete-orphan')

    def __str__(self):
        return f'{self.category_name}'


class Skill(Base):
    __tablename__ = 'skill'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey('skill_category.id'))
    category: Mapped[SkillCategory] = relationship(SkillCategory, back_populates='skills')

    owner_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    owner: Mapped[UserProfile] = relationship(UserProfile, back_populates='skills')

    skill_name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    is_offering: Mapped[bool] = mapped_column(Boolean, default=True)  # True = обучаю, False = ищу ментора
    created_date: Mapped[date] = mapped_column(Date, default=date.today)

    def __str__(self):
        return f'{self.skill_name}'


class SkillSwapTransaction(Base):
    __tablename__ = 'skill_swap_transaction'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))  # Учитель
    receiver_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))  # Ученик
    skill_id: Mapped[int] = mapped_column(ForeignKey('skill.id'))

    hours_duration: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[SwapStatusChoices] = mapped_column(Enum(SwapStatusChoices, create_constraint=False),
                                                      default=SwapStatusChoices.pending)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __str__(self):
        return f'Сделка #{self.id} ({self.status})'