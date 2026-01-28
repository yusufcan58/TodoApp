from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, status , APIRouter
from fastapi.params import Path
from pydantic import BaseModel
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from dataBase import engine, session_local
from models import Todos , Users
from .Auth import  get_current_user

router = APIRouter(  tags=["Todos"])
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class todo_request(BaseModel):
    completed: bool
    priority: int
    description: str
    title: str


def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()


db_dependicy = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.get("/")
async def read_all(user : user_dependency , db: db_dependicy):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="authentation Not Found")
    user_id = user.get("id")
    return db.query(Todos).filter(Todos.owner_id == user_id).all()

@router.get("/todos/get_user_information", status_code=status.HTTP_200_OK)
async  def get_current_user_information(user : user_dependency , db: db_dependicy):
     if user is None :
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Auth Not Found")

     return db.query(Users).filter(Users.id == user.get("id")).first()


@router.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
async def read_by_id(user : user_dependency ,db: db_dependicy, todo_id: int = Path(gt=0)):
    if user is None :
        raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Found")
    if user.get("role") == "admin":
      selected_data = db.query(Todos).filter(Todos.id == todo_id).first()
    else:
        selected_data = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()

    if selected_data is not None:
        return selected_data
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")


@router.post("/todos", status_code=status.HTTP_201_CREATED)
async def create_todo(user : user_dependency  , db: db_dependicy, todo_request: todo_request):
    if user is None :
        raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Found")

    new_todo = Todos(**todo_request.model_dump()  , owner_id= user.get("id"))
    db.add(new_todo)
    db.commit()




@router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user : user_dependency  , db: db_dependicy, todo_id: int):

    if user is None :
        raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentaction Not Found")
    data = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if data is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Auth Not Found")
    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()

class PasswordChangeRequest(BaseModel):
    new_password: str

@router.put("/todos/change_password", status_code=status.HTTP_201_CREATED)
async  def change_passsword(user : user_dependency , db: db_dependicy , pass_request : PasswordChangeRequest ) :

    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Auth Not Found")

    user_informations = db.query(Users).filter(Users.id == user.get("id")).first()
    user_informations.hashed_password = bcrypt_context.hash(pass_request.new_password)
    db.add(user_informations)
    db.commit()

@router.put("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def change_todo(user : user_dependency ,db: db_dependicy, todo_request: todo_request, todo_id: int = Path(gt=0)):
    selected_data = db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).first()
    if selected_data == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    selected_data.completed = todo_request.completed
    selected_data.priority = todo_request.priority
    selected_data.description = todo_request.description
    selected_data.title = todo_request.title
    db.add(selected_data)  # (İsteğe bağlı, SQLAlchemy nesneyi takip ettiği için yazmasan da olur)
    db.commit()
