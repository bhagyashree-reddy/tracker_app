import asyncio
from datetime import date, datetime, timedelta, time as dtime
from app.db import SessionLocal
from app.models import DailyChecklist

# Configuration
WATER_INTERVAL = timedelta(hours=2)
DSA_HOUR = 9  # 09:00 daily
LOOP_INTERVAL_SECONDS = 60  # check every minute


async def start_scheduler():
    """Background scheduler:
    - Water: remind every 2 hours if user hasn't marked water intake today.
    - DSA: remind once daily at DSA_HOUR if user hasn't marked DSA practice today.
    Currently reminders are printed to server logs; replace `send_reminder` body to integrate email/push.
    """
    last_water = {}  # user_id -> datetime of last water reminder
    last_dsa_date = {}  # user_id -> date when dsa reminder sent

    while True:
        try:
            now = datetime.now()
            today = date.today()
            db = SessionLocal()

            users = db.query(DailyChecklist.user_id).distinct().all()
            for (uid,) in users:
                # fetch today's checklist for the user
                chk = (
                    db.query(DailyChecklist)
                    .filter(DailyChecklist.user_id == uid, DailyChecklist.day == today)
                    .first()
                )

                # WATER reminder: every WATER_INTERVAL if not marked
                send_water = False
                if chk and not chk.water_intake:
                    prev = last_water.get(uid)
                    if not prev or (now - prev) >= WATER_INTERVAL:
                        send_water = True

                if send_water:
                    # replace print with real notification integration as needed
                    print(f"[Reminder] user {uid}: drink water now")
                    last_water[uid] = now

                # DSA reminder: once per day at DSA_HOUR if not marked
                send_dsa = False
                if chk and not chk.dsa_practice:
                    # only send if current local hour matches DSA_HOUR and not sent today
                    if now.hour == DSA_HOUR and last_dsa_date.get(uid) != today:
                        send_dsa = True

                if send_dsa:
                    print(f"[Reminder] user {uid}: time for DSA practice (09:00)")
                    last_dsa_date[uid] = today

            db.close()
        except Exception as e:
            print(f"reminder scheduler error: {e}")

        await asyncio.sleep(LOOP_INTERVAL_SECONDS)
