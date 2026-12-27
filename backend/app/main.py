from fastapi import FastAPI
from app.routers import candidate, users, employer, job_posting, job_application, saved_job, notification, admin

app = FastAPI(
    title="Jobnest",
    description="A job portal backend",
    version="1.0.0",
    )


app.include_router(
    candidate.router,
    prefix="/api/v1",
)

app.include_router(
    users.router,
    prefix="/api/v1",
)

app.include_router(
    employer.router,
    prefix="/api/v1",
)

app.include_router(
    job_posting.router,
    prefix="/api/v1",
)

app.include_router(
    job_application.router,
    prefix="/api/v1",
)

app.include_router(
    saved_job.router,
    prefix="/api/v1",
)

app.include_router(
    notification.router,
    prefix="/api/v1"
)

app.include_router(
    admin.router,
    prefix="/api/v1"
)

@app.get("/")
def home():
    return {
        "message" : "Welcome to jobnest API!"
    }


@app.get("/health")
def health_check():
    return {
        "status" : "healthy"
    }