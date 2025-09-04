import sys

from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_404_NOT_FOUND

sys.path.append('..')
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm, HTTPBearer, HTTPAuthorizationCredentials
from fastapi import APIRouter, Depends, HTTPException, Security
from datetime import datetime, timedelta
from pydantic import BaseModel
from App.routers.auth import authenticate_user, get_db
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from App.models import User

router = APIRouter(
    prefix='/token',
    tags=['token'],
    responses={401: {'user': 'User not authorized_'}}
)


class Token(BaseModel):
    access_token: str
    token_type: str



SECRET_KEY = '45jl2j2lhb546kljbhhb4jh3oi4'
ALGORITHM = 'HS256'

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/token/token')
bearer_scheme = HTTPBearer(auto_error=True)

def create_token(username: str, user_id: int, expires_delta: Optional[timedelta] = None) -> str:
    encode = {'sub': username, 'id': user_id}
    expires = datetime.utcnow() + (expires_delta or timedelta(minutes=50))
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post('/token', response_model=Token)
async def access_for_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db)
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail='Could not validate user.'
        )
    token = create_token(user.username, user.id, timedelta(minutes=50))
    return {'access_token': token, 'token_type': 'bearer'}

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
                     db: Session = Depends(get_db)) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: Optional[str] = payload.get('sub')
        user_id: Optional[int] = payload.get('id')
        role: Optional[str] = payload.get('role')

    except JWTError:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail='Invalid token')
    user = db.query(User).filter(User.id == user_id, User.username==username).first()
    if user is None:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail='User not found')
    return user

@router.get('/current_user')
async def read_current_user(current: User = Depends(get_current_user)):
    return current






# @router.delete('/users')
# async def self_removal(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     username = current_user.username
#     db.delete(current_user)
#     db.commit()
#     return {'Пользователь': username,
#             'Status': 'Пользователь успешно удален'}
#
# @router.delete('/users/{username}')
# async def del_user(username: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
#     user = db.query(User).filter(User.username == username).first()
#     if user is None:
#         raise HTTPException(status_code=404, detail='User not found')
#     if current_user.role == 'admin':
#         db.delete(user)
#         db.commit()
#         return {
#             "username": user.username,
#             "user_id": user.id,
#             "message": "Пользователь успешно удален"
#         }
#     else:
#         raise HTTPException(status_code=403, detail='Denied')