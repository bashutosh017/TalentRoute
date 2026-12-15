from pydantic import BaseModel, EmailStr, Field

class UserRegister(BaseModel):
    username:str=Field(min_length=5,max_length=15)
    email:EmailStr
    password:str=Field(min_length=8,max_length=15)


class UserLogin(BaseModel):
    email:EmailStr
    password:str

class TokenResponse(BaseModel):
    access_token:str
    token_type:str="bearer"