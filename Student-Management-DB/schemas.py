from pydantic import BaseModel, EmailStr, field_validator


class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    age: int
    course: str

    @field_validator("age")
    @classmethod
    def age_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Age must be a positive integer")
        return v

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Name must not be empty")
        return v.strip()

    @field_validator("course")
    @classmethod
    def course_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Course must not be empty")
        return v.strip()


class StudentUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    age: int | None = None
    course: str | None = None

    @field_validator("age")
    @classmethod
    def age_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Age must be a positive integer")
        return v


class StudentResponse(BaseModel):
    id: int
    name: str
    email: str
    age: int
    course: str

    model_config = {"from_attributes": True}
