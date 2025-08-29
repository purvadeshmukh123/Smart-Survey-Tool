# backend/routes/responses.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from database import SessionLocal, Response, Answer, Question

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class AnswerIn(BaseModel):
    question_id: int
    answer: str

class ResponseCreate(BaseModel):
    survey_id: int
    user_identifier: str
    answers: List[AnswerIn]

@router.post("/", summary="Submit a response")
def submit_response(payload: ResponseCreate, db: Session = Depends(get_db)):
    r = Response(survey_id=payload.survey_id, user_identifier=payload.user_identifier)
    db.add(r); db.commit(); db.refresh(r)
    for a in payload.answers:
        # optional: validate question belongs to survey
        q = db.query(Question).filter(Question.id == a.question_id).first()
        if not q: continue
        db.add(Answer(response_id=r.id, question_id=a.question_id, answer=a.answer))
    db.commit()
    return {"message": "Response submitted", "response_id": r.id}

@router.get("/survey/{survey_id}", summary="List responses for a survey")
def list_responses(survey_id: int, db: Session = Depends(get_db)):
    rs = db.query(Response).filter(Response.survey_id == survey_id).order_by(Response.submitted_at.desc()).all()
    out = []
    for r in rs:
        out.append({
            "id": r.id,
            "user_identifier": r.user_identifier,
            "submitted_at": r.submitted_at,
            "answers": [{"question_id": a.question_id, "answer": a.answer} for a in r.answers],
        })
    return out
