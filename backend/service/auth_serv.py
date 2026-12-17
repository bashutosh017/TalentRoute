from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from backend.models.user import User
from backend.schemas.auth import UserRegister, UserLogin
from backend.core.security import (hash_password,verify_password,create_access_token)

def new_user(data:UserRegister,db:Session):
    have_acc=db.query(User).filter(
        User.email==data.email
    ).first()

    if have_acc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered."
        )

    user=User(
        email=data.email,
        hashed_password=hash_password(data.password),
        username=data.username
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

def login_user(data:UserLogin,db:Session):
    user=db.query(User).filter(
        User.email==data.email
    ).first()

    if not user or not verify_password(
        data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid account detailes.",
            headers={"WWW-Authenticate":"Bearer"}
        )
    access_token=create_access_token(
        {"sub":str(user.id)}
    )
    return {
        "access_token":access_token,
        "token_type":"bearer"
    }