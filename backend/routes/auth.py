from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, Admin, OTP
from passlib.context import CryptContext
from pydantic import BaseModel
import random, datetime, jwt
from utils.email import send_email   # ✅ import the helper we created

# --- Router setup ---
router = APIRouter()

# --- Security setup ---
SECRET_KEY = "your_secret_key"   # change later
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- DB Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Request Schemas ---
class SignupRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str

class VerifyOTPRequest(BaseModel):
    email: str
    otp: str

# ---------------- Routes ----------------

# --- Signup ---
@router.post("/signup")
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(Admin).filter(Admin.email == request.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = pwd_context.hash(request.password)
    new_admin = Admin(email=request.email, password=hashed_pw, verified=False)
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return {"message": "Account created successfully!"}

# --- Login (Request OTP) ---
@router.post("/login/request-otp")
def login_request(request: LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.email == request.email).first()
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    otp_code = str(random.randint(100000, 999999))
    expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=5)

    otp_entry = OTP(admin_id=admin.id, code=otp_code, expires_at=expiry, used=False)
    db.add(otp_entry)
    db.commit()

    # ✅ Send OTP via Gmail
    try:
        send_email(
            to_email=admin.email,
            subject="Your Smart Survey Tool OTP",
            body=f"Your OTP is: {otp_code}\nIt will expire in 5 minutes."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending OTP email: {str(e)}")

    return {"message": "OTP sent successfully to your email!"}

# --- Verify OTP ---
@router.post("/login/verify-otp")
def verify_otp(request: VerifyOTPRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.email == request.email).first()
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")

    otp_entry = db.query(OTP).filter(
        OTP.admin_id == admin.id, OTP.code == request.otp, OTP.used == False
    ).first()

    if not otp_entry:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    if otp_entry.expires_at < datetime.datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")

    otp_entry.used = True
    admin.verified = True
    db.commit()

    token = jwt.encode({"sub": admin.email}, SECRET_KEY, algorithm=ALGORITHM)
    return {"message": "Login successful", "token": token}
