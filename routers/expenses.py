from fastapi import APIRouter, status

router = APIRouter()


@router.get('')
async def get_expenses():
    return {"message": 'List expenses'}


@router.get('/{expense_id}')
async def get_expense_by_id(expense_id: str):
    return {"message": f"This is expense {expense_id}"}


@router.post('', status_code=status.HTTP_201_CREATED)
async def post_expense():
    return


@router.put('/{expense_id}')
async def update_expense(expense_id: str):
    return {'message': f"Put expense: {expense_id}"}


@router.delete('/{expense_id}')
async def delete_expense(expense_id: str):
    return {'message': f'Delete expense: {expense_id}'}
