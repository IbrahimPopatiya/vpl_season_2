
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
import os

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# --- Database setup (added) ---
DATABASE_URL = os.environ.get("DATABASE_URL", "postgres://ibrahim:kfFbLI2b9uKRatcDa9NAbZsips2tUtHR@dpg-d3hnfnp5pdvs73fdmoog-a:5432/VPL_SEASON_2")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Person(Base):
    __tablename__ = "people"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    category = Column(String)

Base.metadata.create_all(bind=engine)
# ------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/get_data")
async def get_data():
    db = SessionLocal()
    data = {"young": [], "kids": [], "elders": []}
    people = db.query(Person).all()
    for p in people:
        if p.category in data:
            data[p.category].append(p.name)
    db.close()
    return JSONResponse(data)


@app.post("/add")
async def add_person(name: str = Form(...), category: str = Form(...)):
    if name.strip():
        db = SessionLocal()
        new_person = Person(name=name.strip(), category=category)
        db.add(new_person)
        db.commit()
        db.close()
    return await get_data() 
