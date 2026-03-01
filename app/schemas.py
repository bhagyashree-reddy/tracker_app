from pydantic import BaseModel
from datetime import date


class HabitCreate(BaseModel):
    habit: str
    status: str
    notes: str | None = None


class HabitOut(BaseModel):
    habit: str
    status: str
    notes: str | None
    date: date

    class Config:
        from_attributes = True