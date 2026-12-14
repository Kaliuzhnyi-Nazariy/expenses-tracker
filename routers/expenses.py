from typing import Annotated

from fastapi import APIRouter, status, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete as sqldelete

from security import CurrentUser

from database import get_db

from models import Expenses, ReturnExpense, ReturnExpensesList, AddExpense, UpdateExpense

router = APIRouter()


@router.get('', response_model=ReturnExpensesList)
async def get_expenses(user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):

    result = await db.execute(select(Expenses).where(Expenses.user_id == user.id))

    expenses_list = result.scalars()

    return ReturnExpensesList(expenses=expenses_list)


@router.get('/{expense_id}', response_model=ReturnExpense)
async def get_expense_by_id(expense_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(Expenses).where(Expenses.id == expense_id))
    expense = result.scalar()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Expense not found')

    return ReturnExpense(expense=expense)


@router.post('', status_code=status.HTTP_201_CREATED)
async def post_expense(data: AddExpense, user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):

    new_expense = Expenses(
        category=data.category,
        description=data.description,
        amount=data.amount,
        date=data.date,
        user_id=user.id
    )
    db.add(new_expense)
    await db.commit()
    await db.refresh(new_expense)
    return ReturnExpense(expense=new_expense)


@router.put('/{expense_id}', response_model=Expenses)
async def update_expense(expense_id: int, user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)], new_data: UpdateExpense):
    result = await db.execute(select(Expenses).where(Expenses.id == expense_id))

    expense = result.scalar()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

    if expense.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail='User not allowed update the Expense')

    update_data = new_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(expense, field, value)

    await db.commit()
    await db.refresh(expense)

    return expense


@router.delete('/{expense_id}')
async def delete_expense(expense_id: int, user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(Expenses).where(Expenses.id == expense_id))

    expense = result.scalar()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

    if expense.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail='User not allowed delete the Expense')

    await db.execute(sqldelete(Expenses).where(Expenses.id == expense_id))

    await db.commit()

    return {'message': f'Successfully deleted expense {expense_id}'}
