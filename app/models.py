from sqlalchemy import Column, Integer, String, DateTime, Boolean, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class DailyChecklist(Base):
    __tablename__ = "daily_checklist"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Date, default=date.today, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), index=True)

    wake_up_early = Column(Boolean, default=False)
    treadmill = Column(Boolean, default=False)
    healthy_diet = Column(Boolean, default=False)
    water_intake = Column(Boolean, default=False)
    good_sleep = Column(Boolean, default=False)

    dsa_practice = Column(Boolean, default=False)
    revision = Column(Boolean, default=False)

    user = relationship("User")


class HealthLog(Base):
    __tablename__ = "health_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))

    water = Column(Integer)
    exercise = Column(Integer)
    sleep = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow)


class CareerLog(Base):
    __tablename__ = "career_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))

    study_time = Column(Integer)
    topic = Column(String)
    notes = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)


class Habit(Base):
    __tablename__ = "habits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))

    date = Column(Date, default=date.today)

    water = Column(Integer, default=0)
    workout = Column(Integer, default=0)
    study = Column(Integer, default=0)


class HabitTracking(Base):
    __tablename__ = "habit_tracking"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    habit = Column(String, nullable=False)
    status = Column(String, nullable=False)  # done / missed
    notes = Column(String, nullable=True)

    date = Column(Date, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")