import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from classifier import PersuasionClassifier
from llm import OllamaClient
from rag import RAGPipeline
from session import SessionStore

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

store = SessionStore()
classifier = PersuasionClassifier()
rag = RAGPipeline()
llm = OllamaClient()

CHARACTERS_DIR = Path(__file__).parent / "characters"


def load_characters() -> dict:
    characters = {}
    for path in CHARACTERS_DIR.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if "id" not in data:
            continue
        characters[data["id"]] = data
    return characters


CHARACTERS = load_characters()


class ChatRequest(BaseModel):
    session_id: str
    character_id: str
    message: str


def build_system_prompt(character: dict, context: str) -> str:
    prompt = character["base_prompt"]
    if context:
        prompt += f"\n\nRelevanter Hintergrund:\n{context}"
    return prompt


@app.get("/characters")
def get_characters():
    return list(CHARACTERS.values())


@app.post("/chat")
def post_chat(req: ChatRequest):
    if req.character_id not in CHARACTERS:
        raise HTTPException(status_code=404, detail="Character not found")

    character = CHARACTERS[req.character_id]
    session = store.get_or_create(req.session_id, req.character_id)

    strategy = classifier.predict(req.message)
    context = rag.query(req.character_id, req.message)
    system_prompt = build_system_prompt(character, context)

    llm_response = llm.chat(system_prompt, session["history"], req.message)

    store.add_message(req.session_id, "user", req.message)
    store.add_message(req.session_id, "assistant", llm_response["text"])
    new_score = store.update_conviction(req.session_id, int(llm_response["conviction_delta"]))

    game_over = None
    if new_score >= 100:
        game_over = "won"
    elif new_score < 0:
        game_over = "lost"

    return {
        "text": llm_response["text"],
        "mood": llm_response["mood"],
        "conviction_score": new_score,
        "persuasion_strategy": strategy,
        "game_over": game_over,
    }
