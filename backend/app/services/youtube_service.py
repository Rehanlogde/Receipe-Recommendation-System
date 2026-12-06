from urllib.parse import quote_plus
from fastapi import HTTPException, status

from app.db.database import db_session
from app.schemas.video import VideoResponse


def get_video_for_recipe(recipe_id: str) -> VideoResponse:
    with db_session() as conn:
        recipe_row = conn.execute(
            "SELECT id, title FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if recipe_row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe not found: {recipe_id}",
            )

        video_row = conn.execute(
            """
            SELECT id, recipe_id, title, youtube_video_id, channel_name
            FROM videos
            WHERE recipe_id = ?
            """,
            (recipe_id,),
        ).fetchone()

    recipe_title = recipe_row["title"]

    if video_row is not None and video_row["youtube_video_id"]:
        yt_id = video_row["youtube_video_id"].strip()
        return VideoResponse(
            id=video_row["id"],
            recipeId=recipe_id,
            title=video_row["title"],
            youtubeVideoId=yt_id,
            channelName=video_row["channel_name"],
            youtubeUrl=f"https://www.youtube.com/watch?v={yt_id}",
            isSearchFallback=False,
        )

    # Never invent YouTube video IDs: provide a deterministic YouTube search URL instead.
    search_query = quote_plus(f"{recipe_title} recipe")
    search_url = f"https://www.youtube.com/results?search_query={search_query}"

    return VideoResponse(
        id=video_row["id"] if video_row is not None else f"video-search-{recipe_id}",
        recipeId=recipe_id,
        title=video_row["title"] if video_row is not None else f"{recipe_title} Recipe Video",
        youtubeVideoId="",
        channelName="YouTube Search",
        youtubeUrl=search_url,
        isSearchFallback=True,
    )
