import math
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderItem, OrderStatus
from app.repositories.cart import CartRepository
from app.repositories.order import OrderRepository
from app.repositories.product import ProductRepository
from app.schemas.common import PaginatedResponse
from app.schemas.order import OrderOut, OrderStatusUpdate


class OrderService:
    def __init__(self, db: AsyncSession):
        self.order_repo = OrderRepository(db)
        self.cart_repo = CartRepository(db)
        self.product_repo = ProductRepository(db)

    async def place_order(self, user_id: int) -> OrderOut:
        cart_items = await self.cart_repo.get_items(user_id)
        if not cart_items:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cart is empty")

        total = Decimal("0")
        order_items: list[OrderItem] = []
        for ci in cart_items:
            product = ci.product
            if product.stock < ci.quantity:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Insufficient stock for {product.name}",
                )
            product.stock -= ci.quantity
            line = product.price * ci.quantity
            total += line
            order_items.append(OrderItem(
                product_id=product.id,
                product_name=product.name,
                quantity=ci.quantity,
                unit_price=product.price,
            ))

        order = Order(user_id=user_id, total=total, items=order_items)
        order = await self.order_repo.create(order)
        await self.cart_repo.clear(user_id)
        order = await self.order_repo.get_by_id(order.id)
        return OrderOut.model_validate(order)

    async def get_order(self, order_id: int, user_id: int | None = None) -> OrderOut:
        order = await self.order_repo.get_by_id(order_id)
        if not order or (user_id and order.user_id != user_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
        return OrderOut.model_validate(order)

    async def list_user_orders(self, user_id: int, page: int, size: int) -> PaginatedResponse[OrderOut]:
        items, total = await self.order_repo.list_by_user(user_id, page, size)
        return PaginatedResponse(
            items=[OrderOut.model_validate(o) for o in items],
            total=total, page=page, page_size=size,
            pages=math.ceil(total / size) if size else 0,
        )

    async def list_all_orders(self, page: int, size: int) -> PaginatedResponse[OrderOut]:
        items, total = await self.order_repo.list_all(page, size)
        return PaginatedResponse(
            items=[OrderOut.model_validate(o) for o in items],
            total=total, page=page, page_size=size,
            pages=math.ceil(total / size) if size else 0,
        )

    async def update_status(self, order_id: int, data: OrderStatusUpdate) -> OrderOut:
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
        order.status = data.status
        await self.order_repo.update(order)
        order = await self.order_repo.get_by_id(order_id)
        return OrderOut.model_validate(order)
