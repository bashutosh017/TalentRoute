from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr

class UserResponse(BaseModel):
    id:int
    username:str
    email:EmailStr
    created_at:datetime


    model=ConfigDict(from_attributes=True)