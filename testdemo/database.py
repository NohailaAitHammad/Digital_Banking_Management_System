from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import  os

DATABASE_URL="postgresql+psycopg://dbms_user:password@localhost:5432/dbms_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


