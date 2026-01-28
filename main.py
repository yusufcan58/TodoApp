
from fastapi import FastAPI, Depends, HTTPException, status

import models
from Routers import Auth , Todos
from dataBase import engine, session_local

models.Base.metadata.create_all(engine)

app = FastAPI()
models.Base.metadata.create_all(engine)
app.include_router(Auth.router)
app.include_router(Todos.router)

