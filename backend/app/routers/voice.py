from fastapi import APIRouter

from app.schemas.voice import VoiceActionRequest, VoiceActionResponse
from app.services.voice_service import parse_voice_action

router = APIRouter(prefix="/api/voice", tags=["Voice"])


@router.post("/action", response_model=VoiceActionResponse)
def voice_action(payload: VoiceActionRequest) -> VoiceActionResponse:
    return parse_voice_action(payload)
