from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class EventInvitation(Base):
    """
    EventInvitation model for inviting users to events.

    Represents an invitation from one user to another for a specific event.
    Users can only invite their friends to events.

    Attributes:
        id: Primary key
        event_id: Foreign key to the event
        invitee_id: Foreign key to the user being invited
        inviter_id: Foreign key to the user sending the invitation
        status: Current status (pending, accepted, declined)
        created_at: Timestamp when invitation was sent
        updated_at: Timestamp when status was last changed
    """

    __tablename__ = "event_invitations"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    invitee_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    inviter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(20), default="pending", nullable=False)  # pending, accepted, declined
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Ensure a user can't be invited multiple times to the same event
    __table_args__ = (
        UniqueConstraint("event_id", "invitee_id", name="unique_event_invitation"),
    )

    # Relationships
    event = relationship("Event", back_populates="invitations")
    invitee = relationship("User", foreign_keys=[invitee_id], back_populates="received_invitations")
    inviter = relationship("User", foreign_keys=[inviter_id], back_populates="sent_invitations")

    def __repr__(self):
        return f"<EventInvitation(id={self.id}, event_id={self.event_id}, invitee_id={self.invitee_id}, status={self.status})>"


class InviteToken(Base):
    """
    InviteToken model for generating shareable invite URLs for events.

    When a user has no friends, they can generate an invite URL.
    New users who register via this URL automatically become friends
    with the event creator and receive an invitation to the event.

    Attributes:
        id: Primary key
        token: Unique token string (UUID)
        event_id: Foreign key to the event
        creator_id: Foreign key to the user who created the token
        expires_at: Expiration timestamp
        max_uses: Maximum number of times the token can be used (None = unlimited)
        used_count: Number of times the token has been used
        is_active: Whether the token is still active
        created_at: Timestamp when token was created
    """

    __tablename__ = "invite_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(100), unique=True, index=True, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    max_uses = Column(Integer, nullable=True)  # None means unlimited
    used_count = Column(Integer, default=0)
    is_active = Column(String(20), default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="invite_tokens")
    creator = relationship("User", back_populates="invite_tokens")

    def __repr__(self):
        return f"<InviteToken(id={self.id}, token={self.token}, event_id={self.event_id}, used={self.used_count})>"

    def is_valid(self) -> bool:
        """Check if the token is still valid for use."""
        if not self.is_active:
            return False
        if self.expires_at < datetime.utcnow():
            return False
        if self.max_uses is not None and self.used_count >= self.max_uses:
            return False
        return True
