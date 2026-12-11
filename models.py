from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import EmailStr


def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Expenses(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    category: str | None = Field(default=None)
    description: str | None = Field(default=None)
    amount: float = Field(nullable=False)
    date: datetime = Field(default_factory=get_utc_now, nullable=False)
    user_id: int = Field(foreign_key='user.id', nullable=False)


class User(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    email: EmailStr = Field(nullable=False)
    username: str = Field(min_length=1, nullable=False)
    hashed_password: str = Field(max_length=64, nullable=False)
    date: datetime = Field(default_factory=get_utc_now, nullable=False)
    reset_token: str | None = Field(default=None)


class ResetToken(SQLModel, table=True):
    id: int = Field(primary_key=True)
    token: str = Field(index=True, nullable=False)
    expires_at: datetime = Field(nullable=False)
    user_id: int = Field(foreign_key="user.id", nullable=False)
