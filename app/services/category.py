import math

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.repositories.category import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import PaginatedResponse


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.repo = CategoryRepository(db)

    async def create(self, data: CategoryCreate) -> CategoryOut:
        cat = Category(**data.model_dump())
        cat = await self.repo.create(cat)
        return CategoryOut.model_validate(cat)

    async def list(self, page: int, size: int) -> PaginatedResponse[CategoryOut]:
        items, total = await self.repo.list_all(page, size)
        return PaginatedResponse(
            items=[CategoryOut.model_validate(c) for c in items],
            total=total, page=page, page_size=size,
            pages=math.ceil(total / size) if size else 0,
        )

    async def update(self, cat_id: int, data: CategoryUpdate) -> CategoryOut:
        cat = await self.repo.get_by_id(cat_id)
        if not cat:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(cat, k, v)
        cat = await self.repo.update(cat)
        return CategoryOut.model_validate(cat)

    async def delete(self, cat_id: int) -> None:
        cat = await self.repo.get_by_id(cat_id)
        if not cat:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
        await self.repo.delete(cat)
