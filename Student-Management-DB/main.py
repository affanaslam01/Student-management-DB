from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
from database import engine, get_db

# Create all tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Management System",
    description="A REST API for managing students using FastAPI + SQLAlchemy + SQLite",
    version="1.0.0",
)


# ──────────────────────────────────────────────
# 1. CREATE Student
# ──────────────────────────────────────────────
@app.post(
    "/create-student/",
    response_model=schemas.StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new student",
)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db)):
    # Check for duplicate email
    existing = db.query(models.Student).filter(models.Student.email == student.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{student.email}' is already registered.",
        )

    new_student = models.Student(
        name=student.name,
        email=student.email,
        age=student.age,
        course=student.course,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


# ──────────────────────────────────────────────
# 2. GET ALL Students
# ──────────────────────────────────────────────
@app.get(
    "/students-all/",
    response_model=List[schemas.StudentResponse],
    summary="Retrieve all students",
)
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(models.Student).all()
    return students


# ──────────────────────────────────────────────
# 3. GET Single Student by ID
# ──────────────────────────────────────────────
@app.get(
    "/student/{id}",
    response_model=schemas.StudentResponse,
    summary="Retrieve a single student by ID",
)
def get_student(id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {id} not found.",
        )
    return student


# ──────────────────────────────────────────────
# 4. UPDATE Student by ID
# ──────────────────────────────────────────────
@app.put(
    "/update-students/{id}",
    response_model=schemas.StudentResponse,
    summary="Update a student by ID",
)
def update_student(id: int, updates: schemas.StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {id} not found.",
        )

    # Check new email uniqueness if being updated
    if updates.email and updates.email != student.email:
        email_taken = db.query(models.Student).filter(models.Student.email == updates.email).first()
        if email_taken:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{updates.email}' is already in use by another student.",
            )

    # Apply only the provided fields
    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student


# ──────────────────────────────────────────────
# 5. DELETE Student by ID
# ──────────────────────────────────────────────
@app.delete(
    "/delete-students/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a student by ID",
)
def delete_student(id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {id} not found.",
        )
    db.delete(student)
    db.commit()
    return {"message": f"Student with id {id} has been deleted successfully."}
