from fastapi import APIRouter
# from app.api.v1 import auth, users, projects
# Import modules as they are created

api_router = APIRouter()

# Placeholder routes until modules are built
@api_router.get("/status")
async def status():
    return {"status": "ok", "service": "Krtrim Solar Core Backend"}

from . import auth

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
from . import projects
from . import bids
from . import steps
from . import cleaning
from . import stats
from . import leads
from . import notifications
from . import settings
from . import users
from . import vendor

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(vendor.router, prefix="/vendor", tags=["vendor"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(bids.router, prefix="/bids", tags=["bids"])
api_router.include_router(steps.router, prefix="/steps", tags=["steps"])
api_router.include_router(cleaning.router, prefix="/cleaning", tags=["cleaning"])
api_router.include_router(stats.router, prefix="/stats", tags=["stats"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
