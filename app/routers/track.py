from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date

from app.db import get_db
from app.models import HealthLog, CareerLog
from app.routers.auth import get_current_user
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Tracking"])
templates = Jinja2Templates(directory="templates")


# ---------- Track Page ----------
@router.get("/track", response_class=HTMLResponse)
def track_page(
    request: Request,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    last_week = datetime.utcnow() - timedelta(days=6)

    health_logs = db.query(HealthLog).filter(
        HealthLog.user_id == int(user_id),
        HealthLog.created_at >= last_week
    ).order_by(HealthLog.created_at.desc()).all()

    career_logs = db.query(CareerLog).filter(
        CareerLog.user_id == int(user_id),
        CareerLog.created_at >= last_week
    ).order_by(CareerLog.created_at.desc()).all()

    return templates.TemplateResponse(
        "track.html",
        {
            "request": request,
            "health_logs": health_logs,
            "career_logs": career_logs
        }
    )


# ---------- Save Health ----------
@router.post("/track/health")
def save_health(
    water: int = Form(0),
    exercise: int = Form(0),
    sleep: int = Form(0),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    today = date.today()

    existing = db.query(HealthLog).filter(
        HealthLog.user_id == int(user_id),
        HealthLog.created_at >= datetime.combine(today, datetime.min.time()),
        HealthLog.created_at <= datetime.combine(today, datetime.max.time())
    ).first()

    if existing:
        existing.water = water
        existing.exercise = exercise
        existing.sleep = sleep
    else:
        log = HealthLog(
            user_id=int(user_id),
            water=water,
            exercise=exercise,
            sleep=sleep
        )
        db.add(log)

    db.commit()
    return RedirectResponse("/track", status_code=302)


# ---------- Save Career ----------
@router.post("/track/career")
def save_career(
    study_time: int = Form(0),
    topic: str = Form(""),
    notes: str = Form(""),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    today = date.today()

    existing = db.query(CareerLog).filter(
        CareerLog.user_id == int(user_id),
        CareerLog.created_at >= datetime.combine(today, datetime.min.time()),
        CareerLog.created_at <= datetime.combine(today, datetime.max.time())
    ).first()

    if existing:
        existing.study_time = study_time
        existing.topic = topic
        existing.notes = notes
    else:
        log = CareerLog(
            user_id=int(user_id),
            study_time=study_time,
            topic=topic,
            notes=notes
        )
        db.add(log)

    db.commit()
    return RedirectResponse("/track", status_code=302)