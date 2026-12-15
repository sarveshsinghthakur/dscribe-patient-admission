from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from .database import Base, make_engine, make_sessions
from .models import Patient
from .schemas import PatientInput, PatientOutput, today_ist, GENDER, WARD, DEPARTMENT, DOCTOR, STATUS

OPTIONS = {"genders": GENDER, "wards": WARD, "departments": DEPARTMENT, "doctors": DOCTOR, "statuses": STATUS}

def _seed(session: Session):
    if session.scalar(select(func.count()).select_from(Patient)):
        return
    day = today_ist()
    records = [
        Patient(name="Aarav Sharma", age=42, gender="Male", ward="General Ward", department="Cardiology", doctor="Dr. Maya Patel", admission_date=day-timedelta(days=1), status="Admitted"),
        Patient(name="Meera Iyer", age=31, gender="Female", ward="Private Ward", department="General Medicine", doctor="Dr. Anaya Shah", admission_date=day-timedelta(days=2), status="Admitted"),
        Patient(name="Kabir Das", age=67, gender="Male", ward="ICU", department="Neurology", doctor="Dr. Aarav Mehta", admission_date=day-timedelta(days=3), status="Admitted"),
        Patient(name="Anika Rao", age=8, gender="Female", ward="Pediatrics", department="Pediatrics", doctor="Dr. Kabir Rao", admission_date=day-timedelta(days=4), status="Discharged"),
        Patient(name="Rohan Sen", age=54, gender="Other", ward="Maternity", department="Orthopedics", doctor="Dr. Riya Nair", admission_date=day-timedelta(days=5), status="Admitted"),
    ]
    session.add_all(records)
    session.commit()

def _message(err: dict[str, Any]) -> str:
    loc = err.get("loc", [])
    field, kind = (str(loc[-1]), err.get("type", "")) if loc else ("", err.get("type", ""))
    message = err.get("msg", "Invalid value.").removeprefix("Value error, ")
    if kind == "missing": return "This field is required."
    if field == "name": return "Name is required." if kind == "string_too_short" else message
    if field == "age":
        if kind in {"int_type", "int_parsing"}: return "Age must be a whole number from 0 to 120."
        if kind in {"greater_than_equal", "less_than_equal"}: return "Age must be between 0 and 120."
    if field in {"gender", "ward", "department", "doctor", "status"}: return "Choose a valid option from the list."
    if field == "admission_date":
        if "future" in message.lower(): return "Admission date cannot be in the future."
        return "Enter a valid admission date."
    return message

def create_app(database_url=None, *, seed_demo=True):
    engine = make_engine(database_url)
    sessions = make_sessions(engine)
    def ensure_db():
        Base.metadata.create_all(bind=engine)
        if seed_demo:
            with sessions() as session: _seed(session)
    # Eager, idempotent init: safe for serverless (lifespan may not run) and
    # for TestClient (lifespan also calls it; create_all/seed-guard are no-ops then).
    ensure_db()
    @asynccontextmanager
    async def lifespan(app):
        ensure_db()
        yield
        engine.dispose()
    app = FastAPI(title="Patient Admission API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.sessions = sessions
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        fields = {}
        for err in exc.errors():
            loc = err.get("loc", [])
            fields[str(loc[-1]) if loc else "request"] = _message(err)
        return JSONResponse(status_code=422, content={"error": "Please check the highlighted fields.", "fields": fields})
    @app.get("/api/health")
    def health(): return {"status": "ok"}
    @app.get("/api/config")
    def config(): return OPTIONS
    @app.get("/api/patients", response_model=list[PatientOutput])
    def list_patients(search: str = Query("", max_length=120), ward: str | None = None, department: str | None = None, doctor: str | None = None, status: str | None = None):
        allowed = {"ward": WARD, "department": DEPARTMENT, "doctor": DOCTOR, "status": STATUS}
        for key, value in (("ward", ward), ("department", department), ("doctor", doctor), ("status", status)):
            if value is not None and value not in allowed[key]:
                raise HTTPException(422, detail={"error": f"Invalid {key} filter.", "field": key})
        stmt = select(Patient)
        if search.strip(): stmt = stmt.where(func.lower(Patient.name).contains(search.strip().lower()))
        if ward: stmt = stmt.where(Patient.ward == ward)
        if department: stmt = stmt.where(Patient.department == department)
        if doctor: stmt = stmt.where(Patient.doctor == doctor)
        if status: stmt = stmt.where(Patient.status == status)
        with sessions() as session: return session.scalars(stmt.order_by(Patient.admission_date.desc(), Patient.id.desc())).all()
    @app.post("/api/patients", response_model=PatientOutput, status_code=201)
    def create_patient(data: PatientInput):
        with sessions() as session:
            record = Patient(**data.model_dump())
            session.add(record); session.commit(); session.refresh(record)
            return record
    @app.put("/api/patients/{patient_id}", response_model=PatientOutput)
    def update_patient(patient_id: int, data: PatientInput):
        with sessions() as session:
            record = session.get(Patient, patient_id)
            if record is None: raise HTTPException(404, detail="Patient not found.")
            for key, value in data.model_dump().items(): setattr(record, key, value)
            session.commit(); session.refresh(record)
            return record
    @app.patch("/api/patients/{patient_id}/discharge", response_model=PatientOutput)
    def discharge_patient(patient_id: int):
        with sessions() as session:
            record = session.get(Patient, patient_id)
            if record is None: raise HTTPException(404, detail="Patient not found.")
            record.status = "Discharged"; session.commit(); session.refresh(record)
            return record
    @app.delete("/api/patients/{patient_id}")
    def delete_patient(patient_id: int):
        with sessions() as session:
            record = session.get(Patient, patient_id)
            if record is None: raise HTTPException(404, detail="Patient not found.")
            session.delete(record); session.commit()
            return {"message": "Patient deleted."}
    static_dir = Path(__file__).parent / "static"
    if static_dir.is_dir(): app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")
    return app

app = create_app()
