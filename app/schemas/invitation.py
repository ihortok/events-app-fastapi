from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class EventInvitationBase(BaseModel):
    """Base event invitation schema."""
    pass


class EventInvitationCreate(BaseModel):
    """Schema for creating event invitations."""
    invitee_ids: List[int] = Field(..., min_length=1)


class EventInvitationResponse(BaseModel):
    """Schema for event invitation response."""
    id: int
    event_id: int
    invitee_id: int
    inviter_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InviteTokenCreate(BaseModel):
    """Schema for creating an invite token."""
    max_uses: Optional[int] = Field(None, gt=0)
    expire_hours: Optional[int] = Field(None, gt=0, le=720)  # Max 30 days


class InviteTokenResponse(BaseModel):
    """Schema for invite token response."""
    id: int
    token: str
    event_id: int
    creator_id: int
    expires_at: datetime
    max_uses: Optional[int]
    used_count: int
    is_active: bool
    created_at: datetime
    invite_url: Optional[str] = None  # Computed field for frontend

    model_config = ConfigDict(from_attributes=True)


class InviteTokenValidate(BaseModel):
    """Schema for validating an invite token."""
    token: str
    is_valid: bool
    event_id: Optional[int] = None
    event_title: Optional[str] = None
    creator_username: Optional[str] = None
    expires_at: Optional[datetime] = None
