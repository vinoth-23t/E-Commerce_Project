from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.cart import CartItem
from app.repositories.cart import CartRepository
from app.repositories.product import ProductRepository
from app.schemas.cart import CartItemAdd, CartItemOut, CartItemUpdate, CartOut


class CartService:
    def __init__(self, db: AsyncSession):
        self.cart_repo = CartRepository(db)
        self.product_repo = ProductRepository(db)

    async def add_item(self, user_id: int, data: CartItemAdd) -> CartItemOut:
        product = await self.product_repo.get_by_id(data.product_id)
        if not product or not product.is_active:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
        existing = await self.cart_repo.get_item(user_id, data.product_id)
        if existing:
            existing.quantity += data.quantity
            item = await self.cart_repo.upsert(existing)
        else:
            item = CartItem(user_id=user_id, product_id=data.product_id, quantity=data.quantity)
            item = await self.cart_repo.upsert(item)
        return CartItemOut(
            id=item.id, product_id=item.product_id,
            product_name=product.name, quantity=item.quantity,
            unit_price=product.price,
        )

    async def update_item(self, user_id: int, product_id: int, data: CartItemUpdate) -> CartItemOut:
        item = await self.cart_repo.get_item(user_id, product_id)
        if not item:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cart item not found")
        item.quantity = data.quantity
        item = await self.cart_repo.upsert(item)
        product = await self.product_repo.get_by_id(product_id)
        return CartItemOut(
            id=item.id, product_id=item.product_id,
            product_name=product.name, quantity=item.quantity,
            unit_price=product.price,
        )

    async def remove_item(self, user_id: int, product_id: int) -> None:
        item = await self.cart_repo.get_item(user_id, product_id)
        if not item:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cart item not found")
        await self.cart_repo.delete(item)

    async def get_cart(self, user_id: int) -> CartOut:
        items = await self.cart_repo.get_items(user_id)
        cart_items = []
        total = Decimal("0")
        for item in items:
            p = item.product
            line_total = p.price * item.quantity
            total += line_total
            cart_items.append(CartItemOut(
                id=item.id, product_id=item.product_id,
                product_name=p.name, quantity=item.quantity,
                unit_price=p.price,
            ))
        return CartOut(items=cart_items, total=total)
