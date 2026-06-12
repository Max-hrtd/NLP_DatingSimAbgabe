import json
import ollama

MOOD_DELTA_RANGE = {
    "begeistert": (15, 20),
    "happy": (10, 15),
    "neutral": (-5, 5),
    "skeptisch": (-15, -10),
    "genervt": (-20, -15),
}

# Aliases for common model variations (English, capitalized, etc.)
MOOD_ALIASES = {
    "happy": "happy",
    "glücklich": "happy",
    "froh": "happy",
    "neutral": "neutral",
    "begeistert": "begeistert",
    "enthusiastic": "begeistert",
    "excited": "begeistert",
    "begeistert!": "begeistert",
    "skeptisch": "skeptisch",
    "skeptical": "skeptisch",
    "skeptisch.": "skeptisch",
    "genervt": "genervt",
    "annoyed": "genervt",
    "irritated": "genervt",
}

FALLBACK_RESPONSE = {
    "text": "Ich bin gerade etwas abgelenkt...",
    "mood": "neutral",
    "conviction_delta": 0,
}


class OllamaClient:
    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def chat(self, system_prompt: str, history: list, user_message: str) -> dict:
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(history)
        messages.append({"role": "user", "content": user_message})

        for _ in range(2):
            try:
                response = ollama.chat(
                    model=self.model,
                    messages=messages,
                    format="json",
                )
                data = json.loads(response["message"]["content"])
                data = self._normalize(data)
                if self._is_valid(data):
                    return self._fix_delta(data)
            except (json.JSONDecodeError, KeyError, Exception):
                pass

        return FALLBACK_RESPONSE.copy()

    def _normalize(self, data: dict) -> dict:
        # Normalize mood: lowercase + alias lookup
        raw_mood = str(data.get("mood", "")).lower().strip()
        data["mood"] = MOOD_ALIASES.get(raw_mood, raw_mood)
        # Normalize delta: string → int
        delta = data.get("conviction_delta")
        if isinstance(delta, str):
            try:
                data["conviction_delta"] = int(delta.strip())
            except ValueError:
                pass
        return data

    def _fix_delta(self, data: dict) -> dict:
        mood = data["mood"]
        lo, hi = MOOD_DELTA_RANGE[mood]
        data["conviction_delta"] = max(lo, min(hi, int(data["conviction_delta"])))
        return data

    def _is_valid(self, data: dict) -> bool:
        required = {"text", "mood", "conviction_delta"}
        return (
            required.issubset(data.keys())
            and data["mood"] in MOOD_DELTA_RANGE
            and isinstance(data["conviction_delta"], (int, float))
        )
