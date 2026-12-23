import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import settings


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    """Create a SQLite connection with row_factory and foreign keys enabled."""
    target = db_path or settings.resolved_database_path
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Context manager that commits on success and rolls back on error."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    """Initialize SQLite tables if they do not already exist."""
    with db_session(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                photo_url TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS ingredients (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS recipes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                cook_time_minutes INTEGER NOT NULL,
                servings INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                diet_type TEXT NOT NULL DEFAULT 'veg',
                age_group TEXT NOT NULL DEFAULT 'all',
                is_popular INTEGER NOT NULL DEFAULT 0,
                video_id TEXT,
                image_url TEXT
            );

            CREATE TABLE IF NOT EXISTS recipe_ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id TEXT NOT NULL,
                ingredient_id TEXT NOT NULL,
                name TEXT NOT NULL,
                quantity TEXT NOT NULL,
                unit TEXT,
                FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS cooking_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id TEXT NOT NULL,
                step_order INTEGER NOT NULL,
                instruction TEXT NOT NULL,
                duration_minutes INTEGER,
                FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS generated_recipes (
                id TEXT PRIMARY KEY,
                recipe_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tutorial_cache (
                recipe_id TEXT PRIMARY KEY,
                video_id TEXT NOT NULL,
                title TEXT NOT NULL,
                channel TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS videos (
                id TEXT PRIMARY KEY,
                recipe_id TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                youtube_video_id TEXT,
                channel_name TEXT,
                FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_recipes_category ON recipes(category);
            CREATE INDEX IF NOT EXISTS idx_recipes_diet_type ON recipes(diet_type);
            CREATE INDEX IF NOT EXISTS idx_recipes_age_group ON recipes(age_group);
            CREATE INDEX IF NOT EXISTS idx_recipe_ingredients_recipe_id ON recipe_ingredients(recipe_id);
            CREATE INDEX IF NOT EXISTS idx_cooking_steps_recipe_id ON cooking_steps(recipe_id);
            """
        )
