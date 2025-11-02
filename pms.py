from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timedelta
from fastapi.templating import Jinja2Templates
import random





app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def index(request:Request):
    last_date=request.query_params.get("last_date"," ")
    cycle_length=request.query_params.get("cycle_length","28")
    try:
        cycle_length=int(cycle_length)
    except:
        cycle_length=28
    result = {}
    advice=[
    "Eat chocolate. Cry. Repeat.",
    "Don’t text him. Seriously. Don’t.",
    "Buy something useless online. You deserve it.",
    "Scream into a pillow. Then punch it.",
    "You're not fat. You're full of rage.",
    "Say no to everything today. Just because.",
    "Bleed. Slay. Conquer.",
    "Take a nap or take a hostage. Your call.",
    "You're hormonal, not insane. (Probably.)",
    "Stay hydrated, bitch."
]
    random_advice=random.choice(advice)


    if last_date:
        try:
            last_date_obj = datetime.strptime(last_date, "%Y-%m-%d")
            next_period = last_date_obj + timedelta(days=cycle_length)
            ovulation = last_date_obj + timedelta(days=cycle_length // 2)
            fertile_start = last_date_obj + timedelta(days=(cycle_length // 2) - 2)
            fertile_end = last_date_obj + timedelta(days=(cycle_length // 2) + 2)

            result = {
                "next_period": next_period.strftime("%Y-%m-%d"),
                "ovulation": ovulation.strftime("%Y-%m-%d"),
                "fertile_start": fertile_start.strftime("%Y-%m-%d"),
                "fertile_end": fertile_end.strftime("%Y-%m-%d")
            }
        except Exception as e:
            result = {"error": str (e)}

    return templates.TemplateResponse("text.html", {
        "request": request,
        "result": result,
        "advice":random_advice
    })

