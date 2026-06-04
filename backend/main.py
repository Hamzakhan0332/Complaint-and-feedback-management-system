import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.database import engine, Base
from backend.routers import auth_router, complaints_router, admin_router, staff_router, dashboard_router
from backend.middleware.auth_middleware import RequestLoggerMiddleware

# Auto-generate tables on app spin-up if the user relies on SQLite or lacks DB structures
try:
    import backend.models # Ensure all models are imported so Base knows them
    Base.metadata.create_all(bind=engine)
    print("[SUCCESS] Database tables auto-initialized.")
except Exception as e:
    print(f"[WARNING] Dynamic database table initialization failed. Details: {e}")

app = FastAPI(
    title="Complaint & Feedback Management System",
    description="FastAPI Backend Engine to drive ticket lifecycles, user authentication, remarks, and dashboard metrics.",
    version="1.0.0"
)

# Add CORS capabilities to allow cross-origin requests from independent HTML frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom request logger diagnostics
app.add_middleware(RequestLoggerMiddleware)


if not os.path.exists(upload_dir):
    os.makedirs(upload_dir)
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

# Attach all blueprints / API routers
app.include_router(auth_router)
app.include_router(complaints_router)
app.include_router(admin_router)
app.include_router(staff_router)
app.include_router(dashboard_router)

@app.get("/")
def health_check():
    """Basic service health check and router index."""
    return {
        "status": "active",
        "app": "Complaint & Feedback Management System API",
        "docs_url": "/docs"
    }
