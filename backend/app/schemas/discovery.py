from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints

from app.schemas.recipe import RecipeResponse

Intent = Literal["ingredients", "recipe", "prompt"]
Heat = Literal["spicy", "non_spicy"]
Label = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]


class DiscoveryRequest(BaseModel):
    text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=600)
    ]
    intent: Intent
    ingredients: list[Label] = Field(default_factory=list, max_length=60)
    dietType: Literal["any", "veg", "non_veg"] = "any"
    ageGroup: Literal["all", "child", "adult", "senior"] = "all"
    spiceLevel: Literal["any", "spicy", "non_spicy"] = "any"
    servings: int = Field(default=2, ge=1, le=12)


class DiscoveryResponse(BaseModel):
    intent: Intent
    source: Literal["gemini", "catalog"]
    recipes: list[RecipeResponse]


class MealIngredient(BaseModel):
    name: Label
    quantity: Label
    unit: str


class MealStep(BaseModel):
    instruction: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1200)
    ]
    durationMinutes: int = Field(ge=0, le=1440)


class Meal(BaseModel):
    title: Label
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=600)
    ]
    category: Label
    cookTimeMinutes: int = Field(ge=1, le=1440)
    difficulty: Literal["Easy", "Medium", "Hard"]
    dietType: Literal["veg", "non_veg"]
    ageGroup: Literal["all", "child", "adult", "senior"]
    spiceLevel: Heat
    ingredients: list[MealIngredient] = Field(min_length=1, max_length=32)
    steps: list[MealStep] = Field(min_length=1, max_length=20)


class MealIdeas(BaseModel):
    intent: Intent
    recipes: list[Meal] = Field(max_length=4)
