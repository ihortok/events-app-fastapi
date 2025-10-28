from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """
    User model for authentication and profile management.

    Attributes:
        id: Primary key
        email: Unique email address
        username: Unique username
        hashed_password: Bcrypt hashed password
        full_name: Optional full name
        is_active: Whether the user account is active
        is_verified: Whether the user email is verified
        created_at: Timestamp of account creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_events = relationship("Event", back_populates="creator", cascade="all, delete-orphan")

    # Friendships where this user initiated the request
    initiated_friendships = relationship(
        "Friendship",
        foreign_keys="Friendship.user_id",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # Friendships where this user received the request
    received_friendships = relationship(
        "Friendship",
        foreign_keys="Friendship.friend_id",
        back_populates="friend",
        cascade="all, delete-orphan"
    )

    # Invitations sent by this user
    sent_invitations = relationship(
        "EventInvitation",
        foreign_keys="EventInvitation.inviter_id",
        back_populates="inviter",
        cascade="all, delete-orphan"
    )

    # Invitations received by this user
    received_invitations = relationship(
        "EventInvitation",
        foreign_keys="EventInvitation.invitee_id",
        back_populates="invitee",
        cascade="all, delete-orphan"
    )

    # Invite tokens created by this user
    invite_tokens = relationship(
        "InviteToken",
        back_populates="creator",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"
