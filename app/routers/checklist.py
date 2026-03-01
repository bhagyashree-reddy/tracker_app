from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date

from app.db import get_db
from app.models import DailyChecklist
from app.routers.auth import get_current_user

templates = Jinja2Templates(directory="templates")

router = APIRouter(prefix="/checklist", tags=["Checklist"])


@router.get("/today")
def get_today(user_id: int = 1, db: Session = Depends(get_db)):
    today = date.today()

    checklist = (
        db.query(DailyChecklist)
        .filter(
            DailyChecklist.user_id == user_id,
            DailyChecklist.day == today
        )
        .first()
    )

    if not checklist:
        checklist = DailyChecklist(user_id=user_id, day=today)
        db.add(checklist)
        db.commit()
        db.refresh(checklist)

    return checklist



@router.get("", response_class=HTMLResponse)
def view_checklist(request: Request, db: Session = Depends(get_db), user_id: str = Depends(get_current_user)):
    uid = int(user_id)

    today = date.today()

    checklist = (
        db.query(DailyChecklist)
        .filter(
            DailyChecklist.user_id == uid,
            DailyChecklist.day == today
        )
        .first()
    )

    if not checklist:
        checklist = DailyChecklist(user_id=uid, day=today)
        db.add(checklist)
        db.commit()
        db.refresh(checklist)

    history = (
        db.query(DailyChecklist)
        .filter(DailyChecklist.user_id == uid)
        .order_by(DailyChecklist.day.desc())
        .limit(14)
        .all()
    )

    # Convert SQLAlchemy objects to plain dicts for template-safe access
    fields = ['wake_up_early', 'treadmill', 'healthy_diet', 'water_intake', 'good_sleep', 'dsa_practice', 'revision']
    today_map = {f: bool(getattr(checklist, f, False)) for f in fields}

    history_list = []
    for row in history:
        history_list.append({
            'day': row.day,
            'wake_up_early': bool(row.wake_up_early),
            'treadmill': bool(row.treadmill),
            'healthy_diet': bool(row.healthy_diet),
            'water_intake': bool(row.water_intake),
            'good_sleep': bool(row.good_sleep),
            'dsa_practice': bool(row.dsa_practice),
            'revision': bool(row.revision),
        })

    return templates.TemplateResponse(
        "checklist.html",
        {"request": request, "today": today_map, "history": history_list}
    )


@router.post("/update")
async def update_checklist(
    request: Request,
    user_id: int = 1,
    db: Session = Depends(get_db)
):
    today = date.today()
    body = await request.json()   # ✅ Correct way

    checklist = (
        db.query(DailyChecklist)
        .filter(
            DailyChecklist.user_id == user_id,
            DailyChecklist.day == today
        )
        .first()
    )

    if not checklist:
        checklist = DailyChecklist(user_id=user_id, day=today)
        db.add(checklist)

    for key, value in body.items():
        if hasattr(checklist, key):
            setattr(checklist, key, bool(value))

    db.commit()
    db.refresh(checklist)

    return {"status": "success", "data": checklist}