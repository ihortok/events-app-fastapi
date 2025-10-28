import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from app.models.invitation import InviteToken
from app.core.config import settings


def generate_invite_token() -> str:
    """
    Generate a secure random token for invite URLs.

    Returns:
        A URL-safe random token string
    """
    return secrets.token_urlsafe(32)


def create_invite_token(
    db: Session,
    event_id: int,
    creator_id: int,
    max_uses: Optional[int] = None,
    expire_hours: Optional[int] = None
) -> InviteToken:
    """
    Create a new invite token for an event.

    Args:
        db: Database session
        event_id: ID of the event
        creator_id: ID of the user creating the token
        max_uses: Maximum number of uses (None for unlimited)
        expire_hours: Hours until expiration (defaults to config value)

    Returns:
        The created InviteToken instance
    """
    token_string = generate_invite_token()

    if expire_hours is None:
        expire_hours = settings.INVITE_TOKEN_EXPIRE_HOURS

    expires_at = datetime.utcnow() + timedelta(hours=expire_hours)

    invite_token = InviteToken(
        token=token_string,
        event_id=event_id,
        creator_id=creator_id,
        expires_at=expires_at,
        max_uses=max_uses,
        used_count=0,
        is_active=True
    )

    db.add(invite_token)
    db.commit()
    db.refresh(invite_token)

    return invite_token


def validate_invite_token(db: Session, token: str) -> Optional[InviteToken]:
    """
    Validate and retrieve an invite token.

    Args:
        db: Database session
        token: Token string to validate

    Returns:
        InviteToken if valid, None otherwise
    """
    invite_token = db.query(InviteToken).filter(InviteToken.token == token).first()

    if not invite_token:
        return None

    if not invite_token.is_valid():
        return None

    return invite_token


def increment_token_usage(db: Session, token_id: int) -> None:
    """
    Increment the usage count of an invite token.

    Args:
        db: Database session
        token_id: ID of the token to increment
    """
    invite_token = db.query(InviteToken).filter(InviteToken.id == token_id).first()
    if invite_token:
        invite_token.used_count += 1
        db.commit()
