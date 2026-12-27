from fastapi import FastAPI

import  app.models
from app.core.config import settings

from app.core.exceptions import AppException
from app.core.exception_handlers import (app_exception_handler, unexpected_exception_handler)

from app.modules.roles.router import router as roles_router
from app.modules.users.router import router as user_router
from app.modules.assignments.router import router as assignment_router
from app.modules.accounts.router import router as compte_router
from app.modules.transactions.router import router as transaction_router
from app.auth.auth_router import router as auth_router  
from app.modules.assistant.router import router as assistant_router

app = FastAPI(title=settings.APP_NAME)

@app.get("/health", tags=["health"])
def health() -> dict:
      return {"status" : "OK"}

app.include_router(auth_router)
app.include_router(roles_router)
app.include_router(user_router)
app.include_router(assignment_router)
app.include_router(compte_router)
app.include_router(transaction_router)
app.include_router(assistant_router)


app.add_exception_handler(
      AppException,
      app_exception_handler
)

app.add_exception_handler(
      Exception,
      unexpected_exception_handler
)

