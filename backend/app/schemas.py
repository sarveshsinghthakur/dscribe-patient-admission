from datetime import date, datetime
from zoneinfo import ZoneInfo
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal

GENDER = ["Female", "Male", "Other"]
WARD = ["General Ward", "ICU", "Pediatrics", "Private Ward", "Maternity"]
DEPARTMENT = ["Cardiology", "General Medicine", "Neurology", "Orthopedics", "Pediatrics"]
DOCTOR = ["Dr. Aarav Mehta", "Dr. Anaya Shah", "Dr. Kabir Rao", "Dr. Maya Patel", "Dr. Riya Nair"]
STATUS = ["Admitted", "Discharged"]

def today_ist():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()

class PatientInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(strict=True, ge=0, le=120)
    gender: Literal["Female", "Male", "Other"]
    ward: Literal["General Ward", "ICU", "Pediatrics", "Private Ward", "Maternity"]
    department: Literal["Cardiology", "General Medicine", "Neurology", "Orthopedics", "Pediatrics"]
    doctor: Literal["Dr. Aarav Mehta", "Dr. Anaya Shah", "Dr. Kabir Rao", "Dr. Maya Patel", "Dr. Riya Nair"]
    admission_date: date
    status: Literal["Admitted", "Discharged"]

    @field_validator("name")
    @classmethod
    def name_letters_only(cls, value):
        value = " ".join(value.split())
        if not value:
            raise ValueError("Name is required.")
        if not all(ch.isalpha() or ch == " " for ch in value):
            raise ValueError("Use letters and spaces only.")
        return value

    @field_validator("admission_date")
    @classmethod
    def date_not_future(cls, value):
        if value > today_ist():
            raise ValueError("Admission date cannot be in the future.")
        return value

class PatientOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    age: int
    gender: str
    ward: str
    department: str
    doctor: str
    admission_date: date
    status: str
