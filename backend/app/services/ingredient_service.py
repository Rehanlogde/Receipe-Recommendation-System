from app.db.database import db_session
from app.schemas.ingredient import IngredientResponse


def list_ingredients() -> list[IngredientResponse]:
    with db_session() as conn:
        rows = conn.execute(
            "SELECT id, name, category FROM ingredients ORDER BY category, name"
        ).fetchall()
    return [
        IngredientResponse(id=r["id"], name=r["name"], category=r["category"])
        for r in rows
    ]


def search_ingredients(query: str) -> list[IngredientResponse]:
    needle = query.strip().lower()
    if not needle:
        return list_ingredients()

    like_pattern = f"%{needle}%"
    with db_session() as conn:
        rows = conn.execute(
            """
            SELECT id, name, category
            FROM ingredients
            WHERE lower(name) LIKE ? OR lower(category) LIKE ?
            ORDER BY name
            """,
            (like_pattern, like_pattern),
        ).fetchall()
    return [
        IngredientResponse(id=r["id"], name=r["name"], category=r["category"])
        for r in rows
    ]
