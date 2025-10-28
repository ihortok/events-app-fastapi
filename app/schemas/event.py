from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class EventBase(BaseModel):
    """Base event schema with common fields."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=500)
    start_time: datetime
    end_time: Optional[datetime] = None


class EventCreate(EventBase):
    """Schema for creating a new event."""
    pass


class EventUpdate(BaseModel):
    """Schema for updating an event."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    location: Optional[str] = Field(None, max_length=500)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class EventResponse(EventBase):
    """Schema for event response."""
    id: int
    creator_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventListResponse(BaseModel):
    """Schema for listing multiple events."""
    events: List[EventResponse]
    total: int
