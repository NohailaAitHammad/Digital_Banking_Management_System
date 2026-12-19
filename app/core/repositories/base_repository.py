from typing import TypeVar, Generic, Type
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

T = TypeVar("T")

class BaseRepository(Generic[T]):

      def __init__(self, model: Type[T], session : Session):
            self.model = model
            self.session = session

      def get_by_id(self, entity_id:int):
            statement = (select(self.model)
                        .where(self.model.id == entity_id))
            return self.session.scalar(statement)

      def get_all(self):
            statement =(
                  select(self.model)
                        )
            return self.session.scalars(statement).all()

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