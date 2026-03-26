from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.db.session import get_db
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.schemas.common import PaginatedResponse
from app.services.category import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=PaginatedResponse[CategoryOut])
async def list_categories(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await CategoryService(db).list(page, size)


@router.post("", response_model=CategoryOut, status_code=201, dependencies=[Depends(require_admin)])
async def create_category(data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    return await CategoryService(db).create(data)


@router.put("/{cat_id}", response_model=CategoryOut, dependencies=[Depends(require_admin)])
async def update_category(cat_id: int, data: CategoryUpdate, db: AsyncSession = Depends(get_db)):
    return await CategoryService(db).update(cat_id, data)


@router.delete("/{cat_id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete_category(cat_id: int, db: AsyncSession = Depends(get_db)):
    await CategoryService(db).delete(cat_id)
