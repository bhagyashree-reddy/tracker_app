from fastapi import FastAPI, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from .db import engine, get_db
from . import models
from .routers import auth, checklist, habits, track, analytics
from .routers.auth import get_current_user, User

# ---------- Create DB ----------
models.Base.metadata.create_all(bind=engine)

# ---------- App ----------
app = FastAPI(title="Health + Career Tracker")
templates = Jinja2Templates(directory="templates")

# ---------- Include Routers ----------
app.include_router(auth.router)
app.include_router(checklist.router)
app.include_router(habits.router)
app.include_router(track.router)
app.include_router(analytics.router)


# ---------- Background tasks ----------
import asyncio
import os
# scheduler lives in reminders but won't run unless explicitly enabled
from app.reminders import start_scheduler

# Only start the reminder loop if the environment opts in.  this keeps the
# app quiet by default (previously the user asked to "dont add it").
if os.getenv("ENABLE_REMINDERS", "0").lower() in ("1", "true", "yes"):
    @app.on_event("startup")
    async def _start_reminder_loop():
        # fire-and-forget scheduler
        asyncio.create_task(start_scheduler())

# ---------- Dashboard ----------
@app.get("/", response_class=HTMLResponse)
def dashboard(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == int(user_id)).first()
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "user": user}
    )

# ---------- Test API ----------
@app.get("/api")
def api_test():
    return {"message": "🚀 Tracker API Running Successfully"}