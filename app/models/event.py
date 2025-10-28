from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Event(Base):
    """
    Event model representing an event that users can create and attend.

    Attributes:
        id: Primary key
        title: Event title
        description: Detailed event description
        location: Event location/venue
        start_time: Event start date and time
        end_time: Event end date and time
        creator_id: Foreign key to the user who created the event
        created_at: Timestamp of event creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String(500), nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    creator = relationship("User", back_populates="created_events")
    invitations = relationship(
        "EventInvitation",
        back_populates="event",
        cascade="all, delete-orphan"
    )
    invite_tokens = relationship(
        "InviteToken",
        back_populates="event",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Event(id={self.id}, title={self.title}, creator_id={self.creator_id})>"
