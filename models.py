from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from pydantic import EmailStr


def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    email: EmailStr
    username: str = Field(min_length=1, nullable=False)
    hashed_password: str = Field(max_length=128, nullable=False)
    date: datetime = Field(default_factory=get_utc_now, nullable=False)
    reset_tokens: list["ResetToken"] = Relationship(
        back_populates="user", cascade_delete=True
    )
    expenses: list["Expenses"] = Relationship(
        back_populates="user", cascade_delete=True
    )


class AddExpense(SQLModel):
    category: str | None = Field(default=None)
    description: str | None = Field(default=None)
    amount: float = Field(nullable=False)
    date: datetime = Field(default_factory=get_utc_now, nullable=False)


class UpdateExpense (SQLModel):
    category: str | None = Field(default=None)
    description: str | None = Field(default=None)
    amount: float | None = Field(default=None)
    date: datetime | None = Field(default=None)


class Expenses(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    category: str | None = Field(default=None)
    description: str | None = Field(default=None)
    amount: float = Field(nullable=False)
    date: datetime = Field(default_factory=get_utc_now, nullable=False)
    user_id: int = Field(foreign_key='user.id',
                         nullable=False, ondelete='CASCADE')
    user: User | None = Relationship(back_populates="expenses")


class ReturnExpensesList(SQLModel):
    expenses: list[Expenses]


class ReturnExpense(SQLModel):
    expense: Expenses


class UserReturn(SQLModel):
    id: int = Field(primary_key=True, index=True)
    username: str = Field(min_length=1, nullable=False)


class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, min_length=1)
    username: str | None = Field(default=None, min_length=1)


class LoginUser(SQLModel):
    email: EmailStr
    password: str = Field(min_length=8)


class RegisterUser(SQLModel):
    email: EmailStr
    username: str = Field(min_length=1, nullable=False)
    password: str = Field(min_length=8)
    confirm_password: str = Field(min_length=8)


class ResetPassword(SQLModel):
    token: str = Field(nullable=False, min_length=1)
    password: str = Field(min_length=8)
    confirm_password: str = Field(min_length=8)


class ForgetPassword(SQLModel):
    email: EmailStr


class ResetToken(SQLModel, table=True):
    id: int = Field(primary_key=True)
    token: str = Field(index=True, nullable=False)
    expires_at: datetime = Field(nullable=False)
    user_id: int = Field(foreign_key="user.id", nullable=False)
    user: User | None = Relationship(back_populates="reset_tokens")


class Token(SQLModel):
    access_token: str
    token_type: str
