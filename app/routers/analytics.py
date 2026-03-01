from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.db import get_db
from app.models import HealthLog, CareerLog
from app.routers.auth import get_current_user

router = APIRouter(tags=["Analytics"], prefix="/analytics")
templates = Jinja2Templates(directory="templates")


@router.get("", response_class=HTMLResponse)
def weekly_analysis(request: Request, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    uid = int(user_id)
    today = date.today()
    week_ago = today - timedelta(days=6)  # include today (7 days)

    health_rows = (
        db.query(HealthLog)
        .filter(HealthLog.user_id == uid, HealthLog.created_at >= week_ago)
        .all()
    )

    career_rows = (
        db.query(CareerLog)
        .filter(CareerLog.user_id == uid, CareerLog.created_at >= week_ago)
        .all()
    )

    # compute aggregates, using HealthLog/CareerLog if available
    if health_rows:
        # water stored as glasses; convert to litres (approx 0.25 L per glass)
        total_water_glasses = sum((r.water or 0) for r in health_rows)
        total_water_litres = total_water_glasses * 0.25
        exercise_days = sum(1 for r in health_rows if (r.exercise or 0) > 0)
        avg_sleep = (sum((r.sleep or 0) for r in health_rows) / len(health_rows))
    else:
        # fallback to checklist boolean data
        from app.models import DailyChecklist
        chk = (
            db.query(DailyChecklist)
            .filter(DailyChecklist.user_id == uid, DailyChecklist.day >= week_ago)
            .all()
        )
        total_water_litres = sum(1 for r in chk if r.water_intake) * 1.0
        exercise_days = sum(1 for r in chk if r.treadmill)
        avg_sleep = sum(8 for r in chk if r.good_sleep) / len(chk) if chk else 0

    if career_rows:
        total_study_minutes = sum((r.study_time or 0) for r in career_rows)
        total_study_hours = total_study_minutes / 60
    else:
        from app.models import DailyChecklist
        chk2 = (
            db.query(DailyChecklist)
            .filter(DailyChecklist.user_id == uid, DailyChecklist.day >= week_ago)
            .all()
        )
        total_study_hours = sum(1 for r in chk2 if r.dsa_practice or r.revision)

    days_counted = len(health_rows) if health_rows else len(chk)
    ctx = {
        "request": request,
        "summary": {
            "total_water_litres": round(total_water_litres, 2),
            "exercise_days": exercise_days,
            "avg_sleep_hours": round(avg_sleep, 1),
            "total_study_hours": round(total_study_hours, 1),
            "days_counted": days_counted
        }
    }

    return templates.TemplateResponse("analytics.html", ctx)
