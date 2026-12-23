import json
import re
from urllib.parse import parse_qs, quote_plus, urlparse

import httpx

from app.db.database import db_session
from app.schemas.video import VideoResponse
from app.services import gemini
from app.services.recipe_service import get_recipe_by_id


def youtube_id(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        return None
    parts = parsed.path.strip("/").split("/")
    if parsed.hostname == "youtu.be" and len(parts) == 1:
        value = parts[0]
    elif parsed.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            value = parse_qs(parsed.query).get("v", [""])[0]
        elif len(parts) == 2 and parts[0] == "shorts":
            value = parts[1]
        else:
            return None
    else:
        return None
    return value if re.fullmatch(r"[A-Za-z0-9_-]{11}", value) else None


def matched_tutorial(recipe):
    candidate = gemini.generate(
        "Search Google for a YouTube cooking tutorial for this dish. Match the dish name, main "
        "ingredients, and method. Return the single best direct https://www.youtube.com/watch?v= link "
        "from the results, or NONE when there is no good match. Never invent a video ID.",
        json.dumps(
            {
                "dish": recipe.title,
                "ingredients": [i.name for i in recipe.ingredients],
                "method": [s.instruction for s in recipe.steps],
            }
        ),
        search=True,
    )
    metadata = candidate.get("groundingMetadata") or {}
    if not (metadata.get("groundingChunks") or metadata.get("webSearchQueries")):
        return None
    answer = gemini.answer_text(candidate)
    if answer.strip().upper().rstrip(".") == "NONE":
        return None
    links = re.findall(r'https://[^\s<>"\])]+', answer)
    links.extend(
        c.get("web", {}).get("uri", "") for c in metadata.get("groundingChunks", [])
    )
    for url in list(dict.fromkeys(links))[:3]:
        parsed = urlparse(url)
        if (
            parsed.scheme == "https"
            and parsed.hostname == "vertexaisearch.cloud.google.com"
            and parsed.path.startswith("/grounding-api-redirect/")
        ):
            redirect = httpx.get(url, follow_redirects=False, timeout=3)
            url = redirect.headers.get("location", "")
        video_id = youtube_id(url)
        if not video_id:
            continue
        watch = f"https://www.youtube.com/watch?v={video_id}"
        info = httpx.get(
            "https://www.youtube.com/oembed",
            params={"url": watch, "format": "json"},
            timeout=4,
        )
        if info.status_code == 200:
            data = info.json()
            title_words = set(re.findall(r"\w+", str(data.get("title", "")).casefold()))
            dish_words = set(re.findall(r"\w+", recipe.title.casefold())) - {
                "a",
                "and",
                "with",
                "the",
                "easy",
                "quick",
                "recipe",
            }
            if title_words & dish_words and data.get("author_name"):
                return video_id, data["title"], data["author_name"]
    return None


def get_video_for_recipe(recipe_id: str, *, allow_lookup: bool = True) -> VideoResponse:
    recipe = get_recipe_by_id(recipe_id)
    with db_session() as conn:
        found = conn.execute(
            "SELECT video_id, title, channel FROM tutorial_cache WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchone()
        saved = conn.execute(
            "SELECT youtube_video_id, title, channel_name FROM videos "
            "WHERE recipe_id = ? AND youtube_video_id IS NOT NULL AND youtube_video_id != ''",
            (recipe_id,),
        ).fetchone()
    if not found and allow_lookup:
        try:
            found = matched_tutorial(recipe)
        except (gemini.GeminiUnavailable, httpx.HTTPError, ValueError):
            found = None
        if found:
            with db_session() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO tutorial_cache VALUES (?, ?, ?, ?)",
                    (recipe_id, *found),
                )
    found = found or saved
    if found:
        video_id, title, channel = found
        return VideoResponse(
            id=recipe.videoId or f"video-{recipe_id}",
            recipeId=recipe_id,
            title=title,
            youtubeVideoId=video_id,
            channelName=channel,
            youtubeUrl=f"https://www.youtube.com/watch?v={video_id}",
            isSearchFallback=False,
        )
    return VideoResponse(
        id=recipe.videoId or f"video-search-{recipe_id}",
        recipeId=recipe_id,
        title=f"{recipe.title} tutorial",
        youtubeVideoId="",
        channelName="YouTube Search",
        youtubeUrl="https://www.youtube.com/results?search_query="
        + quote_plus(recipe.title + " recipe"),
        isSearchFallback=True,
    )
