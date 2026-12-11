from fastapi import APIRouter, status

router = APIRouter()


@router.get('/me')
async def get_current_user():
    return


@router.post('/forgot-password', status_code=status.HTTP_202_ACCEPTED)
async def forgot_password():
    return


@router.post('/reset-password', status_code=status.HTTP_200_OK)
async def reset_password():
    return


@router.patch('/update')
async def update_user_data():
    return


@router.delete('/delete')
async def delete_user():
    return
