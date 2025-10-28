from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Friendship(Base):
    """
    Friendship model representing connections between users.

    This model handles both friend requests and established friendships.
    A friendship is bidirectional once accepted - both users are friends.

    Attributes:
        id: Primary key
        user_id: Foreign key to the user who initiated the friendship
        friend_id: Foreign key to the user who received the friendship request
        status: Current status (pending, accepted, rejected)
        created_at: Timestamp when the friend request was sent
        updated_at: Timestamp when the status was last changed
    """

    __tablename__ = "friendships"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    friend_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(20), default="pending", nullable=False)  # pending, accepted, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Ensure a user can't have duplicate friendship entries with another user
    __table_args__ = (
        UniqueConstraint("user_id", "friend_id", name="unique_friendship"),
    )

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="initiated_friendships")
    friend = relationship("User", foreign_keys=[friend_id], back_populates="received_friendships")

    def __repr__(self):
        return f"<Friendship(id={self.id}, user_id={self.user_id}, friend_id={self.friend_id}, status={self.status})>"
