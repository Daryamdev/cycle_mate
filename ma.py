from fastapi import FastAPI, Request, Depends, Form, Response, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import jwt

import models, schemas, crud
from database import engine, get_db
from auth import get_password_hash, verify_password, create_access_token

# Константы для расшифровки твоего пропуска
SECRET_KEY = "secretkey"
ALGORITHM = "HS256"

print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!! СИСТЕМА ОЖИЛА !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- НАВИГАЦИЯ ---

@app.get("/login_page", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register_page", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# --- ЛОГИКА ВХОДА И РЕГИСТРАЦИИ ---

@app.post("/register/")
def register_user(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == email).first()
    if existing_user:
        return RedirectResponse(url="/register_page?error=exists", status_code=303)
    
    hashed_password = get_password_hash(password)
    new_user = models.User(email=email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    return RedirectResponse(url="/login_page", status_code=303)

@app.post("/login")
def login(response: Response, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return RedirectResponse(url="/login_page?error=wrong_creds", status_code=303)
    
    access_token = create_access_token(data={"sub": user.email}, expires_delta=timedelta(minutes=60))
    res = RedirectResponse(url="/", status_code=303)
    res.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True) 
    return res

# --- ГЛАВНЫЙ ЭКРАН (ТОЛЬКО ДЛЯ СВОИХ) ---

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login_page", status_code=303)

    # Узнаем, кто зашел, чтобы не показывать чужие секреты
    try:
        payload = jwt.decode(token.replace("Bearer ", ""), SECRET_KEY, algorithms=[ALGORITHM])
        user_email = payload.get("sub")
        user = db.query(models.User).filter(models.User.email == user_email).first()
    except:
        return RedirectResponse(url="/login_page", status_code=303)

    last_date = request.query_params.get("last_date", "")
    cycle_length = int(request.query_params.get("cycle_length", "28"))
    result = {}

    if last_date:
        try:
            last_date_obj = datetime.strptime(last_date, "%Y-%m-%d")
            ovulation = last_date_obj + timedelta(days=cycle_length // 2)
            result = {
                "next_period": (last_date_obj + timedelta(days=cycle_length)).strftime("%Y-%m-%d"),
                "ovulation": ovulation.strftime("%Y-%m-%d"),
                "fertile_start": (ovulation - timedelta(days=2)).strftime("%Y-%m-%d"),
                "fertile_end": (ovulation + timedelta(days=2)).strftime("%Y-%m-%d"),
                "last_period": last_date_obj.strftime("%Y-%m-%d"),
                "cycle_length": cycle_length
            }
        except: pass

    # Вытягиваем из базы циклы ТОЛЬКО текущего юзера
    all_cycles = db.query(models.Cycle).filter(models.Cycle.owner_id == user.id).all()

    return templates.TemplateResponse("text.html", {
        "request": request, "result": result, "all_cycles": all_cycles
    })

@app.post("/add_cycle/")
def add_cycle(request: Request, last_date_str: str = Form(...), cycle_length: int = Form(...), db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token: return RedirectResponse(url="/login_page", status_code=303)

    # Декодируем токен, чтобы понять, кому приписать этот цикл
    payload = jwt.decode(token.replace("Bearer ", ""), SECRET_KEY, algorithms=[ALGORITHM])
    user_email = payload.get("sub")
    user = db.query(models.User).filter(models.User.email == user_email).first()

    new_cycle = models.Cycle(
        last_period=last_date_str,
        cycle_length=cycle_length,
        owner_id=user.id # ПРИВЯЗКА К ТЕБЕ
    )
    db.add(new_cycle)
    db.commit()

    return RedirectResponse(url=f"/?last_date={last_date_str}&cycle_length={cycle_length}", status_code=303)