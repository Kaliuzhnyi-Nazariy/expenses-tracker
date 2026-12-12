from typing import Annotated

from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from models import RegisterUser, User, Token

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from security import hash_password, verify_password, create_access_token
from datetime import timedelta
from config import settings

router = APIRouter()


@router.post('/register', status_code=status.HTTP_201_CREATED)
async def register(user: RegisterUser, db: Annotated[AsyncSession, Depends(get_db)]):
    is_user_email = await db.execute(select(User).where(func.lower(User.email) == user.email.lower()))

    user_result = is_user_email.scalar()

    if user_result:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Email is already in use")

    if user.password != user.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail='Passwords do not match')

    new_user = User(
        username=user.username,
        email=user.email.lower(),
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {}


@router.post('/token', response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncSession, Depends(get_db)]

                                 ):
    result = await db.execute(select(User).where(func.lower(User.email) == form_data.username.lower()))

    user = result.scalar()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(
        minutes=settings.access_token_expied_minutes)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires,
    )
    return Token(access_token=access_token, token_type="bearer")
