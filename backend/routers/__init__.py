from backend.routers.auth import router as auth_router
from backend.routers.complaints import router as complaints_router
from backend.routers.admin import router as admin_router
from backend.routers.staff import router as staff_router
from backend.routers.dashboard import router as dashboard_router

__all__ = ["auth_router", "complaints_router", "admin_router", "staff_router", "dashboard_router"]
