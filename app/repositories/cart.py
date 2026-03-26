from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.cart import CartItem


class CartRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_items(self, user_id: int) -> list[CartItem]:
        result = await self.db.execute(
            select(CartItem)
            .options(selectinload(CartItem.product))
            .where(CartItem.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_item(self, user_id: int, product_id: int) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem).where(
                CartItem.user_id == user_id, CartItem.product_id == product_id
            )
        )
        return result.scalar_one_or_none()

    async def upsert(self, item: CartItem) -> CartItem:
        self.db.add(await self.db.merge(item))
        await self.db.commit()
        await self.db.refresh(item)
        return item

    async def delete(self, item: CartItem) -> None:
        await self.db.delete(item)
        await self.db.commit()

    async def clear(self, user_id: int) -> None:
        items = await self.get_items(user_id)
        for item in items:
            await self.db.delete(item)
        await self.db.commit()
