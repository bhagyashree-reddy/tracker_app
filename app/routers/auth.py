from fastapi import APIRouter, Depends, Request, Form, Cookie, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.db import get_db
from app.models import User
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Authentication"])
templates = Jinja2Templates(directory="templates")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# -------- Password Helpers --------
def hash_password(password: str):
    return pwd_context.hash(password.strip()[:72])  # bcrypt limit

def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)


# -------- Auth Dependency --------
def get_current_user(user_id: str | None = Cookie(default=None)):
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/login"}
        )
    return user_id


# -------- Signup --------
@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})


@router.post("/signup", response_class=HTMLResponse)
def signup_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    email = email.strip()
    password = password.strip()

    user = db.query(User).filter(User.email == email).first()
    if user:
        return templates.TemplateResponse(
            "signup.html",
            {"request": request, "error": "Account already exists"}
        )

    hashed = pwd_context.hash(password)

    new_user = User(email=email, password=hashed)
    db.add(new_user)
    db.commit()

    return RedirectResponse("/login", status_code=302)


# -------- Login --------
@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login", response_class=HTMLResponse)
def login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    email = email.strip()
    password = password.strip()

    user = db.query(User).filter(User.email == email).first()

    # Case 1: No account → redirect to signup
    if not user:
        return RedirectResponse("/signup", status_code=302)

    # Case 2: Wrong password → show error
    if not verify_password(password, user.password):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Invalid email or password"}
        )

    # Case 3: Success → login + redirect
    response = RedirectResponse("/", status_code=302)
    response.set_cookie("user_id", str(user.id), httponly=True)
    return response


# -------- Logout --------
@router.get("/logout")
def logout():
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("user_id")
    return response



# -------- Admin Auth --------

ADMIN_PASSWORD = "admin1234"


def get_admin(admin: str | None = Cookie(default=None)):
    if admin != "true":
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/admin/login"}
        )


@router.get("/admin/login", response_class=HTMLResponse)
def admin_login_page(request: Request):
    return templates.TemplateResponse("admin_login.html", {"request": request})


@router.post("/admin/login")
def admin_login(password: str = Form(...)):
    if password != ADMIN_PASSWORD:
        return templates.TemplateResponse(
            "admin_login.html",
            {"request": {}, "error": "Invalid admin password"}
        )

    response = RedirectResponse("/admin", status_code=302)
    response.set_cookie("admin", "true", httponly=True)
    return response


@router.get("/admin", response_class=HTMLResponse)
def admin_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    _=Depends(get_admin)
):
    users = db.query(User).all()
    return templates.TemplateResponse(
        "admin_dashboard.html",
        {"request": request, "users": users}
    )


@router.get("/admin/delete/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()

    return RedirectResponse("/admin", status_code=302)