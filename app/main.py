import os

from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import Base
from app.database import engine
from app.database import get_db
from app.models import Student

Base.metadata.create_all(bind=engine)

app = FastAPI()


class StudentCreate(BaseModel):
    name: str
    reg_no: str
    department: str


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "db": "connected",
        "student": "2212259"
    }


@app.post("/students")
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(Student)
        .filter(Student.reg_no == student.reg_no)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student already exists"
        )

    new_student = Student(
        name=student.name,
        reg_no=student.reg_no,
        department=student.department
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


@app.get("/students")
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


@app.get("/students/{reg_no}")
def get_student(reg_no: str, db: Session = Depends(get_db)):
    student = (
        db.query(Student)
        .filter(Student.reg_no == reg_no)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student
