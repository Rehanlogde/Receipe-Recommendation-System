import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.services import gemini
from app.services.youtube_service import youtube_id


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(
            patch.object(settings, "database_path", str(Path(temp.name) / "test.db"))
        )
        self.client = self.enterContext(TestClient(app))
        token = self.client.post(
            "/api/auth/login",
            json={"email": "amaira@example.com", "password": "demo123"},
        ).json()["accessToken"]
        self.client.headers["Authorization"] = "Bearer " + token
        self.pantry = {
            "text": "rice, tomato, onion",
            "intent": "ingredients",
            "ingredients": ["rice", "tomato", "onion"],
            "ageGroup": "child",
            "dietType": "veg",
            "spiceLevel": "non_spicy",
        }

    def search(self, body):
        result = self.client.post("/api/recipes/discover", json=body)
        self.assertEqual(result.status_code, 200, result.text)
        return result.json()

    def test_catalog_only_lists_cookable_matches_with_all_filters(self):
        with patch.object(gemini, "generate", side_effect=gemini.GeminiUnavailable()):
            response = self.search(self.pantry)
            self.assertEqual(response["source"], "catalog")
            self.assertEqual([r["title"] for r in response["recipes"]], ["Tomato Rice"])
            for change in (
                {"dietType": "non_veg"},
                {"spiceLevel": "spicy"},
                {"ingredients": ["tomato"]},
            ):
                self.assertEqual(self.search(self.pantry | change)["recipes"], [])
            named = self.search({"intent": "recipe", "text": "Dal Tadka"})
            self.assertEqual(named["recipes"][0]["title"], "Dal Tadka")
            prompt = self.search(
                {"intent": "prompt", "text": "Quick vegetarian lunch for kids"}
            )
            self.assertTrue(prompt["recipes"])
            self.assertTrue(
                all(
                    r["dietType"] == "veg"
                    and r["ageGroup"] in ("all", "child")
                    and r["cookTimeMinutes"] <= 30
                    for r in prompt["recipes"]
                )
            )

    def test_gemini_request_validation_persistence_and_tutorial(self):
        meal = {
            "title": "Tomato pilaf",
            "description": "One-pot tomato rice",
            "category": "Lunch",
            "cookTimeMinutes": 20,
            "difficulty": "Easy",
            "dietType": "veg",
            "ageGroup": "child",
            "spiceLevel": "non_spicy",
            "ingredients": [{"name": "Rice", "quantity": "1", "unit": "cup"}],
            "steps": [
                {
                    "instruction": "Simmer rice in water until tender.",
                    "durationMinutes": 20,
                }
            ],
        }
        extra = meal | {
            "title": "Uncookable",
            "ingredients": [{"name": "Peas", "quantity": "1", "unit": "cup"}],
        }
        raw = {
            "intent": "ingredients",
            "recipes": [meal, extra, meal | {"dietType": "non_veg"}],
        }
        fixture = {"candidates": [{"content": {"parts": [{"text": json.dumps(raw)}]}}]}
        with (
            patch.object(settings, "genai_provider", "gemini"),
            patch.object(settings, "gemini_api_key", "fixture"),
            patch(
                "app.services.gemini.httpx.post",
                return_value=httpx.Response(
                    200,
                    json=fixture,
                    request=httpx.Request("POST", "https://example.test"),
                ),
            ) as transport,
        ):
            result = self.search(self.pantry)
            body = transport.call_args.kwargs["json"]
            prompt = json.loads(body["contents"][0]["parts"][0]["text"])
            for key in ("dietType", "ageGroup", "spiceLevel", "ingredients"):
                self.assertEqual(prompt[key], self.pantry[key])
            self.assertEqual(result["source"], "gemini")
            self.assertEqual(len(result["recipes"]), 1)
            recipe = result["recipes"][0]
            self.assertEqual(
                self.client.get("/api/recipes/" + recipe["id"]).json(), recipe
            )
            self.assertEqual(recipe["steps"][0]["durationMinutes"], 20)
            self.assertNotIn(recipe, self.client.get("/api/recipes").json())

        url = "https://www.youtube.com/watch?v=abcdefghijk"
        answer = {
            "groundingMetadata": {"webSearchQueries": ["tomato rice tutorial"]},
            "content": {"parts": [{"text": url}]},
        }
        with (
            patch.object(gemini, "generate", return_value=answer) as lookup,
            patch(
                "app.services.youtube_service.httpx.get",
                return_value=httpx.Response(
                    200,
                    json={
                        "title": "Tomato pilaf tutorial",
                        "author_name": "Test Kitchen",
                    },
                ),
            ) as embed,
        ):
            endpoint = "/api/recipes/" + recipe["id"] + "/video"
            video = self.client.get(endpoint).json()
            self.assertFalse(video["isSearchFallback"])
            self.assertEqual(video["youtubeUrl"], url)
            self.assertTrue(lookup.call_args.kwargs["search"])
            self.assertEqual(embed.call_args.kwargs["params"]["url"], url)
            self.assertEqual(self.client.get(endpoint).json(), video)
            self.assertEqual(lookup.call_count, 1)

    def test_invalid_or_missing_tutorial_and_malformed_response(self):
        with patch.object(
            gemini,
            "generate",
            return_value={"content": {"parts": [{"text": "invalid"}]}},
        ):
            self.assertEqual(self.search(self.pantry)["source"], "catalog")
            saved = self.client.get("/api/recipes/recipe-tomato-rice/video").json()
            self.assertEqual(saved["youtubeVideoId"], "eXGgrhtql1A")
            self.assertFalse(saved["isSearchFallback"])
            video = self.client.get("/api/recipes/recipe-dal-tadka/video").json()
            self.assertTrue(video["isSearchFallback"])
            self.assertIn("search_query=", video["youtubeUrl"])
        self.assertIsNone(
            youtube_id("https://www.youtube.com.example/watch?v=abcdefghijk")
        )
        self.assertIsNone(youtube_id("https://www.youtube.com/watch?v=wrong"))
        self.assertEqual(
            self.client.post(
                "/api/recipes/discover", json=self.pantry | {"text": " "}
            ).status_code,
            422,
        )
