from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from app.core.config import settings
from app.core.security import verify_password, get_password_hash, create_access_token
from app.database import get_db
from app.models.user import User
from app.models.friendship import Friendship
from app.models.invitation import EventInvitation
from app.schemas.user import UserCreate, UserResponse, Token, UserRegisterWithToken
from app.utils.tokens import validate_invite_token, increment_token_usage

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.

    Args:
        user_data: User registration data
        db: Database session

    Returns:
        Created user object

    Raises:
        HTTPException: If email or username already exists
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if username already exists
    existing_username = db.query(User).filter(User.username == user_data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/register-with-token", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_with_invite_token(
    user_data: UserRegisterWithToken,
    db: Session = Depends(get_db)
):
    """
    Register a new user via invite token.
    Automatically creates friendship with event creator and accepts event invitation.

    Args:
        user_data: User registration data including invite token
        db: Database session

    Returns:
        Created user object

    Raises:
        HTTPException: If token is invalid or user already exists
    """
    # Validate invite token
    invite_token = validate_invite_token(db, user_data.invite_token)
    if not invite_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired invite token"
        )

    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if username already exists
    existing_username = db.query(User).filter(User.username == user_data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.flush()  # Flush to get the user ID

    # Create bidirectional friendship with event creator
    friendship1 = Friendship(
        user_id=invite_token.creator_id,
        friend_id=new_user.id,
        status="accepted"
    )
    friendship2 = Friendship(
        user_id=new_user.id,
        friend_id=invite_token.creator_id,
        status="accepted"
    )

    db.add(friendship1)
    db.add(friendship2)

    # Create accepted event invitation
    event_invitation = EventInvitation(
        event_id=invite_token.event_id,
        invitee_id=new_user.id,
        inviter_id=invite_token.creator_id,
        status="accepted"
    )

    db.add(event_invitation)

    # Increment token usage
    increment_token_usage(db, invite_token.id)

    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login user and return JWT access token.

    Args:
        form_data: OAuth2 password form (username and password)
        db: Database session

    Returns:
        JWT access token

    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by username
    user = db.query(User).filter(User.username == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}
