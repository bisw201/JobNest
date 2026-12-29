
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

from app.routers import (
    candidate,
    users,
    employer,
    job_posting,
    job_application,
    saved_job,
    notification,
    admin,
)


# Project root: D:\Jobnest\backend
BASE_DIR = Path(__file__).resolve().parent.parent

# Official locally installed Swagger UI assets
SWAGGER_UI_DIR = BASE_DIR / "node_modules" / "swagger-ui-dist"


app = FastAPI(
    title="Jobnest",
    description="A job portal backend",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve Swagger UI assets locally
app.mount(
    "/static",
    StaticFiles(directory=str(SWAGGER_UI_DIR)),
    name="static",
)


# API routers
app.include_router(candidate.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(employer.router, prefix="/api/v1")
app.include_router(job_posting.router, prefix="/api/v1")
app.include_router(job_application.router, prefix="/api/v1")
app.include_router(saved_job.router, prefix="/api/v1")
app.include_router(notification.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/", tags=["General"])
def home():
    return {"message": "Welcome to jobnest API!"}


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "healthy"}


# Custom Swagger documentation
@app.get("/docs", include_in_schema=False)
def custom_swagger_ui():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI",
        swagger_js_url="/static/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui.css",
        swagger_favicon_url="/static/favicon-32x32.png",
    )
