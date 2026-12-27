from typing import TypeVar, Generic, Type
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from app.core.pagination import PaginationParams

T = TypeVar("T")

class BaseRepository(Generic[T]):

      def __init__(self, model: Type[T], session : Session):
            self.model = model
            self.session = session

      def get_by_id(self, entity_id:int):
            statement = (select(self.model)
                        .where(self.model.id == entity_id))
            return self.session.scalar(statement)

      def get_all(self, pagination : PaginationParams | None  = None):
            
            statement = select(self.model)
            if pagination : 
                  statement =(
                        select(self.model)
                        .offset(pagination.offset)
                        .limit(pagination.size)
                              )
            return self.session.scalars(statement).all()

      def count_all(self):
            statement = select(func.count()).select_from(self.model)
            return self.session.scalar(statement)

      def create(self, entity : T):
            self.session.add(entity)
            self.session.flush()
            return entity

      def update(self, entity : T):
            self.session.flush()
            return entity

      def delete(self, entity : T):
            self.session.delete(entity)
            self.session.flush()