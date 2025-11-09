"""Application configuration for the '瞬时优品' C2C platform prototype.

This module centralizes tunable settings used across the app.
It follows Google Python Style Guide conventions with clear naming and
type annotations where applicable.
"""

from __future__ import annotations

import os
from pathlib import Path


# Base paths
PROJECT_ROOT: Path = Path(__file__).resolve().parent
DATA_DIR: Path = PROJECT_ROOT / "data"
LOG_DIR: Path = PROJECT_ROOT / "logs"
TEMPLATE_DIR: Path = PROJECT_ROOT / "templates"
STATIC_DIR: Path = PROJECT_ROOT / "static"

# Ensure required directories exist.
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


# Flask configuration
SECRET_KEY: str = os.environ.get("APP_SECRET_KEY", "dev_secret_key_change_me")
DEBUG: bool = True


# Database configuration
DB_PATH: Path = DATA_DIR / "app.db"


# Cache configuration
PRODUCT_CACHE_MAXSIZE: int = 256


# UI/Theme configuration (for templates/static)
THEME_PRIMARY: str = "#FF7F50"  # Coral
THEME_GRADIENT_START: str = "#FF7F50"
THEME_GRADIENT_END: str = "#FFB199"


def database_uri() -> str:
    """Return SQLite database URI for use by sqlite3 module.

    Returns:
        str: File path to the SQLite database.
    """
    return str(DB_PATH)

