from fastapi import FastAPI
from typing import List
import testdemo.models as models, testdemo.schemas as schemas
from testdemo.database import SessionLocal,engine, Base
from testdemo.routes import user
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(user.router)