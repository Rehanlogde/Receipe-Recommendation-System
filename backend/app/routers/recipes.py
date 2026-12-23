from fastapi import APIRouter, Depends, Query

from app.routers.auth import get_current_user, optional_user
from app.schemas.auth import UserResponse

from app.schemas.recipe import (
    GenerateRecipeRequest,
    GenerateRecipeResponse,
    RecipeResponse,
    RecommendRecipesRequest,
)
from app.schemas.discovery import DiscoveryRequest, DiscoveryResponse
from app.services.discovery import discover
from app.schemas.video import VideoResponse
from app.services.recipe_generator import get_recipe_generator
from app.services.recipe_service import (
    get_popular_recipes,
    get_recipe_by_id,
    list_recipes,
    recommend_recipes,
)
from app.services.youtube_service import get_video_for_recipe

router = APIRouter(prefix="/api/recipes", tags=["Recipes"])


@router.get("", response_model=list[RecipeResponse])
def get_recipes(
    dietType: str | None = Query(default=None),
    ageGroup: str | None = Query(default=None),
    category: str | None = Query(default=None),
    difficulty: str | None = Query(default=None),
    maxCookTime: int | None = Query(default=None),
    q: str | None = Query(default=None),
) -> list[RecipeResponse]:
    return list_recipes(
        diet_type=dietType,
        age_group=ageGroup,
        category=category,
        difficulty=difficulty,
        max_cook_time=maxCookTime,
        query=q,
    )


@router.get("/popular", response_model=list[RecipeResponse])
def get_popular(
    dietType: str | None = Query(default=None),
    ageGroup: str | None = Query(default=None),
) -> list[RecipeResponse]:
    return get_popular_recipes(diet_type=dietType, age_group=ageGroup)


@router.get("/recommend", response_model=list[RecipeResponse])
def recommend_get(
    ingredients: list[str] = Query(default=[]),
    dietType: str | None = Query(default=None),
    ageGroup: str | None = Query(default=None),
    category: str | None = Query(default=None),
    difficulty: str | None = Query(default=None),
    maxCookTime: int | None = Query(default=None),
) -> list[RecipeResponse]:
    # Support both ?ingredients=a&ingredients=b and ?ingredients=a,b
    flattened: list[str] = []
    for item in ingredients:
        flattened.extend(part.strip() for part in item.split(",") if part.strip())

    return recommend_recipes(
        selected_ingredients=flattened,
        diet_type=dietType,
        age_group=ageGroup,
        category=category,
        difficulty=difficulty,
        max_cook_time=maxCookTime,
    )


@router.post("/recommend", response_model=list[RecipeResponse])
def recommend_post(payload: RecommendRecipesRequest) -> list[RecipeResponse]:
    combined = [*payload.ingredientIds, *payload.ingredients]
    return recommend_recipes(
        selected_ingredients=combined,
        diet_type=payload.dietType,
        age_group=payload.ageGroup,
        category=payload.category,
        difficulty=payload.difficulty,
        max_cook_time=payload.maxCookTime,
    )


@router.post("/generate", response_model=GenerateRecipeResponse)
def generate_recipe(payload: GenerateRecipeRequest, user: UserResponse | None = Depends(optional_user)) -> GenerateRecipeResponse:
    generator = get_recipe_generator(allow_gemini=user is not None)
    return generator.generate(payload)


@router.post("/discover", response_model=DiscoveryResponse, dependencies=[Depends(get_current_user)])
def discover_recipes(payload: DiscoveryRequest) -> DiscoveryResponse:
    return discover(payload)


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: str) -> RecipeResponse:
    return get_recipe_by_id(recipe_id)


@router.get("/{recipe_id}/video", response_model=VideoResponse)
def get_recipe_video(recipe_id: str, user: UserResponse | None = Depends(optional_user)) -> VideoResponse:
    return get_video_for_recipe(recipe_id, allow_lookup=user is not None)
