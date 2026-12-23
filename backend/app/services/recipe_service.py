import re
from fastapi import HTTPException, status

from app.db.database import db_session
from app.schemas.recipe import (
    CookingStepSchema,
    RecipeIngredientSchema,
    RecipeResponse,
)


def _normalize_ingredient_token(raw: str) -> str:
    cleaned = raw.strip().lower()
    cleaned = re.sub(r"^(ing-|custom-)", "", cleaned)
    cleaned = cleaned.replace("-", " ").replace("_", " ")
    return " ".join(cleaned.split())


def _hydrate_recipes(conn, recipe_rows) -> list[RecipeResponse]:
    if not recipe_rows:
        return []

    recipe_ids = [r["id"] for r in recipe_rows]
    placeholders = ",".join("?" for _ in recipe_ids)

    ing_rows = conn.execute(
        f"""
        SELECT recipe_id, ingredient_id, name, quantity, unit
        FROM recipe_ingredients
        WHERE recipe_id IN ({placeholders})
        ORDER BY id
        """,
        recipe_ids,
    ).fetchall()

    step_rows = conn.execute(
        f"""
        SELECT recipe_id, step_order, instruction, duration_minutes
        FROM cooking_steps
        WHERE recipe_id IN ({placeholders})
        ORDER BY step_order
        """,
        recipe_ids,
    ).fetchall()

    ings_by_recipe: dict[str, list[RecipeIngredientSchema]] = {rid: [] for rid in recipe_ids}
    for row in ing_rows:
        ings_by_recipe[row["recipe_id"]].append(
            RecipeIngredientSchema(
                ingredientId=row["ingredient_id"],
                name=row["name"],
                quantity=row["quantity"],
                unit=row["unit"],
            )
        )

    steps_by_recipe: dict[str, list[CookingStepSchema]] = {rid: [] for rid in recipe_ids}
    for row in step_rows:
        steps_by_recipe[row["recipe_id"]].append(
            CookingStepSchema(
                order=row["step_order"],
                instruction=row["instruction"],
                durationMinutes=row["duration_minutes"],
            )
        )

    return [
        RecipeResponse(
            id=r["id"],
            title=r["title"],
            description=r["description"],
            category=r["category"],
            cookTimeMinutes=r["cook_time_minutes"],
            servings=r["servings"],
            difficulty=r["difficulty"],
            dietType=r["diet_type"],
            ageGroup=r["age_group"],
            ingredients=ings_by_recipe.get(r["id"], []),
            steps=steps_by_recipe.get(r["id"], []),
            videoId=r["video_id"],
            imageUrl=r["image_url"],
        )
        for r in recipe_rows
    ]


def _build_filter_clause(
    *,
    diet_type: str | None = None,
    age_group: str | None = None,
    category: str | None = None,
    difficulty: str | None = None,
    max_cook_time: int | None = None,
    query: str | None = None,
) -> tuple[str, list]:
    clauses: list[str] = []
    params: list = []

    if diet_type and diet_type.strip().lower() not in ("all", "any", ""):
        normalized_diet = diet_type.strip().lower().replace("-", "_")
        if normalized_diet in ("nonveg", "non_veg", "non vegetarian"):
            normalized_diet = "non_veg"
        elif normalized_diet in ("veg", "vegetarian"):
            normalized_diet = "veg"
        clauses.append("lower(diet_type) = ?")
        params.append(normalized_diet)

    if age_group and age_group.strip().lower() not in ("all", "any", ""):
        normalized_age = age_group.strip().lower()
        # Recipes tagged 'all' are suitable for every age group
        clauses.append("(lower(age_group) = ? OR lower(age_group) = 'all')")
        params.append(normalized_age)

    if category and category.strip().lower() not in ("all", "any", ""):
        clauses.append("lower(category) = ?")
        params.append(category.strip().lower())

    if difficulty and difficulty.strip().lower() not in ("all", "any", ""):
        clauses.append("lower(difficulty) = ?")
        params.append(difficulty.strip().lower())

    if max_cook_time is not None and max_cook_time > 0:
        clauses.append("cook_time_minutes <= ?")
        params.append(max_cook_time)

    if query and query.strip():
        like = f"%{query.strip().lower()}%"
        clauses.append("(lower(title) LIKE ? OR lower(description) LIKE ?)")
        params.extend([like, like])

    if not clauses:
        return "", params
    return "WHERE " + " AND ".join(clauses), params


