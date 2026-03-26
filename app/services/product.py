import math
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.repositories.product import ProductRepository
from app.schemas.common import PaginatedResponse
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate


class ProductService:
    def __init__(self, db: AsyncSession):
        self.repo = ProductRepository(db)

    async def create(self, data: ProductCreate) -> ProductOut:
        product = Product(**data.model_dump())
        product = await self.repo.create(product)
        product = await self.repo.get_by_id(product.id)  # reload with category
        return ProductOut.model_validate(product)

    async def get(self, product_id: int) -> ProductOut:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
        return ProductOut.model_validate(product)

    async def list(
        self, page: int, size: int,
        category_id: int | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
        search: str | None = None,
    ) -> PaginatedResponse[ProductOut]:
        items, total = await self.repo.list_products(
            page, size, category_id, min_price, max_price, search
        )
        return PaginatedResponse(
            items=[ProductOut.model_validate(p) for p in items],
            total=total, page=page, page_size=size,
            pages=math.ceil(total / size) if size else 0,
        )

    async def update(self, product_id: int, data: ProductUpdate) -> ProductOut:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(product, k, v)
        await self.repo.update(product)
        product = await self.repo.get_by_id(product_id)
        return ProductOut.model_validate(product)

    async def delete(self, product_id: int) -> None:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
        await self.repo.delete(product)
