from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_session, Survey, Response, Admin
from datetime import datetime, timedelta

router = APIRouter(tags=["dashboard"])

# ---------------- STATS ----------------
@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_session)):
    total_surveys = db.query(Survey).count()
    total_responses = db.query(Response).count()
    total_users = db.query(Admin).count()

    completion_rate = int((total_responses / total_surveys) * 100) if total_surveys else 0

    return {
        "surveys": {"total": total_surveys},
        "responses": total_responses,
        "users": total_users,
        "completionRate": completion_rate,
    }

# ---------------- RECENT SURVEYS ----------------
@router.get("/recent-surveys")
def recent_surveys(db: Session = Depends(get_session)):
    surveys = db.query(Survey).order_by(Survey.created_at.desc()).limit(5).all()
    data = []
    for s in surveys:
        data.append({
            "title": s.title,
            "created_at": s.created_at.isoformat(),
            "responses": len(s.responses),
            "status": s.status
        })
    return data

# ---------------- RESPONSES TREND ----------------
@router.get("/responses-trend")
def responses_trend(db: Session = Depends(get_session)):
    today = datetime.utcnow().date()
    trend = []
    for i in range(7):
        day = today - timedelta(days=i)
        count = db.query(Response).filter(
            Response.submitted_at >= datetime.combine(day, datetime.min.time()),
            Response.submitted_at <= datetime.combine(day, datetime.max.time())
        ).count()
        trend.append({"date": day.isoformat(), "count": count})
    trend.reverse()
    return trend
