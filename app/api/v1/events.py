from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.api.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.invitation import EventInvitation, InviteToken
from app.schemas.event import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.schemas.invitation import InviteTokenCreate, InviteTokenResponse
from app.utils.tokens import create_invite_token

router = APIRouter()


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new event.

    Args:
        event_data: Event creation data
        current_user: Authenticated user
        db: Database session

    Returns:
        Created event object
    """
    new_event = Event(
        title=event_data.title,
        description=event_data.description,
        location=event_data.location,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        creator_id=current_user.id
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


@router.get("", response_model=EventListResponse)
def list_events(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    List all events for the current user (created + invited).

    Args:
        current_user: Authenticated user
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of events
    """
    # Get events created by user
    created_events = db.query(Event).filter(Event.creator_id == current_user.id).all()

    # Get events user is invited to (accepted invitations)
    invited_event_ids = db.query(EventInvitation.event_id).filter(
        EventInvitation.invitee_id == current_user.id,
        EventInvitation.status == "accepted"
    ).all()

    invited_event_ids = [event_id for (event_id,) in invited_event_ids]

    invited_events = db.query(Event).filter(Event.id.in_(invited_event_ids)).all() if invited_event_ids else []

    # Combine and deduplicate
    all_events = {event.id: event for event in created_events + invited_events}
    events_list = list(all_events.values())

    # Apply pagination
    events_list = events_list[skip:skip + limit]

    return {
        "events": events_list,
        "total": len(all_events)
    }


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get event details by ID.

    Args:
        event_id: Event ID
        current_user: Authenticated user
        db: Database session

    Returns:
        Event details

    Raises:
        HTTPException: If event not found or user doesn't have access
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Check if user has access (creator or invited)
    is_creator = event.creator_id == current_user.id
    is_invited = db.query(EventInvitation).filter(
        EventInvitation.event_id == event_id,
        EventInvitation.invitee_id == current_user.id,
        EventInvitation.status == "accepted"
    ).first() is not None

    if not (is_creator or is_invited):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this event"
        )

    return event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_update: EventUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update an event (creator only).

    Args:
        event_id: Event ID
        event_update: Fields to update
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated event

    Raises:
        HTTPException: If event not found or user is not the creator
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    if event.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the event creator can update this event"
        )

    # Update fields if provided
    if event_update.title is not None:
        event.title = event_update.title
    if event_update.description is not None:
        event.description = event_update.description
    if event_update.location is not None:
        event.location = event_update.location
    if event_update.start_time is not None:
        event.start_time = event_update.start_time
    if event_update.end_time is not None:
        event.end_time = event_update.end_time

    db.commit()
    db.refresh(event)

    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete an event (creator only).

    Args:
        event_id: Event ID
        current_user: Authenticated user
        db: Database session

    Raises:
        HTTPException: If event not found or user is not the creator
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    if event.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the event creator can delete this event"
        )

    db.delete(event)
    db.commit()

    return None


@router.post("/{event_id}/invite-tokens", response_model=InviteTokenResponse, status_code=status.HTTP_201_CREATED)
def generate_event_invite_token(
    event_id: int,
    token_data: InviteTokenCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate an invite token for an event (creator only).

    Args:
        event_id: Event ID
        token_data: Token creation parameters
        current_user: Authenticated user
        db: Database session

    Returns:
        Created invite token

    Raises:
        HTTPException: If event not found or user is not the creator
    """
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    if event.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the event creator can generate invite tokens"
        )

    # Create invite token
    invite_token = create_invite_token(
        db=db,
        event_id=event_id,
        creator_id=current_user.id,
        max_uses=token_data.max_uses,
        expire_hours=token_data.expire_hours
    )

    return invite_token
