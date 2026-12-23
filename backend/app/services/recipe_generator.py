from abc import ABC, abstractmethod
import re
import uuid

from app.core.config import settings
from app.schemas.discovery import DiscoveryRequest
from app.services.discovery import discover
from app.schemas.recipe import (
    CookingStepSchema,
    GenerateRecipeRequest,
    GenerateRecipeResponse,
    RecipeIngredientSchema,
    RecipeResponse,
)


def _clean_name(raw: str) -> str:
    cleaned = re.sub(r"^(ing-|custom-)", "", raw.strip().lower())
    cleaned = cleaned.replace("-", " ").replace("_", " ")
    return " ".join(cleaned.split()).title()


class BaseRecipeGenerator(ABC):
    """Abstract interface for recipe generation providers (Rule-based or GenAI)."""

    @abstractmethod
    def generate(self, request: GenerateRecipeRequest) -> GenerateRecipeResponse:
        raise NotImplementedError


class RuleBasedRecipeGenerator(BaseRecipeGenerator):
    """Deterministic rule-based recipe generator used when no GenAI API key is set."""

    def generate(self, request: GenerateRecipeRequest) -> GenerateRecipeResponse:
        cleaned = [_clean_name(item) for item in request.ingredients if item.strip()]
        if not cleaned:
            cleaned = ["Onion", "Tomato", "Cumin", "Cooking Oil", "Salt"]

        diet = (request.dietType or "veg").strip().lower()
        if diet in ("nonveg", "non_veg", "non-veg", "non vegetarian"):
            diet = "non_veg"
        else:
            diet = "veg"

        age_group = (request.ageGroup or "all").strip().lower()
        if age_group not in ("all", "child", "adult", "senior"):
            age_group = "all"

        category = (request.category or "Dinner").strip().title()
        main_items = cleaned[:3]
        title_base = " & ".join(main_items[:2]) if len(main_items) >= 2 else main_items[0]

        if category.lower() == "soup":
            title = f"Warm {title_base} Soup"
            cook_time = 25
        elif category.lower() == "breakfast":
            title = f"Quick {title_base} Skillet"
            cook_time = 20
        else:
            title = f"Homestyle {title_base} Stir-Fry"
            cook_time = 25

        spice_note = (
            "mildly spiced for easy digestion"
            if age_group in ("child", "senior")
            else "seasoned with everyday kitchen spices"
        )
        description = (
            f"A simple {diet.replace('_', '-')} {category.lower()} dish made with "
            f"{', '.join(cleaned[:4])}, {spice_note}."
        )

        recipe_ingredients: list[RecipeIngredientSchema] = []
        for raw, display in zip(
            [item for item in request.ingredients if item.strip()] or cleaned,
            cleaned,
        ):
            slug = re.sub(r"[^a-z0-9]+", "-", display.lower()).strip("-")
            ing_id = raw if raw.startswith(("ing-", "custom-")) else f"custom-{slug}"
            recipe_ingredients.append(
                RecipeIngredientSchema(
                    ingredientId=ing_id,
                    name=display,
                    quantity="1" if len(cleaned) > 1 else "2",
                    unit="portion",
                )
            )

        # Ensure basic pantry staples are represented in instructions
        lead_ing = cleaned[0]
        rest_ings = ", ".join(cleaned[1:]) if len(cleaned) > 1 else "seasoning"
        steps = [
            CookingStepSchema(
                order=1,
                instruction=f"Wash, chop, and prep {lead_ing} along with {rest_ings}.",
                durationMinutes=5,
            ),
            CookingStepSchema(
                order=2,
                instruction=f"Heat a little oil or ghee in a pan and saute {lead_ing} over medium heat.",
                durationMinutes=6,
            ),
            CookingStepSchema(
                order=3,
                instruction=(
                    f"Add {rest_ings} with a pinch of salt. Cover and cook until tender "
                    f"and aromatic."
                ),
                durationMinutes=10,
            ),
            CookingStepSchema(
                order=4,
                instruction="Taste, adjust seasoning, and serve warm.",
                durationMinutes=2,
            ),
        ]

        recipe = RecipeResponse(
            id=f"gen-{uuid.uuid4().hex[:8]}",
            title=title,
            description=description,
            category=category,
            cookTimeMinutes=cook_time,
            servings=request.servings,
            difficulty="Easy",
            dietType=diet,
            ageGroup=age_group,
            ingredients=recipe_ingredients,
            steps=steps,
            videoId=None,
            imageUrl=None,
        )

        return GenerateRecipeResponse(
            recipe=recipe,
            generatedBy="rule_based_fallback",
            isAiGenerated=False,
            notice=(
                "Generated using the deterministic rule-based fallback. "
                "Actual GenAI recipe generation requires configuring GEMINI_API_KEY or OPENAI_API_KEY."
            ),
        )


class GeminiRecipeGenerator(BaseRecipeGenerator):
    def generate(self, request: GenerateRecipeRequest) -> GenerateRecipeResponse:
        names = [_clean_name(item) for item in request.ingredients if item.strip()]
        diet = (request.dietType or "any").lower().replace("-", "_")
        if diet in ("nonveg", "non vegetarian"):
            diet = "non_veg"
        if diet == "vegetarian":
            diet = "veg"
        group = (request.ageGroup or "all").lower()
        query = f"Make a {request.category or 'meal'}" + (" using " + ", ".join(names) if names else "")
        ideas = discover(DiscoveryRequest(text=query, intent="prompt", ingredients=names,
                         servings=request.servings, dietType=diet if diet in ("veg", "non_veg") else "any",
                         ageGroup=group if group in ("adult", "child", "senior") else "all",
                         spiceLevel=request.spiceLevel))
        if ideas.source == "gemini" and ideas.recipes:
            return GenerateRecipeResponse(recipe=ideas.recipes[0], generatedBy="gemini",
                                          isAiGenerated=True, notice="Generated with Gemini.")
        return RuleBasedRecipeGenerator().generate(request)


def get_recipe_generator(*, allow_gemini: bool = True) -> BaseRecipeGenerator:
    if allow_gemini and settings.genai_provider == "gemini" and settings.gemini_api_key:
        return GeminiRecipeGenerator()
    return RuleBasedRecipeGenerator()
