from app.core.pagination import PaginatedResponse, PaginationParams

from .exceptions import (
      RoleAlreadyExistsException,
      RoleNameNotFoundException,
      RoleNotFoundException,
)
from .mapper import RoleMapper
from .models import RoleName
from .repository import RoleRepository
from .schemas import RoleCreate, RoleResponse
from .service import RoleService


class RoleServiceImpl(RoleService):
      def __init__(self, repository: RoleRepository):
            self.repository = repository

      def create_role(self, role_data: RoleCreate) -> RoleResponse:
            if self.repository.get_by_name(role_data.name) is not None:
                  raise RoleAlreadyExistsException(role_data.name.value)

            role = RoleMapper.to_model(role_data)
            try:
                  self.repository.create(role)
                  self.repository.session.commit()
                  self.repository.session.refresh(role)
            except Exception:
                  self.repository.session.rollback()
                  raise
            return RoleMapper.to_response(role)

      def get_by_id(self, role_id: int) -> RoleResponse:
            role = self.repository.get_by_id(role_id)
            if role is None:
                  raise RoleNotFoundException(role_id)
            return RoleMapper.to_response(role)

      def get_role_by_name(self, name: RoleName | str) -> RoleResponse:
            try:
                  role_name = name if isinstance(name, RoleName) else RoleName(name)
            except ValueError:
                  raise RoleNameNotFoundException(str(name)) from None

            role = self.repository.get_by_name(role_name)
            if role is None:
                  raise RoleNameNotFoundException(role_name.value)
            return RoleMapper.to_response(role)

      def get_all_roles(
            self, pagination: PaginationParams
      ) -> PaginatedResponse[RoleResponse]:
            roles = self.repository.get_all(pagination)
            total = self.repository.count_all()
            items = [RoleMapper.to_response(role) for role in roles]
            return PaginatedResponse.build(items, total, pagination)
