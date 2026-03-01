from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.db import get_db
from app.models import Habit
from app.routers.auth import get_current_user
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Habits"])
templates = Jinja2Templates(directory="templates")


def calculate_streak(logs):
    streak = 0
    today = datetime.utcnow().date()

    for log in logs:
        if log.date.date() == today - timedelta(days=streak):
            streak += 1
        else:
            break
    return streak


@router.get("/habits", response_class=HTMLResponse)
def habits_page(
    request: Request,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    logs = db.query(Habit).filter(
        Habit.user_id == int(user_id)
    ).order_by(Habit.date.desc()).limit(7).all()

    streak = calculate_streak(logs)

    return templates.TemplateResponse(
        "habits.html",
        {
            "request": request,
            "logs": logs,
            "streak": streak
        }
    )


@router.post("/habits/mark")
def mark_habits(
    water: int = Form(0),
    workout: int = Form(0),
    study: int = Form(0),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    today = datetime.utcnow().date()

    existing = db.query(Habit).filter(
        Habit.user_id == int(user_id),
        Habit.date >= datetime(today.year, today.month, today.day)
    ).first()

    if existing:
        existing.water = water
        existing.workout = workout
        existing.study = study
    else:
        log = Habit(
            user_id=int(user_id),
            water=water,
            workout=workout,
            study=study
        )
        db.add(log)

    db.commit()
    return RedirectResponse("/habits", status_code=302)



