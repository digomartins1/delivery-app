from .auth import router as auth_router
from .products import router as products_router
from .catalog import router as catalog_router
from .orders import router as orders_router
from .loyalty import router as loyalty_router
from .store import router as store_router

__all__ = [
    "auth_router",
    "products_router",
    "catalog_router",
    "orders_router",
    "loyalty_router",
    "store_router"
]