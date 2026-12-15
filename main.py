import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import Column, Numeric
from sqlmodel import Field, Session, SQLModel, create_engine, select


DATABASE_URL = "postgresql+psycopg://appuser:local_demo_password@127.0.0.1:5432/products_db"


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


class ProductBase(SQLModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(
        default=None,
        max_length=1000
    )
    price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    stock: int = Field(default=0, ge=0)


class Product(ProductBase, table=True):
    id: int | None = Field(
        default=None,
        primary_key=True
    )

    price: Decimal = Field(
        ge=0,
        sa_column=Column(
            Numeric(12, 2),
            nullable=False
        )
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ProductCreate(ProductBase):
    pass


class ProductPublic(ProductBase):
    id: int
    created_at: datetime


class ProductUpdate(SQLModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )
    description: str | None = Field(
        default=None,
        max_length=1000
    )
    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2
    )
    stock: int | None = Field(
        default=None,
        ge=0
    )


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[
    Session,
    Depends(get_session)
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(
    title="Products REST API",
    lifespan=lifespan
)


@app.post(
    "/products",
    response_model=ProductPublic,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: ProductCreate,
    session: SessionDep
):
    db_product = Product.model_validate(product)

    session.add(db_product)
    session.commit()
    session.refresh(db_product)

    return db_product


@app.get(
    "/products",
    response_model=list[ProductPublic]
)
def list_products(
    session: SessionDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
):
    statement = (
        select(Product)
        .order_by(Product.id)
        .offset(offset)
        .limit(limit)
    )

    return session.exec(statement).all()


@app.get(
    "/products/{product_id}",
    response_model=ProductPublic
)
def get_product(
    product_id: int,
    session: SessionDep
):
    product = session.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@app.patch(
    "/products/{product_id}",
    response_model=ProductPublic
)
def update_product(
    product_id: int,
    updates: ProductUpdate,
    session: SessionDep
):
    product = session.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    changes = updates.model_dump(
        exclude_unset=True
    )

    if any(
        changes.get(field) is None
        for field in ("name", "price", "stock")
        if field in changes
    ):
        raise HTTPException(
            status_code=422,
            detail="Required fields cannot be null"
        )

    product.sqlmodel_update(changes)

    session.add(product)
    session.commit()
    session.refresh(product)

    return product


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    session: SessionDep
):
    product = session.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    session.delete(product)
    session.commit()

    return None
