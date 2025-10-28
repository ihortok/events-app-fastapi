from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.api.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.friendship import Friendship
from app.models.invitation import EventInvitation, InviteToken
from app.schemas.invitation import (
    EventInvitationCreate,
    EventInvitationResponse,
    InviteTokenValidate
)
from app.utils.tokens import validate_invite_token

router = APIRouter()


@router.post("/events/{event_id}/invite", response_model=List[EventInvitationResponse], status_code=status.HTTP_201_CREATED)
def invite_friends_to_event(
    event_id: int,
    invitation_data: EventInvitationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Invite friends to an event.
    Can only invite users who are friends with the current user.

    Args:
        event_id: Event ID
        invitation_data: List of user IDs to invite
        current_user: Authenticated user
        db: Database session

    Returns:
        List of created invitations

    Raises:
        HTTPException: If event not found, user is not creator, or trying to invite non-friends
    """
    # Check if event exists
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    # Check if current user is the event creator
    if event.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the event creator can invite users"
        )

    # Get all accepted friendships
    friend_ids_query = db.query(Friendship.friend_id).filter(
        Friendship.user_id == current_user.id,
        Friendship.status == "accepted"
    ).union(
        db.query(Friendship.user_id).filter(
            Friendship.friend_id == current_user.id,
            Friendship.status == "accepted"
        )
    )

    friend_ids = {friend_id for (friend_id,) in friend_ids_query.all()}

    # Validate that all invitees are friends
    invalid_invitees = [invitee_id for invitee_id in invitation_data.invitee_ids if invitee_id not in friend_ids]

    if invalid_invitees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"You can only invite friends. User IDs {invalid_invitees} are not your friends"
        )

    # Create invitations
    created_invitations = []

    for invitee_id in invitation_data.invitee_ids:
        # Check if invitation already exists
        existing_invitation = db.query(EventInvitation).filter(
            EventInvitation.event_id == event_id,
            EventInvitation.invitee_id == invitee_id
        ).first()

        if existing_invitation:
            # Skip if already invited
            continue

        invitation = EventInvitation(
            event_id=event_id,
            invitee_id=invitee_id,
            inviter_id=current_user.id,
            status="pending"
        )

        db.add(invitation)
        created_invitations.append(invitation)

    db.commit()

    # Refresh all created invitations
    for invitation in created_invitations:
        db.refresh(invitation)

    return created_invitations


@router.get("", response_model=List[EventInvitationResponse])
def list_my_invitations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    status_filter: str = Query(None, description="Filter by status: pending, accepted, declined")
):
    """
    List all invitations received by the current user.

    Args:
        current_user: Authenticated user
        db: Database session
        status_filter: Optional status filter

    Returns:
        List of event invitations
    """
    query = db.query(EventInvitation).filter(EventInvitation.invitee_id == current_user.id)

    if status_filter:
        query = query.filter(EventInvitation.status == status_filter)

    invitations = query.all()

    return invitations


@router.post("/{invitation_id}/accept", response_model=EventInvitationResponse)
def accept_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Accept an event invitation.

    Args:
        invitation_id: Invitation ID
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated invitation

    Raises:
        HTTPException: If invitation not found or user is not the invitee
    """
    invitation = db.query(EventInvitation).filter(EventInvitation.id == invitation_id).first()

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitation not found"
        )

    if invitation.invitee_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only accept your own invitations"
        )

    if invitation.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This invitation has already been processed"
        )

    invitation.status = "accepted"
    db.commit()
    db.refresh(invitation)

    return invitation


@router.post("/{invitation_id}/decline", response_model=EventInvitationResponse)
def decline_invitation(
    invitation_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Decline an event invitation.

    Args:
        invitation_id: Invitation ID
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated invitation

    Raises:
        HTTPException: If invitation not found or user is not the invitee
    """
    invitation = db.query(EventInvitation).filter(EventInvitation.id == invitation_id).first()

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitation not found"
        )

    if invitation.invitee_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only decline your own invitations"
        )

    if invitation.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This invitation has already been processed"
        )

    invitation.status = "declined"
    db.commit()
    db.refresh(invitation)

    return invitation


@router.get("/validate-token/{token}", response_model=InviteTokenValidate)
def validate_token(
    token: str,
    db: Session = Depends(get_db)
):
    """
    Validate an invite token and return event details.
    This endpoint is public (no authentication required) so new users can view event details.

    Args:
        token: Invite token string
        db: Database session

    Returns:
        Token validation result with event details
    """
    invite_token = validate_invite_token(db, token)

    if not invite_token:
        return InviteTokenValidate(
            token=token,
            is_valid=False
        )

    # Get event details
    event = db.query(Event).filter(Event.id == invite_token.event_id).first()
    creator = db.query(User).filter(User.id == invite_token.creator_id).first()

    return InviteTokenValidate(
        token=token,
        is_valid=True,
        event_id=event.id if event else None,
        event_title=event.title if event else None,
        creator_username=creator.username if creator else None,
        expires_at=invite_token.expires_at
    )
