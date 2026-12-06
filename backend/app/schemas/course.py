from pydantic import BaseModel, Field
from datetime import datetime


class CourseCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    course_code: str = Field(min_length=2, max_length=30)
    description: str | None = None


class CourseResponse(BaseModel):
    id: int
    title: str
    course_code: str
    description: str | None
    created_at: datetime

    class Config:
        from_attributes = True