from pydantic import BaseModel


class VideoResponse(BaseModel):
    id: str
    recipeId: str
    title: str
    youtubeVideoId: str
    channelName: str | None = None
    youtubeUrl: str
    isSearchFallback: bool = False
