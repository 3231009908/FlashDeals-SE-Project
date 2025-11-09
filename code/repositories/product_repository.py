"""Product repository for static info and trade info data access."""

from __future__ import annotations

import sqlite3
from typing import List, Optional, Tuple

from ..db import get_connection
from ..models.product import Product
from ..models.trade_info import ProductTradeInfo


class ProductRepository:
    """Encapsulates data access for Product and ProductTradeInfo entities."""

    def create_product(
        self,
        user_id: int,
        title: str,
        description: str,
        category_id: Optional[int],
        image_url: Optional[str],
        created_at: str,
        price: float,
        stock: int,
        status: str,
        updated_at: str,
    ) -> int:
        conn = get_connection()
        try:
            cur = conn.execute(
                "INSERT INTO products (user_id, title, description, category_id, image_url, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, title, description, category_id, image_url, created_at),
            )
            product_id = int(cur.lastrowid)
            conn.execute(
                "INSERT INTO product_trade_info (product_id, price, stock, status, updated_at) VALUES (?, ?, ?, ?, ?)",
                (product_id, price, stock, status, updated_at),
            )
            conn.commit()
            return product_id
        finally:
            conn.close()

    def get_product(self, product_id: int) -> Optional[Tuple[Product, ProductTradeInfo]]:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            p_row = cur.fetchone()
            if not p_row:
                return None
            cur = conn.execute("SELECT * FROM product_trade_info WHERE product_id = ?", (product_id,))
            t_row = cur.fetchone()
            if not t_row:
                return None
            return Product(**dict(p_row)), ProductTradeInfo(**dict(t_row))
        finally:
            conn.close()

    def list_products(self, limit: int = 50) -> List[Tuple[Product, ProductTradeInfo]]:
        conn = get_connection()
        try:
            cur = conn.execute(
                """
                SELECT p.*, t.price, t.stock, t.status, t.updated_at
                FROM products p
                JOIN product_trade_info t ON p.id = t.product_id
                WHERE t.status IN ('on_sale', 'pending_review')
                ORDER BY p.id DESC
                LIMIT ?
                """,
                (limit,),
            )
            results: List[Tuple[Product, ProductTradeInfo]] = []
            for row in cur.fetchall():
                p = Product(
                    id=row["id"],
                    user_id=row["user_id"],
                    title=row["title"],
                    description=row["description"],
                    category_id=row["category_id"],
                    image_url=row["image_url"],
                    created_at=row["created_at"],
                )
                t = ProductTradeInfo(
                    product_id=row["id"],
                    price=row["price"],
                    stock=row["stock"],
                    status=row["status"],
                    updated_at=row["updated_at"],
                )
                results.append((p, t))
            return results
        finally:
            conn.close()

    def update_trade_info(self, product_id: int, *, price: Optional[float] = None, stock: Optional[int] = None, status: Optional[str] = None, updated_at: str = "") -> None:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM product_trade_info WHERE product_id = ?", (product_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Trade info not found for product")
            price = price if price is not None else row["price"]
            stock = stock if stock is not None else row["stock"]
            status = status if status is not None else row["status"]
            conn.execute(
                "UPDATE product_trade_info SET price = ?, stock = ?, status = ?, updated_at = ? WHERE product_id = ?",
                (price, stock, status, updated_at, product_id),
            )
            conn.commit()
        finally:
            conn.close()

    def list_user_products(self, user_id: int) -> List[Tuple[Product, ProductTradeInfo]]:
        conn = get_connection()
        try:
            cur = conn.execute(
                """
                SELECT p.*, t.price, t.stock, t.status, t.updated_at
                FROM products p
                JOIN product_trade_info t ON p.id = t.product_id
                WHERE p.user_id = ?
                ORDER BY p.id DESC
                """,
                (user_id,),
            )
            results: List[Tuple[Product, ProductTradeInfo]] = []
            for row in cur.fetchall():
                p = Product(
                    id=row["id"],
                    user_id=row["user_id"],
                    title=row["title"],
                    description=row["description"],
                    category_id=row["category_id"],
                    image_url=row["image_url"],
                    created_at=row["created_at"],
                )
                t = ProductTradeInfo(
                    product_id=row["id"],
                    price=row["price"],
                    stock=row["stock"],
                    status=row["status"],
                    updated_at=row["updated_at"],
                )
                results.append((p, t))
            return results
        finally:
            conn.close()

