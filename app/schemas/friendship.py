from pydantic import BaseModel, Field, ConfigDict
from typing import List
from datetime import datetime


class FriendshipBase(BaseModel):
    """Base friendship schema."""
    pass


class FriendshipRequest(BaseModel):
    """Schema for sending a friend request."""
    friend_id: int = Field(..., gt=0)


class FriendshipResponse(BaseModel):
    """Schema for friendship response."""
    id: int
    user_id: int
    friend_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FriendListResponse(BaseModel):
    """Schema for listing friends."""
    friends: List[FriendshipResponse]
    total: int
