"""Product-related business logic, including caching and status transitions."""

from __future__ import annotations

import time
from typing import List, Optional, Tuple

from ..config import PRODUCT_CACHE_MAXSIZE
from ..models.product import Product
from ..models.trade_info import ProductTradeInfo
from ..repositories.product_repository import ProductRepository
from .cache import LRUCache


class ProductService:
    """Provides product creation, retrieval, listing and status updates."""

    def __init__(self, product_repo: ProductRepository):
        self._repo = product_repo
        self._cache: LRUCache[int, Tuple[Product, ProductTradeInfo]] = LRUCache(
            maxsize=PRODUCT_CACHE_MAXSIZE
        )

    def create(
        self,
        user_id: int,
        title: str,
        description: str,
        category_id: Optional[int],
        image_url: Optional[str],
        price: float,
        stock: int,
    ) -> int:
        created_at = time.strftime("%Y-%m-%d %H:%M:%S")
        updated_at = created_at
        product_id = self._repo.create_product(
            user_id=user_id,
            title=title,
            description=description,
            category_id=category_id,
            image_url=image_url,
            created_at=created_at,
            price=price,
            stock=stock,
            status="pending_review",
            updated_at=updated_at,
        )
        # Warm cache
        result = self._repo.get_product(product_id)
        if result:
            self._cache.put(product_id, result)
        return product_id

    def get(self, product_id: int) -> Optional[Tuple[Product, ProductTradeInfo]]:
        cached = self._cache.get(product_id)
        if cached:
            return cached
        result = self._repo.get_product(product_id)
        if result:
            self._cache.put(product_id, result)
        return result

    def list(self, limit: int = 50) -> List[Tuple[Product, ProductTradeInfo]]:
        return self._repo.list_products(limit=limit)

    def list_for_user(self, user_id: int) -> List[Tuple[Product, ProductTradeInfo]]:
        return self._repo.list_user_products(user_id)

    def mark_on_sale(self, product_id: int) -> None:
        self._repo.update_trade_info(
            product_id, status="on_sale", updated_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        # Update cache
        result = self._repo.get_product(product_id)
        if result:
            self._cache.put(product_id, result)

    def mark_sold(self, product_id: int) -> None:
        self._repo.update_trade_info(
            product_id, status="sold", updated_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        result = self._repo.get_product(product_id)
        if result:
            self._cache.put(product_id, result)

    def archive(self, product_id: int) -> None:
        self._repo.update_trade_info(
            product_id, status="archived", updated_at=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        result = self._repo.get_product(product_id)
        if result:
            self._cache.put(product_id, result)

