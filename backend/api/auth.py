from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from backend.db.connection import get_db
from backend.schemas.auth import UserLogin,UserRegister,TokenResponse
from backend.schemas.user import UserResponse
from backend.service.auth_serv import new_user,login_user
from backend.models.user import User

router=APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def registe(data:UserRegister,db:Session=Depends(get_db)):
    return new_user(data, db)


@router.post("/login", response_model=TokenResponse)
def login(data:UserLogin,db:Session=Depends(get_db)):
    return login_user(data, db)