from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import auth, dashboard, surveys, responses, users

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # lock down later
     
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth")
app.include_router(dashboard.router, prefix="/dashboard")
app.include_router(surveys.router, prefix="/surveys")
app.include_router(responses.router, prefix="/responses")
app.include_router(users.router, prefix="/users")

@app.get("/")
def root():
    return {"message": "Smart Survey Tool Backend Running 🚀"}
