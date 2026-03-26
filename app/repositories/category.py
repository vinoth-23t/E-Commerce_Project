from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category


class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, cat_id: int) -> Category | None:
        return await self.db.get(Category, cat_id)

    async def list_all(self, page: int, size: int) -> tuple[list[Category], int]:
        total = (await self.db.execute(select(func.count(Category.id)))).scalar() or 0
        result = await self.db.execute(
            select(Category).offset((page - 1) * size).limit(size)
        )
        return list(result.scalars().all()), total

    async def create(self, category: Category) -> Category:
        self.db.add(category)
        await self.db.commit()
        await self.db.refresh(category)
        return category

    async def update(self, category: Category) -> Category:
        await self.db.commit()
        await self.db.refresh(category)
        return category

    async def delete(self, category: Category) -> None:
        await self.db.delete(category)
        await self.db.commit()
