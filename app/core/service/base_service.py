from  typing import TypeVar, Generic, Type
from abc import ABC, abstractmethod

T = TypeVar("T")

class BaseService(ABC, Generic[T]):

      @abstractmethod
      def get_by_id(self, entity_id : int) -> T:
            pass
