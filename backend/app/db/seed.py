from pathlib import Path

from app.core.security import hash_password
from app.db.database import db_session


SEED_INGREDIENTS = [
    ("ing-onion", "Onion", "Vegetable"),
    ("ing-tomato", "Tomato", "Vegetable"),
    ("ing-potato", "Potato", "Vegetable"),
    ("ing-garlic", "Garlic", "Vegetable"),
    ("ing-ginger", "Ginger", "Vegetable"),
    ("ing-green-chilli", "Green chilli", "Vegetable"),
    ("ing-spinach", "Spinach", "Vegetable"),
    ("ing-capsicum", "Capsicum", "Vegetable"),
    ("ing-rice", "Rice", "Grain"),
    ("ing-atta", "Wheat flour", "Grain"),
    ("ing-toor-dal", "Toor dal", "Lentil"),
    ("ing-moong-dal", "Moong dal", "Lentil"),
    ("ing-paneer", "Paneer", "Dairy"),
    ("ing-curd", "Curd", "Dairy"),
    ("ing-ghee", "Ghee", "Dairy"),
    ("ing-milk", "Milk", "Dairy"),
    ("ing-cumin", "Cumin", "Spice"),
    ("ing-turmeric", "Turmeric", "Spice"),
    ("ing-chilli-powder", "Red chilli powder", "Spice"),
    ("ing-garam-masala", "Garam masala", "Spice"),
    ("ing-mustard", "Mustard seeds", "Spice"),
    ("ing-oil", "Cooking oil", "Staple"),
    ("ing-salt", "Salt", "Staple"),
    ("ing-lemon", "Lemon", "Fruit"),
    ("ing-egg", "Egg", "Protein"),
    ("ing-chicken", "Chicken", "Protein"),
    ("ing-fish", "Fish", "Protein"),
]


