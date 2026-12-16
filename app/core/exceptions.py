from fastapi import Request
from fastapi.responses import JSONResponse

from app.modules.roles.exceptions import RoleNotFoundException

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
                  "detail" : str(exc)
            }
      )


