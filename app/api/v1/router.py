from fastapi import APIRouter

from app.api.v1.routes import auth, cart, categories, orders, products, users

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(users.router)
router.include_router(categories.router)
router.include_router(products.router)
router.include_router(cart.router)
router.include_router(orders.router)
