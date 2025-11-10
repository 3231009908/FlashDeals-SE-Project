"""Flask web application entrypoint for '瞬时优品' C2C platform prototype.

Implements core routes reflecting the UML and UI design:
- Authentication (login, register)
- Home/product browsing
- Product publish and management
- Product detail/contact
- Personal center and messaging center
"""

from __future__ import annotations

import os
from typing import Optional

from flask import Flask, flash, redirect, render_template, request, session, url_for

from .config import SECRET_KEY, DEBUG
from .db import init_db, seed_categories
from .repositories.favorite_repository import FavoriteRepository
from .repositories.message_repository import MessageRepository
from .repositories.product_repository import ProductRepository
from .repositories.user_repository import UserRepository
from .services.auth_service import AuthService
from .services.message_service import MessageService
from .services.notification_service import NotificationService
from .services.product_service import ProductService


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = SECRET_KEY
    # Important: Disable debug mode to avoid shadowing Python's stdlib 'code' module
    # by our package named 'code', which Werkzeug's debug console depends on.
    app.debug = False

    # Initialize db and seed category data
    init_db()
    seed_categories(["数码", "家居", "服饰", "书籍", "美妆", "运动", "其他"])

    # Wire repositories and services
    user_repo = UserRepository()
    product_repo = ProductRepository()
    favorite_repo = FavoriteRepository()
    message_repo = MessageRepository()

    auth = AuthService(user_repo)
    product = ProductService(product_repo)
    notifier = NotificationService()
    notifier.start()
    message = MessageService(message_repo, notifier)

    @app.context_processor
    def inject_user():
        return {"current_nickname": session.get("nickname")}

    @app.route("/")
    def home():
        items = product.list(limit=60)
        return render_template("home.html", items=items)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username_or_phone = request.form.get("account", "").strip()
            password = request.form.get("password", "").strip()
            try:
                user = auth.login(username_or_phone, password)
                flash("登录成功", "success")
                return redirect(url_for("home"))
            except Exception as exc:  # noqa: BLE001
                flash(str(exc), "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        auth.logout()
        flash("已退出登录", "info")
        return redirect(url_for("home"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            phone = request.form.get("phone", "").strip()
            password = request.form.get("password", "").strip()
            code = request.form.get("code", "").strip()
            if code != "123456":
                flash("验证码错误（演示用：请输入 123456）", "error")
            else:
                try:
                    user_id = auth.register(username, password, phone, nickname=username)
                    session["user_id"] = user_id
                    session["nickname"] = username
                    flash("注册成功并已登录", "success")
                    return redirect(url_for("home"))
                except Exception as exc:  # noqa: BLE001
                    flash(str(exc), "error")
        return render_template("register.html")

    @app.route("/publish", methods=["GET", "POST"])
    def publish():
        if not auth.current_user():
            flash("请先登录后再发布商品", "error")
            return redirect(url_for("login"))
        if request.method == "POST":
            form = request.form
            title = form.get("title", "").strip()
            description = form.get("description", "").strip()
            price = float(form.get("price", "0") or 0)
            stock = int(form.get("stock", "1") or 1)
            category_id = int(form.get("category_id", "0") or 0) or None
            image_url = form.get("image_url", "").strip() or None
            user = auth.current_user()
            assert user is not None
            pid = product.create(
                user_id=user.id,
                title=title,
                description=description,
                category_id=category_id,
                image_url=image_url,
                price=price,
                stock=stock,
            )
            flash("发布成功，待审核", "success")
            return redirect(url_for("product_detail", product_id=pid))
        return render_template("publish.html")

    @app.route("/product/<int:product_id>")
    def product_detail(product_id: int):
        data = product.get(product_id)
        if not data:
            flash("商品不存在", "error")
            return redirect(url_for("home"))
        p, t = data
        return render_template("product_detail.html", item=(p, t))

    @app.route("/product/<int:product_id>/want", methods=["POST"])
    def product_want(product_id: int):
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        data = product.get(product_id)
        if not data:
            flash("商品不存在", "error")
            return redirect(url_for("home"))
        p, _ = data
        content = request.form.get("content", "我想要这件商品！")
        message.send_message(buyer_id=user.id, seller_id=p.user_id, product_id=p.id, role="buyer", content=content)
        flash("已向卖家发送购买意向", "success")
        return redirect(url_for("messages"))

    @app.route("/manage")
    def manage():
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        items = product.list_for_user(user.id)
        return render_template("manage.html", items=items)

    @app.route("/manage/<int:product_id>/on_sale", methods=["POST"]) 
    def manage_on_sale(product_id: int):
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        product.mark_on_sale(product_id)
        flash("商品已上架", "success")
        return redirect(url_for("manage"))

    @app.route("/manage/<int:product_id>/sold", methods=["POST"]) 
    def manage_sold(product_id: int):
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        product.mark_sold(product_id)
        flash("商品已标记为售出", "success")
        return redirect(url_for("manage"))

    @app.route("/manage/<int:product_id>/archive", methods=["POST"]) 
    def manage_archive(product_id: int):
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        product.archive(product_id)
        flash("商品已下架", "success")
        return redirect(url_for("manage"))

    @app.route("/my")
    def my():
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        # Simple metrics: counts from lists
        items = product.list_for_user(user.id)
        total_on_sale = sum(1 for _, t in items if t.status == "on_sale")
        total_sold = sum(1 for _, t in items if t.status == "sold")
        total_archived = sum(1 for _, t in items if t.status == "archived")
        return render_template(
            "my.html",
            metrics={
                "on_sale": total_on_sale,
                "sold": total_sold,
                "archived": total_archived,
                "published": len(items),
            },
            items=items,
        )

    @app.route("/messages")
    def messages():
        user = auth.current_user()
        if not user:
            flash("请先登录", "error")
            return redirect(url_for("login"))
        as_buyer = message.list_as_buyer(user.id)
        as_seller = message.list_as_seller(user.id)
        return render_template("messages.html", as_buyer=as_buyer, as_seller=as_seller)

    return app


if __name__ == "__main__":
    # Allow running via `python app.py` in development
    app = create_app()
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
