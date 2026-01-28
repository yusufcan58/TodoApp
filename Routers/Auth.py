from datetime import timedelta, datetime

from fastapi.security import OAuth2PasswordRequestForm , OAuth2PasswordBearer
from jose import jwt , JWTError

from models import  Users
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from typing import Annotated
from sqlalchemy.orm import Session
from dataBase import engine, session_local
from fastapi import FastAPI, Depends, HTTPException, status , APIRouter


bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="Auth/token")
router = APIRouter(prefix="/Auth", tags=["Auth"])

SECRET_KEY = "0371626712fe6edb0028976cc0e41484c7d8d08584527c433454261a0532e8d2"
ALGORITHM = "HS256"



def user_authentation(db , username:str , hashed_passsword : str ):

    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return  False
    if not bcrypt_context.verify(hashed_passsword, user.hashed_password):
        return False
    return user





def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()


db_dependicy = Annotated[Session, Depends(get_db)]


class user_request(BaseModel):
    username: str
    email: str
    password: str
    first_name: str
    last_name: str
    role: str


@router.post("/")
async def create_user(users_data: user_request , db : db_dependicy):

    created_user = Users(username=users_data.username, email=users_data.email, hashed_password=bcrypt_context.hash(users_data.password), first_name=users_data.first_name, last_name=users_data.last_name, is_active=True, role=users_data.role)
    db.add(created_user)
    db.commit()


def create_web_token(username : str ,  user_id : int , role : str  , expires_delta : timedelta):
    expire = datetime.now() + expires_delta
    encode = {"sub"  : username , "id": user_id , "role" : role , "exp" : expire }
    return jwt.encode(encode,key= SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_name: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: str = payload.get("role")
        if not user_name or not user_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Geçersiz token içeriği")

        # KRİTİK: Bilgileri bir sözlük veya nesne olarak geri döndür!
        return {"username": user_name, "id": user_id  , "role": user_role}

    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Doğrulama başarısız")

class Token(BaseModel):
    access_token: str
    token_type: str

@router.post("/token" , response_model=Token)
async def login_for_access_token( db : db_dependicy , form_data:Annotated[ OAuth2PasswordRequestForm , Depends()] ):
    user = user_authentation(db, form_data.username, form_data.password)
    if not user:
        return {"message": "Invalid username and/or password."}
    created_token = create_web_token(user.username , user.id ,user.role , timedelta(minutes=30) )
    return {"access_token" : created_token , "token_type" : "bearer"}
