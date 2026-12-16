#Implémenter les opérations et les règles métier

from .service import RoleService
from .repository import RoleRepository
from .schemas import RoleCreate, RoleResponse
from .mapper import RoleMapper
from .exceptions import RoleNotFoundException

class RoleServiceImpl(RoleService):


      def __init__(self, repository : RoleRepository):
            self.repository = repository

      def create_role(self, role_data: RoleCreate):
            #creer le model SQLAlchemy
            role = RoleMapper.to_model(role_data)
            try:
                  #ajouter le role a la session
                  self.repository.add(role)

                  #valider la transaction
                  self.repository.session.commit()

                  # refraichir l'objet pour recumererles donnes
                  self.repository.session.refresh(role)

                  #returner le schema Pydantic
                  return RoleMapper.to_response(role)

            except Exception:
                  self.repository.session.rollback()
                  raise


      def get_role_by_id(self, role_id : int) -> RoleResponse:
            role =  self.repository.get_by_id(role_id)


            if role is None:
                  print("Déclenchement de RoleNotFoundException")
                  raise RoleNotFoundException(role_id)

            return RoleMapper.to_response(role)

      def get_role_by_name(self, name : str) -> RoleResponse:
                  role =  self.repository.get_by_name(name)
                  
                  if role is None:
                        raise RoleNotFoundException(name)
                  
                  return RoleMapper.to_response(role)


      def get_all_roles(self) -> list[RoleResponse]:
            roles = self.repository.get_all()
            return [RoleMapper.to_response(role) for role in roles]



