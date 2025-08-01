import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from app.db_models import Base

# We need to get env path and then pass that instead of abs path as this will not work for cloud & docker
env = os.getcwd()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))# Use this relative or replace with env var for Azure later
DB_PATH = os.path.join(BASE_DIR, "DB", "ExpenseTracker.db")


engine = create_engine(f"sqlite:///{os.path.abspath(DB_PATH)}")

SessionLocal = scoped_session(sessionmaker(bind=engine))

def init_db():
    Base.metadata.create_all(bind=engine)
