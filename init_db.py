"""
Database initialization script.
Creates all tables and optionally seeds with sample data.
"""

from app.database import Base, engine, SessionLocal
from app.models import User, Event, Friendship, EventInvitation, InviteToken
from app.core.security import get_password_hash
from datetime import datetime, timedelta


def init_db():
    """Initialize database with tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def seed_sample_data():
    """
    Seed database with sample data for testing.
    Creates sample users, events, and friendships.
    """
    db = SessionLocal()

    try:
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print("Database already contains data. Skipping seed.")
            return

        print("Seeding sample data...")

        # Create sample users
        users = [
            User(
                email="alice@example.com",
                username="alice",
                full_name="Alice Smith",
                hashed_password=get_password_hash("password123"),
                is_active=True
            ),
            User(
                email="bob@example.com",
                username="bob",
                full_name="Bob Johnson",
                hashed_password=get_password_hash("password123"),
                is_active=True
            ),
            User(
                email="charlie@example.com",
                username="charlie",
                full_name="Charlie Brown",
                hashed_password=get_password_hash("password123"),
                is_active=True
            )
        ]

        for user in users:
            db.add(user)

        db.commit()
        print(f"Created {len(users)} sample users")

        # Refresh to get IDs
        for user in users:
            db.refresh(user)

        # Create friendships
        friendships = [
            # Alice and Bob are friends
            Friendship(user_id=users[0].id, friend_id=users[1].id, status="accepted"),
            Friendship(user_id=users[1].id, friend_id=users[0].id, status="accepted"),
            # Alice and Charlie are friends
            Friendship(user_id=users[0].id, friend_id=users[2].id, status="accepted"),
            Friendship(user_id=users[2].id, friend_id=users[0].id, status="accepted"),
        ]

        for friendship in friendships:
            db.add(friendship)

        db.commit()
        print(f"Created {len(friendships)} friendships")

        # Create sample events
        events = [
            Event(
                title="Summer BBQ Party",
                description="Join us for a fun summer barbecue!",
                location="Central Park",
                start_time=datetime.utcnow() + timedelta(days=7),
                end_time=datetime.utcnow() + timedelta(days=7, hours=4),
                creator_id=users[0].id
            ),
            Event(
                title="Tech Meetup",
                description="Discussing latest trends in AI and ML",
                location="Tech Hub Downtown",
                start_time=datetime.utcnow() + timedelta(days=14),
                end_time=datetime.utcnow() + timedelta(days=14, hours=2),
                creator_id=users[1].id
            )
        ]

        for event in events:
            db.add(event)

        db.commit()
        print(f"Created {len(events)} sample events")

        # Refresh to get IDs
        for event in events:
            db.refresh(event)

        # Create sample invitations
        invitations = [
            EventInvitation(
                event_id=events[0].id,
                invitee_id=users[1].id,
                inviter_id=users[0].id,
                status="accepted"
            ),
            EventInvitation(
                event_id=events[0].id,
                invitee_id=users[2].id,
                inviter_id=users[0].id,
                status="pending"
            )
        ]

        for invitation in invitations:
            db.add(invitation)

        db.commit()
        print(f"Created {len(invitations)} sample invitations")

        print("\n=== Sample Data Summary ===")
        print("Users created:")
        for user in users:
            print(f"  - {user.username} (email: {user.email}, password: password123)")
        print("\nYou can now login with any of these credentials!")
        print("\nSample data seeded successfully!")

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--seed":
        init_db()
        seed_sample_data()
    else:
        init_db()
        print("\nTip: Run 'python init_db.py --seed' to add sample data for testing")
