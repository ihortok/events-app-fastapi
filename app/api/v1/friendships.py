from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.api.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.models.friendship import Friendship
from app.schemas.friendship import FriendshipRequest, FriendshipResponse, FriendListResponse

router = APIRouter()


@router.post("/request", response_model=FriendshipResponse, status_code=status.HTTP_201_CREATED)
def send_friend_request(
    request_data: FriendshipRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Send a friend request to another user.

    Args:
        request_data: Friend request data (friend_id)
        current_user: Authenticated user
        db: Database session

    Returns:
        Created friendship object

    Raises:
        HTTPException: If user tries to friend themselves, friend not found, or request already exists
    """
    if request_data.friend_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot send a friend request to yourself"
        )

    # Check if friend exists
    friend = db.query(User).filter(User.id == request_data.friend_id).first()
    if not friend:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check if friendship already exists (in either direction)
    existing_friendship = db.query(Friendship).filter(
        or_(
            and_(Friendship.user_id == current_user.id, Friendship.friend_id == request_data.friend_id),
            and_(Friendship.user_id == request_data.friend_id, Friendship.friend_id == current_user.id)
        )
    ).first()

    if existing_friendship:
        if existing_friendship.status == "accepted":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are already friends with this user"
            )
        elif existing_friendship.status == "pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A friend request is already pending"
            )

    # Create friend request
    friendship = Friendship(
        user_id=current_user.id,
        friend_id=request_data.friend_id,
        status="pending"
    )

    db.add(friendship)
    db.commit()
    db.refresh(friendship)

    return friendship


@router.get("", response_model=FriendListResponse)
def list_friends(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List all accepted friends of the current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        List of friendships
    """
    # Get all accepted friendships where user is either initiator or receiver
    friendships = db.query(Friendship).filter(
        or_(
            Friendship.user_id == current_user.id,
            Friendship.friend_id == current_user.id
        ),
        Friendship.status == "accepted"
    ).all()

    return {
        "friends": friendships,
        "total": len(friendships)
    }


@router.get("/requests", response_model=FriendListResponse)
def list_friend_requests(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List all pending friend requests received by the current user.

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        List of pending friend requests
    """
    requests = db.query(Friendship).filter(
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).all()

    return {
        "friends": requests,
        "total": len(requests)
    }


@router.post("/{friendship_id}/accept", response_model=FriendshipResponse)
def accept_friend_request(
    friendship_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Accept a friend request.
    Creates a bidirectional friendship.

    Args:
        friendship_id: Friendship ID
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated friendship object

    Raises:
        HTTPException: If friendship not found or user is not the recipient
    """
    friendship = db.query(Friendship).filter(Friendship.id == friendship_id).first()

    if not friendship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Friend request not found"
        )

    if friendship.friend_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only accept friend requests sent to you"
        )

    if friendship.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This friend request has already been processed"
        )

    # Update status to accepted
    friendship.status = "accepted"

    # Create reverse friendship for bidirectional relationship
    reverse_friendship = Friendship(
        user_id=current_user.id,
        friend_id=friendship.user_id,
        status="accepted"
    )

    db.add(reverse_friendship)
    db.commit()
    db.refresh(friendship)

    return friendship


@router.delete("/{friendship_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_friend_or_reject_request(
    friendship_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Remove a friend or reject a friend request.
    If accepting, removes both sides of the friendship.

    Args:
        friendship_id: Friendship ID
        current_user: Authenticated user
        db: Database session

    Raises:
        HTTPException: If friendship not found or user is not involved
    """
    friendship = db.query(Friendship).filter(Friendship.id == friendship_id).first()

    if not friendship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Friendship not found"
        )

    # Check if user is involved in this friendship
    if friendship.user_id != current_user.id and friendship.friend_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not involved in this friendship"
        )

    # If friendship is accepted, also delete the reverse friendship
    if friendship.status == "accepted":
        reverse_friendship = db.query(Friendship).filter(
            Friendship.user_id == friendship.friend_id,
            Friendship.friend_id == friendship.user_id
        ).first()

        if reverse_friendship:
            db.delete(reverse_friendship)

    db.delete(friendship)
    db.commit()

    return None
