from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Depends, HTTPException, status

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from routers import expenses, auth, users
from database import engine, get_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)

app.include_router(auth.router, prefix='/api/auth', tags=['auth'])
app.include_router(expenses.router, prefix='/api/expenses', tags=['expenses'])
app.include_router(users.router, prefix='/api/users', tags=['user'])


@app.get('/health', include_in_schema=False)
async def health_check(db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        await db.execute(text('SELECT 1'))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail='Database unavailable'
        ) from exc
    return {'status': "healthy"}
