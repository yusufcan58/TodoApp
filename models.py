from sqlalchemy import Column, String, Boolean, Integer, ForeignKey
from dataBase import Base

class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True) # index eklemek sorgu hızını artırır
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    first_name = Column(String) # unique=True kaldırıldı
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String)

class Todos(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    completed = Column(Boolean, default=False) # default değer eklendi
    owner_id = Column(Integer, ForeignKey("users.id"))