SEED_RECIPES = [
    {
        "id": "recipe-dal-tadka",
        "title": "Dal Tadka",
        "description": "Comforting yellow dal tempered with cumin, garlic and ghee.",
        "category": "Lunch",
        "cook_time_minutes": 35,
        "servings": 4,
        "difficulty": "Easy",
        "diet_type": "veg",
        "age_group": "all",
        "is_popular": 1,
        "video_id": "video-dal-tadka",
        "image_url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-toor-dal", "Toor dal", "1", "cup"),
            ("ing-onion", "Onion", "1", "medium"),
            ("ing-tomato", "Tomato", "2", None),
            ("ing-garlic", "Garlic", "4", "cloves"),
            ("ing-cumin", "Cumin", "1", "tsp"),
            ("ing-turmeric", "Turmeric", "1/2", "tsp"),
            ("ing-ghee", "Ghee", "1", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Wash the dal and pressure cook it with turmeric until soft.", 15),
            (2, "Heat ghee. Add cumin and garlic. Then add onion and tomato.", 8),
            (3, "Mix the tempering into the dal. Add salt and simmer for 5 minutes.", 5),
        ],
    },
    {
        "id": "recipe-aloo-paratha",
        "title": "Aloo Paratha",
        "description": "Soft wheat flatbread stuffed with spiced potato.",
        "category": "Breakfast",
        "cook_time_minutes": 40,
        "servings": 4,
        "difficulty": "Medium",
        "diet_type": "veg",
        "age_group": "child",
        "is_popular": 1,
        "video_id": "video-aloo-paratha",
        "image_url": "https://images.unsplash.com/photo-1626074353765-517a681e40be?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-atta", "Wheat flour", "2", "cups"),
            ("ing-potato", "Potato", "3", "boiled"),
            ("ing-green-chilli", "Green chilli", "2", None),
            ("ing-cumin", "Cumin", "1", "tsp"),
            ("ing-ghee", "Ghee", "2", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Knead a soft dough with wheat flour, salt and water.", 10),
            (2, "Mash potatoes with chilli, cumin and salt.", None),
            (3, "Fill dough balls with potato mix. Roll and cook on a tawa with ghee.", 15),
        ],
    },
    {
        "id": "recipe-veg-pulao",
        "title": "Vegetable Pulao",
        "description": "Fragrant rice cooked with vegetables and whole spices.",
        "category": "Lunch",
        "cook_time_minutes": 30,
        "servings": 3,
        "difficulty": "Easy",
        "diet_type": "veg",
        "age_group": "adult",
        "is_popular": 1,
        "video_id": "video-veg-pulao",
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-rice", "Rice", "1.5", "cups"),
            ("ing-onion", "Onion", "1", None),
            ("ing-capsicum", "Capsicum", "1", None),
            ("ing-potato", "Potato", "1", None),
            ("ing-cumin", "Cumin", "1", "tsp"),
            ("ing-oil", "Cooking oil", "2", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Rinse rice and soak for 15 minutes.", 15),
            (2, "Saute cumin, onion and vegetables in oil.", 6),
            (3, "Add rice, water and salt. Cook until the rice is fluffy.", 12),
        ],
    },
    {
        "id": "recipe-palak-paneer",
        "title": "Palak Paneer",
        "description": "Paneer cubes in a mild spinach gravy.",
        "category": "Dinner",
        "cook_time_minutes": 45,
        "servings": 4,
        "difficulty": "Medium",
        "diet_type": "veg",
        "age_group": "adult",
        "is_popular": 1,
        "video_id": "video-palak-paneer",
        "image_url": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-spinach", "Spinach", "1", "bunch"),
            ("ing-paneer", "Paneer", "200", "g"),
            ("ing-onion", "Onion", "1", None),
            ("ing-tomato", "Tomato", "1", None),
            ("ing-garlic", "Garlic", "4", "cloves"),
            ("ing-ginger", "Ginger", "1", "inch"),
            ("ing-garam-masala", "Garam masala", "1/2", "tsp"),
            ("ing-oil", "Cooking oil", "2", "tbsp"),
        ],
        "steps": [
            (1, "Blanch spinach, then blend it into a smooth puree.", 8),
            (2, "Cook onion, ginger, garlic and tomato. Add the spinach puree.", 12),
            (3, "Add paneer cubes and garam masala. Simmer gently.", 6),
        ],
    },
    {
        "id": "recipe-tomato-rasam",
        "title": "Tomato Rasam",
        "description": "Light, tangy South Indian soup with tomato and spices.",
        "category": "Soup",
        "cook_time_minutes": 25,
        "servings": 4,
        "difficulty": "Easy",
        "diet_type": "veg",
        "age_group": "senior",
        "is_popular": 0,
        "video_id": "video-tomato-rasam",
        "image_url": "https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-tomato", "Tomato", "3", None),
            ("ing-garlic", "Garlic", "3", "cloves"),
            ("ing-toor-dal", "Toor dal", "2", "tbsp"),
            ("ing-cumin", "Cumin", "1", "tsp"),
            ("ing-mustard", "Mustard seeds", "1/2", "tsp"),
            ("ing-turmeric", "Turmeric", "1/4", "tsp"),
            ("ing-lemon", "Lemon", "1/2", None),
        ],
        "steps": [
            (1, "Boil tomatoes with garlic, turmeric and a little dal water.", 10),
            (2, "Mash the tomatoes. Add cumin and salt.", None),
            (3, "Temper mustard seeds. Finish with lemon juice.", 3),
        ],
    },
    {
        "id": "recipe-curd-rice",
        "title": "Curd Rice",
        "description": "Cooling rice mixed with curd and a simple tempering.",
        "category": "Lunch",
        "cook_time_minutes": 20,
        "servings": 2,
        "difficulty": "Easy",
        "diet_type": "veg",
        "age_group": "senior",
        "is_popular": 0,
        "video_id": None,
        "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=800&q=80",
        "ingredients": [
            ("ing-rice", "Rice", "1", "cup"),
            ("ing-curd", "Curd", "1", "cup"),
            ("ing-mustard", "Mustard seeds", "1/2", "tsp"),
            ("ing-green-chilli", "Green chilli", "1", None),
            ("ing-oil", "Cooking oil", "1", "tsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Cook rice until soft and let it cool a little.", 12),
            (2, "Mix curd, salt and a splash of milk or water if needed.", None),
            (3, "Add a mustard and chilli tempering. Serve cool.", None),
        ],
    },
    {
        "id": "recipe-egg-bhurji",
        "title": "Masala Egg Bhurji",
        "description": "Quick Indian-style scrambled eggs with onion, tomato and mild spices.",
        "category": "Breakfast",
        "cook_time_minutes": 15,
        "servings": 2,
        "difficulty": "Easy",
        "diet_type": "non_veg",
        "age_group": "child",
        "is_popular": 1,
        "video_id": "video-egg-bhurji",
        "image_url": None,
        "ingredients": [
            ("ing-egg", "Egg", "4", None),
            ("ing-onion", "Onion", "1", "medium"),
            ("ing-tomato", "Tomato", "1", "medium"),
            ("ing-turmeric", "Turmeric", "1/4", "tsp"),
            ("ing-oil", "Cooking oil", "1", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Heat oil in a pan and saute chopped onion until translucent.", 4),
            (2, "Add tomato, turmeric and salt. Cook until soft.", 4),
            (3, "Crack in eggs and scramble gently until cooked through.", 5),
        ],
    },
    {
        "id": "recipe-chicken-curry",
        "title": "Homestyle Chicken Curry",
        "description": "Tender chicken simmered in an onion-tomato ginger garlic gravy.",
        "category": "Dinner",
        "cook_time_minutes": 45,
        "servings": 4,
        "difficulty": "Medium",
        "diet_type": "non_veg",
        "age_group": "adult",
        "is_popular": 1,
        "video_id": "video-chicken-curry",
        "image_url": None,
        "ingredients": [
            ("ing-chicken", "Chicken", "500", "g"),
            ("ing-onion", "Onion", "2", "medium"),
            ("ing-tomato", "Tomato", "2", "medium"),
            ("ing-garlic", "Garlic", "5", "cloves"),
            ("ing-ginger", "Ginger", "1", "inch"),
            ("ing-turmeric", "Turmeric", "1/2", "tsp"),
            ("ing-garam-masala", "Garam masala", "1", "tsp"),
            ("ing-oil", "Cooking oil", "2", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Heat oil and saute onions, ginger and garlic until golden.", 10),
            (2, "Add tomatoes, turmeric and salt. Cook into a thick masala.", 8),
            (3, "Add chicken pieces, sear for 5 minutes, add water and simmer until tender.", 22),
            (4, "Finish with garam masala and rest for 5 minutes before serving.", 5),
        ],
    },
    {
        "id": "recipe-clear-chicken-soup",
        "title": "Mild Chicken & Vegetable Soup",
        "description": "Light, protein-rich clear soup suitable for kids and seniors.",
        "category": "Soup",
        "cook_time_minutes": 30,
        "servings": 3,
        "difficulty": "Easy",
        "diet_type": "non_veg",
        "age_group": "senior",
        "is_popular": 0,
        "video_id": None,
        "image_url": None,
        "ingredients": [
            ("ing-chicken", "Chicken", "250", "g"),
            ("ing-garlic", "Garlic", "3", "cloves"),
            ("ing-ginger", "Ginger", "1/2", "inch"),
            ("ing-spinach", "Spinach", "1/2", "cup"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Simmer chicken with crushed ginger, garlic and salt in water.", 20),
            (2, "Shred the cooked chicken and return to the broth.", 5),
            (3, "Stir in chopped spinach for 2 minutes and serve warm.", 3),
        ],
    },
    {
        "id": "recipe-moong-khichdi",
        "title": "Soft Moong Dal Khichdi",
        "description": "Gentle, easy-to-digest rice and lentil porridge with ghee.",
        "category": "Dinner",
        "cook_time_minutes": 25,
        "servings": 3,
        "difficulty": "Easy",
        "diet_type": "veg",
        "age_group": "child",
        "is_popular": 0,
        "video_id": None,
        "image_url": None,
        "ingredients": [
            ("ing-rice", "Rice", "1/2", "cup"),
            ("ing-moong-dal", "Moong dal", "1/2", "cup"),
            ("ing-turmeric", "Turmeric", "1/4", "tsp"),
            ("ing-cumin", "Cumin", "1/2", "tsp"),
            ("ing-ghee", "Ghee", "1", "tbsp"),
            ("ing-salt", "Salt", "to taste", None),
        ],
        "steps": [
            (1, "Wash rice and moong dal together and soak for 10 minutes.", 10),
            (2, "Heat ghee, temper cumin, then add rice, dal, turmeric, salt and water.", 5),
            (3, "Pressure cook until soft and mash lightly before serving.", 10),
        ],
    },
]


# Simple pantry dishes also support the offline discovery path.
SEED_RECIPES.extend([
    {
        "id": "recipe-tomato-rice", "title": "Tomato Rice", "description": "A one-pot rice dish with softened tomatoes and onion.",
        "category": "Lunch", "cook_time_minutes": 30, "servings": 2, "difficulty": "Easy",
        "diet_type": "veg", "age_group": "all", "is_popular": 0, "video_id": None, "image_url": None,
        "ingredients": [("ing-rice", "Rice", "1", "cup"), ("ing-tomato", "Tomato", "2", None),
                        ("ing-onion", "Onion", "1", None), ("ing-oil", "Cooking oil", "1", "tbsp"),
                        ("ing-salt", "Salt", "to taste", None)],
        "steps": [(1, "Rinse the rice. Dice the onion and tomatoes. Soften the onion in oil, then stir in the tomatoes and salt.", 8),
                  (2, "Add the rice and 1¾ cups water. Bring to a boil, cover, and cook on low until the water is absorbed and the rice is tender.", 17),
                  (3, "Turn off the heat. Rest covered, then fluff with a fork.", 5)],
    },
    {
        "id": "recipe-onion-omelette", "title": "Onion Omelette", "description": "A folded egg omelette with gently cooked onion.",
        "category": "Breakfast", "cook_time_minutes": 10, "servings": 1, "difficulty": "Easy",
        "diet_type": "non_veg", "age_group": "all", "is_popular": 0, "video_id": None, "image_url": None,
        "ingredients": [("ing-egg", "Egg", "2", None), ("ing-onion", "Onion", "½", None),
                        ("ing-oil", "Cooking oil", "1", "tsp"), ("ing-salt", "Salt", "1", "pinch")],
        "steps": [(1, "Dice the onion finely. Heat the oil over medium heat and soften the onion.", 5),
                  (2, "Beat the eggs with salt and pour over the onion. Lower the heat, lift the edges to distribute the egg, and cook until fully set. Fold and serve.", 5)],
    },
])


def seed_database(db_path: Path | None = None) -> None:
    """Populate initial ingredients, recipes, and a demo user without duplicating records."""
    with db_session(db_path) as conn:
        # Seed demo user if not present
        existing_demo = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            ("amaira@example.com",),
        ).fetchone()
        if existing_demo is None:
            conn.execute(
                """
                INSERT INTO users (id, name, email, password_hash, photo_url)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "user-1",
                    "Amaira",
                    "amaira@example.com",
                    hash_password("demo123"),
                    None,
                ),
            )

        # Seed ingredients idempotently
        for ing_id, name, category in SEED_INGREDIENTS:
            conn.execute(
                """
                INSERT OR IGNORE INTO ingredients (id, name, category)
                VALUES (?, ?, ?)
                """,
                (ing_id, name, category),
            )

        # Seed recipes and child rows idempotently
        for recipe in SEED_RECIPES:
            existing_recipe = conn.execute(
                "SELECT id FROM recipes WHERE id = ?",
                (recipe["id"],),
            ).fetchone()
            if existing_recipe is not None:
                continue

            conn.execute(
                """
                INSERT INTO recipes (
                    id, title, description, category, cook_time_minutes,
                    servings, difficulty, diet_type, age_group, is_popular,
                    video_id, image_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    recipe["id"],
                    recipe["title"],
                    recipe["description"],
                    recipe["category"],
                    recipe["cook_time_minutes"],
                    recipe["servings"],
                    recipe["difficulty"],
                    recipe["diet_type"],
                    recipe["age_group"],
                    recipe["is_popular"],
                    recipe["video_id"],
                    recipe["image_url"],
                ),
            )

            for ing_id, ing_name, quantity, unit in recipe["ingredients"]:
                conn.execute(
                    """
                    INSERT INTO recipe_ingredients (
                        recipe_id, ingredient_id, name, quantity, unit
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (recipe["id"], ing_id, ing_name, quantity, unit),
                )

            for order, instruction, duration in recipe["steps"]:
                conn.execute(
                    """
                    INSERT INTO cooking_steps (
                        recipe_id, step_order, instruction, duration_minutes
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (recipe["id"], order, instruction, duration),
                )

            # Create video metadata row with NULL youtube_video_id (no invented IDs)
            if recipe["video_id"]:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO videos (
                        id, recipe_id, title, youtube_video_id, channel_name
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        recipe["video_id"],
                        recipe["id"],
                        f"{recipe['title']} Recipe Video",
                        None,
                        None,
                    ),
                )

        # Verified publisher tutorials are available if live search is unavailable.
        conn.executemany(
            "INSERT OR IGNORE INTO videos (id, recipe_id, title, youtube_video_id, channel_name) VALUES (?, ?, ?, ?, ?)",
            [
                ("video-tomato-rice", "recipe-tomato-rice", "How to Make Tomato Rice", "eXGgrhtql1A", "Hebbars Kitchen"),
                ("video-onion-omelette", "recipe-onion-omelette", "Onion Omelette Recipe", "Yp_16bWzNYs", "Rekha Aduge"),
            ],
        )