def list_recipes(
    *,
    diet_type: str | None = None,
    age_group: str | None = None,
    category: str | None = None,
    difficulty: str | None = None,
    max_cook_time: int | None = None,
    query: str | None = None,
) -> list[RecipeResponse]:
    where_sql, params = _build_filter_clause(
        diet_type=diet_type,
        age_group=age_group,
        category=category,
        difficulty=difficulty,
        max_cook_time=max_cook_time,
        query=query,
    )
    with db_session() as conn:
        rows = conn.execute(
            f"SELECT * FROM recipes {where_sql} ORDER BY is_popular DESC, title ASC",
            params,
        ).fetchall()
        return _hydrate_recipes(conn, rows)


def get_popular_recipes(
    *,
    diet_type: str | None = None,
    age_group: str | None = None,
    limit: int = 6,
) -> list[RecipeResponse]:
    where_sql, params = _build_filter_clause(
        diet_type=diet_type,
        age_group=age_group,
    )
    with db_session() as conn:
        rows = conn.execute(
            f"""
            SELECT * FROM recipes
            {where_sql}
            ORDER BY is_popular DESC, cook_time_minutes ASC
            LIMIT ?
            """,
            [*params, limit],
        ).fetchall()
        return _hydrate_recipes(conn, rows)


def get_recipe_by_id(recipe_id: str) -> RecipeResponse:
    with db_session() as conn:
        if recipe_id.startswith('gen-'):
            saved = conn.execute('SELECT recipe_json FROM generated_recipes WHERE id = ?', (recipe_id,)).fetchone()
            if saved:
                return RecipeResponse.model_validate_json(saved['recipe_json'])
        row = conn.execute(
            "SELECT * FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe not found: {recipe_id}",
            )
        return _hydrate_recipes(conn, [row])[0]


def _ingredient_matches(selected_tokens: set[str], recipe_ing: RecipeIngredientSchema) -> bool:
    if recipe_ing.ingredientId.lower() in selected_tokens:
        return True
    item_id_norm = _normalize_ingredient_token(recipe_ing.ingredientId)
    item_name_norm = recipe_ing.name.strip().lower()

    for token in selected_tokens:
        norm = _normalize_ingredient_token(token)
        if not norm:
            continue
        if norm == item_id_norm or norm == item_name_norm or norm in item_name_norm:
            return True
    return False


def recommend_recipes(
    *,
    selected_ingredients: list[str],
    diet_type: str | None = None,
    age_group: str | None = None,
    category: str | None = None,
    difficulty: str | None = None,
    max_cook_time: int | None = None,
) -> list[RecipeResponse]:
    candidates = list_recipes(
        diet_type=diet_type,
        age_group=age_group,
        category=category,
        difficulty=difficulty,
        max_cook_time=max_cook_time,
    )

    tokens = {item.strip().lower() for item in selected_ingredients if item.strip()}
    if not tokens:
        return candidates

    scored: list[tuple[int, int, RecipeResponse]] = []
    for recipe in candidates:
        matched_count = sum(
            1 for ing in recipe.ingredients if _ingredient_matches(tokens, ing)
        )
        if matched_count > 0:
            missing_count = max(0, len(recipe.ingredients) - matched_count)
            scored.append((matched_count, -missing_count, recipe))

    scored.sort(key=lambda entry: (entry[0], entry[1]), reverse=True)
    return [entry[2] for entry in scored]
