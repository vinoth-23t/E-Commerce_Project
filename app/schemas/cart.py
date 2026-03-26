from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = 1


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product_name: str | None = None
    quantity: int
    unit_price: Decimal | None = None


class CartOut(BaseModel):
    items: list[CartItemOut]
    total: Decimal
