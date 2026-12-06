from fastapi import APIRouter, Query

from app.schemas.ingredient import IngredientResponse
from app.services.ingredient_service import list_ingredients, search_ingredients

router = APIRouter(prefix="/api/ingredients", tags=["Ingredients"])


@router.get("", response_model=list[IngredientResponse])
def get_all_ingredients() -> list[IngredientResponse]:
    return list_ingredients()


@router.get("/search", response_model=list[IngredientResponse])
def search_ingredients_endpoint(
    q: str = Query(default="", description="Search query"),
    query: str = Query(default="", description="Alias for search query"),
) -> list[IngredientResponse]:
    effective_query = q if q else query
    return search_ingredients(effective_query)
