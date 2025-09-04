import sys
sys.path.append('..')
from typing import Optional, List
from fastapi import APIRouter, Depends
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy.orm import Session
from App.database import SessionLocal
from App.models import User

router = APIRouter(
    prefix='/auth',
    tags=['auth'],
    responses={401: {'user': 'User not authorized_'}}
)
class UserCreate(BaseModel):
    username: str
    password: str


bcrypt = CryptContext(schemes=['bcrypt'], deprecated='auto')


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def make_hash(password: str) -> str:
    return bcrypt.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.verify(plain_password, hashed_password)

def authenticate_user(username: str, password: str, db: Session = Depends(get_db)) -> Optional[User]:
    user: Optional[User] = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


@router.post('/users', response_model=UserCreate, status_code=201)
async def create_user(new_user: UserCreate, db: Session = Depends(get_db)):

    db_user = User(
        username=new_user.username,
        hashed_password=make_hash(new_user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get('/', response_model=List[UserCreate])
async def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users








# @router.put('/users/{username}', response_model=UserOut)
# async def correct_user(username: str, model_user: Correction, db: Session = Depends(get_db)):
#     user = db.query(User).filter(User.username == username).first()
#     if not user:
#         raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail='User not found')
#
#     if model_user.username is not None:
#         user.username = model_user.username
#     if model_user.email is not None:
#         user.email = model_user.email
#     if model_user.first_name is not None:
#         user.first_name = model_user.first_name
#     if model_user.last_name is not None:
#         user.last_name = model_user.last_name
#     if model_user.sex is not None:
#         user.sex = model_user.sex
#     if model_user.birthday is not None:
#         user.birthday = model_user.birthday
#     if model_user.role is not None:
#         user.role = model_user.role
#     if model_user.is_active is not None:
#         user.is_active = model_user.is_active
#     if model_user.age is not None:
#         user.age = model_user.age
#     if model_user.password is not None:
#         user.hashed_password = make_hash(model_user.password)
#
#     db.commit()
#     db.refresh(user)
#     return user




