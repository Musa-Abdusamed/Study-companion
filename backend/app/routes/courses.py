from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.course import Course
from backend.app.schemas.course import CourseCreate, CourseResponse
from backend.app.dependencies import (
    get_current_user,
    admin_required
)


router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


@router.post(
    "/",
    response_model=CourseResponse,
    status_code=201
)
def create_course(
    data: CourseCreate,
    db: Session = Depends(get_db),
    admin=Depends(admin_required)
):

    course_code = data.course_code.strip().upper()

    existing = db.query(Course).filter(
        Course.course_code == course_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Course code already exists"
        )

    course = Course(
        title=data.title.strip(),
        course_code=course_code,
        description=data.description
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return course


@router.get(
    "/",
    response_model=list[CourseResponse]
)
def list_courses(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return db.query(Course).order_by(Course.id.desc()).all()


@router.get(
    "/{course_id}",
    response_model=CourseResponse
)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    course = db.query(Course).filter(
        Course.id == course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    return course