from fastapi import FastAPI
from app.modules.roles.router import router as roles_router
from app.modules.users.router import router as user_router
from app.modules.assignments.router import router as assignment_router
from app.modules.accounts.router import router as compte_router
from app.core.exceptions import role_not_found_handler, role_already_exists_handler
from app.modules.roles.exceptions import RoleNotFoundException, RoleAlreadyExistsException
import  app.models
app = FastAPI(title="Digital Banking Management System")

app.include_router(roles_router)
app.include_router(user_router)
app.include_router(assignment_router)
app.include_router(compte_router)
app.add_exception_handler(
      RoleNotFoundException,
      role_not_found_handler
)

app.add_exception_handler(
      RoleAlreadyExistsException,
      role_already_exists_handler
)
