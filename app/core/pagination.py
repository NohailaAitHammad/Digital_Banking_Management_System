from typing import Generic, TypeVar

from pydantic import BaseModel, Field, computed_field

T = TypeVar("T")


class PaginationParams(BaseModel):
      page: int = Field(default=1, ge=1)
      size: int = Field(default=10, ge=1, le=100)

      @computed_field
      @property
      def offset(self) -> int:
            return (self.page - 1) * self.size


class PaginatedResponse(BaseModel, Generic[T]):


      items: list[T]
      total: int
      page: int
      size: int
      total_pages: int

      @classmethod
      def build(cls, items: list[T], total: int, pagination: PaginationParams):
            return cls(
                  items=items,
                  total=total,
                  page=pagination.page,
                  size=pagination.size,
                  total_pages=(total + pagination.size - 1) // pagination.size,
            )
