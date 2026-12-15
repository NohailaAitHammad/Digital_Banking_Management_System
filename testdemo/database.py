from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import  os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://appuser:local_demo_password@127.0.0.1:5432/products_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


