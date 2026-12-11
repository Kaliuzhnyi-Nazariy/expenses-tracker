from fastapi import APIRouter, status

router = APIRouter()


@router.post('/login')
async def login():
    return {}


@router.post('/register', status_code=status.HTTP_201_CREATED)
async def register():
    return {}


@router.post('/token')
async def login_for_access_token():
    return ''
