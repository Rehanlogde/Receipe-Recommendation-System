from typing import Any
from pydantic import BaseModel, Field


class VoiceActionRequest(BaseModel):
    transcript: str = Field(..., min_length=1)
    screen: str = Field(default="global")
    language: str = Field(default="en")


class VoiceActionResponse(BaseModel):
    action: str
    params: dict[str, Any] = Field(default_factory=dict)
    spokenFeedback: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    originalTranscript: str
