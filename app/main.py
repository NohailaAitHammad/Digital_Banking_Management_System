from fastapi import FastAPI
from app.modules.roles.router import router as roles_router
from app.core.exceptions import role_not_found_handler
from app.modules.roles.exceptions import RoleNotFoundException

app = FastAPI(title="Digital Banking Management System")

app.include_router(roles_router)
app.add_exception_handler(
      RoleNotFoundException,
      role_not_found_handler
)
