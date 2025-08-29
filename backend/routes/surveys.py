# backend/routes/surveys.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from database import SessionLocal, Survey, Question

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- Schemas ----------
class QuestionIn(BaseModel):
    question_text: str
    type: str             # "MCQ" | "text" | "rating" | "yes/no"
    options: Optional[str] = None  # JSON string or comma separated

class SurveyCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    status: Optional[str] = "draft"
    questions: List[QuestionIn] = []

class SurveyUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

# ---------- Routes ----------
@router.post("/", summary="Create a survey")
def create_survey(payload: SurveyCreate, db: Session = Depends(get_db)):
    s = Survey(title=payload.title, description=payload.description, status=payload.status)
    db.add(s); db.commit(); db.refresh(s)
    for q in payload.questions:
        db.add(Question(survey_id=s.id, question_text=q.question_text, type=q.type, options=q.options))
    db.commit()
    return {"id": s.id, "message": "Survey created"}

@router.get("/", summary="List surveys")
def list_surveys(db: Session = Depends(get_db)):
    surveys = db.query(Survey).order_by(Survey.created_at.desc()).all()
    out = []
    for s in surveys:
        out.append({
            "id": s.id,
            "title": s.title,
            "description": s.description,
            "status": s.status,
            "created_at": s.created_at,
        })
    return out

@router.get("/{survey_id}", summary="Get a survey with questions")
def get_survey(survey_id: int, db: Session = Depends(get_db)):
    s = db.query(Survey).filter(Survey.id == survey_id).first()
    if not s: raise HTTPException(404, "Survey not found")
    return {
        "id": s.id,
        "title": s.title,
        "description": s.description,
        "status": s.status,
        "questions": [
            {"id": q.id, "question_text": q.question_text, "type": q.type, "options": q.options}
            for q in s.questions
        ],
    }

@router.patch("/{survey_id}", summary="Update title/desc/status")
def update_survey(survey_id: int, payload: SurveyUpdate, db: Session = Depends(get_db)):
    s = db.query(Survey).filter(Survey.id == survey_id).first()
    if not s: raise HTTPException(404, "Survey not found")
    if payload.title is not None: s.title = payload.title
    if payload.description is not None: s.description = payload.description
    if payload.status is not None: s.status = payload.status
    db.commit()
    return {"message": "Updated"}

@router.delete("/{survey_id}", summary="Delete survey (and questions)")
def delete_survey(survey_id: int, db: Session = Depends(get_db)):
    s = db.query(Survey).filter(Survey.id == survey_id).first()
    if not s: raise HTTPException(404, "Survey not found")
    db.delete(s); db.commit()
    return {"message": "Deleted"}
