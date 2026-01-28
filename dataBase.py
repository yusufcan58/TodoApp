from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

sqlalchemy_database_url = "postgresql://postgres:193245@localhost:5432/TodoApp"

engine = create_engine(sqlalchemy_database_url)
session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
