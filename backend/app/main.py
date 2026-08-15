from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.database.connection import engine, Base
from app.routes import auth, patients, doctors, triage, appointments, medicines, followups, dashboard, notifications
from app.routes import ai as ai_routes

def create_tables():
    Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered rural healthcare triage and coordination platform for India",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api")
app.include_router(patients.router, prefix="/api")
app.include_router(doctors.router, prefix="/api")
app.include_router(triage.router, prefix="/api")
app.include_router(appointments.router, prefix="/api")
app.include_router(medicines.router, prefix="/api")
app.include_router(followups.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(ai_routes.router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    create_tables()
    # Run seed if DB is empty
    from app.database.connection import SessionLocal
    from app.models.user import User
    db = SessionLocal()
    try:
        count = db.query(User).count()
        if count == 0:
            from app.database.seed import run_seed
            run_seed(db)
    finally:
        db.close()


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": "1.0.0"}
