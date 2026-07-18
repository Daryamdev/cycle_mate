import os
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

# Dynamic paths setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = "secretkey"
ALGORITHM = "HS256"

print("Starting the application...")
models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Navigation routes
@app.get("/login_page", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register_page", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# Authorization routes
@app.post("/register/")
def register_user(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if user:
        return RedirectResponse(url="/register_page?error=exists", status_code=303)
    
    hashed_pwd = get_password_hash(password)
    new_user = models.User(email=email, hashed_password=hashed_pwd)
    db.add(new_user)
    db.commit()
    return RedirectResponse(url="/login_page", status_code=303)

@app.post("/login")
def login(response: Response, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return RedirectResponse(url="/login_page?error=wrong", status_code=303)
    
    access_token = create_access_token(data={"sub": user.email}, expires_delta=timedelta(minutes=60))
    res = RedirectResponse(url="/", status_code=303)
    # Store clean token without any 'Bearer' space garbage
    res.set_cookie(key="access_token", value=access_token, httponly=True)
    return res

@app.get("/logout")
async def logout():
    res = RedirectResponse(url="/login_page", status_code=303)
    res.delete_cookie("access_token")
    return res

# Main dashboard route
@app.get("/", response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login_page", status_code=303)

    try:
        token_clean = token.replace("Bearer ", "")
        payload = jwt.decode(token_clean, SECRET_KEY, algorithms=[ALGORITHM])
        user_email = payload.get("sub")
    except Exception as e:
        print(f"🚨 Token decode error: {e}")
        res = RedirectResponse(url="/login_page", status_code=303)
        res.delete_cookie("access_token")
        return res

    user = db.query(models.User).filter(models.User.email == user_email).first()
    
    # Force kick ghost users from deleted database
    if user is None:
        print("⚠️ Ghost user detected! Clearing fake cookies and redirecting to register.")
        res = RedirectResponse(url="/register_page", status_code=303)
        res.delete_cookie("access_token")
        return res

    last_date = request.query_params.get("last_date", "")
    cycle_length_str = request.query_params.get("cycle_length", "28")
    
    try:
        cycle_length = int(cycle_length_str)
    except:
        cycle_length = 28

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
        except Exception as e:
            print(f"🚨 Calculation parse error: {e}")

    all_cycles = db.query(models.Cycle).filter(models.Cycle.owner_id == user.id).all()

    return templates.TemplateResponse("text.html", {
        "request": request,
        "result": result,
        "all_cycles": all_cycles,
    })

@app.post("/add_cycle/")
def add_cycle(request: Request, last_date_str: str = Form(...), cycle_length: int = Form(...), db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login_page", status_code=303)

    try:
        token_clean = token.replace("Bearer ", "")
        payload = jwt.decode(token_clean, SECRET_KEY, algorithms=[ALGORITHM])
        user_email = payload.get("sub")
        user = db.query(models.User).filter(models.User.email == user_email).first()

        if user:
            new_cycle = models.Cycle(
                last_period=last_date_str,
                cycle_length=cycle_length,
                owner_id=user.id
            )
            db.add(new_cycle)
            db.commit()
            # Redirect back to index with params to trigger dynamic math visualization
            return RedirectResponse(url=f"/?last_date={last_date_str}&cycle_length={cycle_length}", status_code=303)
    except Exception as e:
        print(f"🚨 Add cycle crash: {e}")
        
    return RedirectResponse(url="/login_page", status_code=303)