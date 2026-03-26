"""Seed the database with sample data. Run: python -m scripts.seed"""
import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import async_session, engine
from app.models import Category, Product, User, UserRole


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        db: AsyncSession

        # Admin user
        admin = User(
            email="admin@example.com",
            hashed_password=hash_password("admin123"),
            full_name="Admin User",
            role=UserRole.ADMIN,
        )
        # Customer
        customer = User(
            email="customer@example.com",
            hashed_password=hash_password("customer123"),
            full_name="Jane Doe",
            role=UserRole.CUSTOMER,
        )
        db.add_all([admin, customer])
        await db.flush()

        # Categories
        electronics = Category(name="Electronics", description="Gadgets and devices")
        clothing = Category(name="Clothing", description="Apparel and accessories")
        books = Category(name="Books", description="Physical and digital books")
        db.add_all([electronics, clothing, books])
        await db.flush()

        # Products
        products = [
            Product(name="Wireless Headphones", description="Noise-cancelling Bluetooth headphones", price=79.99, stock=50, category_id=electronics.id),
            Product(name="USB-C Hub", description="7-in-1 USB-C adapter", price=34.99, stock=120, category_id=electronics.id),
            Product(name="Cotton T-Shirt", description="100% organic cotton", price=19.99, stock=200, category_id=clothing.id),
            Product(name="Running Shoes", description="Lightweight running shoes", price=89.99, stock=75, category_id=clothing.id),
            Product(name="Python Cookbook", description="Recipes for mastering Python 3", price=39.99, stock=60, category_id=books.id),
        ]
        db.add_all(products)
        await db.commit()

    await engine.dispose()
    print("Seed data inserted successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
