from fastapi import APIRouter
from app.api.v1 import auth, users, events, friendships, invitations

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(events.router, prefix="/events", tags=["Events"])
api_router.include_router(friendships.router, prefix="/friendships", tags=["Friendships"])
api_router.include_router(invitations.router, prefix="/invitations", tags=["Invitations"])
