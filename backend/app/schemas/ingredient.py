from pydantic import BaseModel


class IngredientResponse(BaseModel):
    id: str
    name: str
    category: str
