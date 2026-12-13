from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, status, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete as sqldelete

from models import User, UserRerurn, ResetPassword, UserUpdate, ForgetPassword, ResetToken

from database import get_db
from security import CurrentUser, verify_password, hash_password, create_access_token, hash_reset_token

from config import settings

from send_email import send_mail

router = APIRouter()


@router.get('/me', response_model=UserRerurn)
async def get_current_user(current_user: CurrentUser):
    return current_user


@router.post('/forgot-password', status_code=status.HTTP_202_ACCEPTED)
async def forgot_password(data: ForgetPassword, db: Annotated[AsyncSession, Depends(get_db)]):
    res = await db.execute(select(User).where(User.email == data.email))
    user = res.scalar()

    exp = timedelta(minutes=15)

    if user:
        token = create_access_token(
            {"sub": user.id}, exp)
        new_token = ResetToken(
            token=hash_reset_token(token),
            expires_at=datetime.now(UTC) + timedelta(minutes=15),
            user_id=user.id
        )
        db.add(new_token)
        # await db.refresh(new_token)
        await db.commit()
        # send_mail(user.email, token)

    return {"message": "Token has been sent"}


@router.post('/reset-password', status_code=status.HTTP_200_OK)
async def reset_password(data: ResetPassword, db: Annotated[AsyncSession, Depends(get_db)]):

    token_hashed = hash_reset_token(data.token)

    result = await db.execute(select(ResetToken).where(ResetToken.token == token_hashed))

    reset_token = result.scalar()

    if not reset_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid or expired reset token")

    if reset_token.expires_at < datetime.now(UTC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    result = await db.execute(select(User).where(User.id == reset_token.user_id))

    user = result.scalar()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    if data.password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail='Passwords do not match')

    user.hashed_password = hash_password(data.password)

    await db.execute(sqldelete(ResetToken).where(ResetToken.user_id == user.id))

    await db.commit()

    return {
        "message": "Password reset successfully. You can now log in with your new password.",
    }


@router.patch('/me/password', status_code=status.HTTP_200_OK)
async def change_password(data: ResetPassword, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    if not verify_password(data.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail='Current password is incorect')

    if data.password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail='Passwords do not match')

    current_user.hashed_password = hash_password(data.password)

    await db.commit()

    return {"message": "Password changed succefully"}


@router.patch('/update', response_model=UserRerurn)
async def update_user_data(user_update: UserUpdate, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(User).where(User.id == current_user.id))

    user = result.scalar()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

    if (user_update.username is not None and user_update.username.lower() != user.username.lower()):
        res = await db.execute(select(User).where(func.lower(User.username) == user_update.username.lower()))

        existing_user = res.scalar()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail='Username already in use')

    if (user_update.email is not None and user_update.email.lower() != user.email.lower()):
        res = await db.execute(select(User).where(
            func.lower(User.email) == user_update.email.lower(),
            User.id != user.id
        ))

    existing_email = res.scalar()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already in use")

    if user_update.username is not None:
        user.username = user_update.username
    if user_update.email is not None:
        user.email = user_update.email.lower()

    await db.commit()
    await db.refresh(user)

    return user


@router.delete('/delete', status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    user = await db.execute(select(User).where(User.id == current_user.id))

    await db.delete(user.scalar())
    await db.commit()
