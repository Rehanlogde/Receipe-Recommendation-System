from typing import Literal
from pydantic import BaseModel, Field


class RecipeIngredientSchema(BaseModel):
    ingredientId: str
    name: str
    quantity: str
    unit: str | None = None


class CookingStepSchema(BaseModel):
    order: int
    instruction: str
    durationMinutes: int | None = None


class RecipeResponse(BaseModel):
    id: str
    title: str
    description: str
    category: str
    cookTimeMinutes: int
    servings: int
    difficulty: str
    dietType: str = "veg"
    ageGroup: str = "all"
    ingredients: list[RecipeIngredientSchema]
    steps: list[CookingStepSchema]
    videoId: str | None = None
    imageUrl: str | None = None


class RecommendRecipesRequest(BaseModel):
    ingredientIds: list[str] = Field(default_factory=list)
    ingredients: list[str] = Field(default_factory=list)
    dietType: str | None = None
    ageGroup: str | None = None
    category: str | None = None
    difficulty: str | None = None
    maxCookTime: int | None = None


class GenerateRecipeRequest(BaseModel):
    spiceLevel: Literal['any', 'non_spicy', 'spicy'] = 'any'
    ingredients: list[str] = Field(default_factory=list)
    dietType: str | None = None
    ageGroup: str | None = None
    category: str | None = None
    servings: int = Field(default=2, ge=1, le=12)


class GenerateRecipeResponse(BaseModel):
    recipe: RecipeResponse
    generatedBy: str
    isAiGenerated: bool
    notice: str
