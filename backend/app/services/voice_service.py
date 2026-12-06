import re

from app.schemas.voice import VoiceActionRequest, VoiceActionResponse
from app.services.ingredient_service import list_ingredients


def parse_voice_action(request: VoiceActionRequest) -> VoiceActionResponse:
    raw = request.transcript.strip()
    text = raw.lower()
    screen = request.screen.strip().lower()

    # 1. Cooking screen / timer / step navigation commands
    if any(kw in text for kw in ("next step", "next", "agla", "pudhe")):
        return VoiceActionResponse(
            action="next_step",
            params={},
            spokenFeedback="Moving to the next step.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("previous step", "previous", "back", "pichla", "maage")):
        return VoiceActionResponse(
            action="previous_step",
            params={},
            spokenFeedback="Going back to the previous step.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("start timer", "begin timer", "timer start", "shuru")):
        return VoiceActionResponse(
            action="start_timer",
            params={},
            spokenFeedback="Starting the step timer.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("pause timer", "stop timer", "timer pause", "rok")):
        return VoiceActionResponse(
            action="pause_timer",
            params={},
            spokenFeedback="Pausing the timer.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("reset timer", "restart timer")):
        return VoiceActionResponse(
            action="reset_timer",
            params={},
            spokenFeedback="Resetting the timer.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("add minute", "add one minute", "+1", "extra minute")):
        return VoiceActionResponse(
            action="add_minute",
            params={"minutes": 1},
            spokenFeedback="Added one minute to the timer.",
            confidence=0.9,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("read step", "read aloud", "repeat", "speak", "padho")):
        return VoiceActionResponse(
            action="read_step",
            params={},
            spokenFeedback="Reading the current instruction.",
            confidence=0.95,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("finish cooking", "done cooking", "complete")):
        return VoiceActionResponse(
            action="finish_cooking",
            params={},
            spokenFeedback="Finishing cooking mode.",
            confidence=0.9,
            originalTranscript=raw,
        )

    # 2. Recipe filtering commands (diet, age group, category, difficulty, time)
    if any(kw in text for kw in ("non veg", "non-veg", "non vegetarian", "meat", "chicken")):
        return VoiceActionResponse(
            action="filter_recipes",
            params={"dietType": "non_veg"},
            spokenFeedback="Showing non-vegetarian recipes.",
            confidence=0.92,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("veg only", "vegetarian", "veg recipes", "pure veg", "veg")):
        return VoiceActionResponse(
            action="filter_recipes",
            params={"dietType": "veg"},
            spokenFeedback="Showing vegetarian recipes.",
            confidence=0.9,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("child", "kids", "kid", "children")):
        return VoiceActionResponse(
            action="filter_recipes",
            params={"ageGroup": "child"},
            spokenFeedback="Filtering recipes suitable for children.",
            confidence=0.9,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("senior", "elderly", "old age")):
        return VoiceActionResponse(
            action="filter_recipes",
            params={"ageGroup": "senior"},
            spokenFeedback="Filtering recipes suitable for seniors.",
            confidence=0.9,
            originalTranscript=raw,
        )

    if "adult" in text:
        return VoiceActionResponse(
            action="filter_recipes",
            params={"ageGroup": "adult"},
            spokenFeedback="Filtering recipes for adults.",
            confidence=0.9,
            originalTranscript=raw,
        )

    for cat in ("breakfast", "lunch", "dinner", "soup"):
        if cat in text:
            return VoiceActionResponse(
                action="filter_recipes",
                params={"category": cat.title()},
                spokenFeedback=f"Filtering {cat} recipes.",
                confidence=0.9,
                originalTranscript=raw,
            )

    if any(kw in text for kw in ("quick", "under 30", "fast")):
        return VoiceActionResponse(
            action="filter_recipes",
            params={"maxCookTime": 30},
            spokenFeedback="Showing recipes ready in 30 minutes or less.",
            confidence=0.88,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("reset filter", "clear filter", "show all")):
        return VoiceActionResponse(
            action="reset_filters",
            params={},
            spokenFeedback="Resetting all recipe filters.",
            confidence=0.9,
            originalTranscript=raw,
        )

    # 3. Ingredient & recommendation commands
    if any(kw in text for kw in ("show recipes", "find recipes", "recommend", "get recipes")):
        return VoiceActionResponse(
            action="recommend_recipes",
            params={},
            spokenFeedback="Finding recipes for your selected ingredients.",
            confidence=0.9,
            originalTranscript=raw,
        )

    if any(kw in text for kw in ("clear ingredients", "remove all ingredients")):
        return VoiceActionResponse(
            action="clear_ingredients",
            params={},
            spokenFeedback="Cleared all selected ingredients.",
            confidence=0.9,
            originalTranscript=raw,
        )

    # Match known ingredients mentioned in the transcript (e.g. "add onion and tomato")
    known_ingredients = list_ingredients()
    matched = [
        ing for ing in known_ingredients if ing.name.lower() in text
    ]
    if matched and ("remove" in text or "delete" in text):
        return VoiceActionResponse(
            action="remove_ingredients",
            params={
                "ingredientIds": [m.id for m in matched],
                "names": [m.name for m in matched],
            },
            spokenFeedback=f"Removed {', '.join(m.name for m in matched)}.",
            confidence=0.88,
            originalTranscript=raw,
        )
    if matched:
        return VoiceActionResponse(
            action="add_ingredients",
            params={
                "ingredientIds": [m.id for m in matched],
                "names": [m.name for m in matched],
            },
            spokenFeedback=f"Added {', '.join(m.name for m in matched)} to your kitchen.",
            confidence=0.9,
            originalTranscript=raw,
        )

    # 4. Generic search fallback (e.g. "search paneer" or "find dal")
    search_match = re.match(r"^(?:search|find|look for)\s+(.+)$", text)
    if search_match:
        query = search_match.group(1).strip()
        action_name = "search_ingredients" if screen == "ingredients" else "search_recipes"
        return VoiceActionResponse(
            action=action_name,
            params={"query": query},
            spokenFeedback=f"Searching for {query}.",
            confidence=0.85,
            originalTranscript=raw,
        )

    return VoiceActionResponse(
        action="unknown",
        params={},
        spokenFeedback=(
            "Sorry, I didn't recognize that command. Try saying 'add onion', "
            "'vegetarian', 'next step', or 'start timer'."
        ),
        confidence=0.2,
        originalTranscript=raw,
    )
