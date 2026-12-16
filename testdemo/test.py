from fastapi import FastAPI
from typing import List

from testdemo.database import engine, Base
from testdemo.routes import user
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(user.router)