from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

from app.modules.roles.exceptions import (
      RoleNotFoundException,
      RoleAlreadyExistsException
)

class AccountNotFoundException(Exception):
      pass


class InsufficientBalanceException(Exception):
      pass


class AccountBlockedException(Exception):
      pass

async def role_not_found_handler(
      request : Request,
      exc: RoleNotFoundException
):
      return JSONResponse(
            status_code=404,
            content={
                  "error" : "ROLE_NOT_FOUND",
                  "detail" : str(exc)
            }
      )

async def role_already_exists_handler(
      request : Request,
      exc: RoleAlreadyExistsException
):
      return JSONResponse(
            status_code=409,
            content={
                  "error" : "ROLE_ALREADY_EXISTS",
                  "detail" : str(exc)
            }
      )

