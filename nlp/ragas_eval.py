"""RAGAS evaluation of the RAG pipeline.
Prerequisites:
  - Ollama running: brew services start ollama
  - RAG index built: python backend/build_index.py
Run: python nlp/ragas_eval.py
"""
import sys
import warnings
from pathlib import Path

# Suppress noisy deprecation warnings from RAGAS / LiteLLM
warnings.filterwarnings("ignore", category=DeprecationWarning)

sys.path.insert(0, str(Path(__file__).parent.parent))  # repo root

INDEX_DIR = Path(__file__).parent.parent / "backend" / "characters" / "index"

import ollama

# ollama 0.3.3 rejects kwargs added in newer langchain_ollama (think, logprobs, …).
# Allow only the params the installed version actually accepts.
_OLLAMA_CHAT_KWARGS = {"model", "messages", "tools", "stream", "format", "options", "keep_alive"}
_orig_async_chat = ollama.AsyncClient.chat
async def _patched_async_chat(self, *args, **kwargs):
    kwargs = {k: v for k, v in kwargs.items() if k in _OLLAMA_CHAT_KWARGS}
    return await _orig_async_chat(self, *args, **kwargs)
ollama.AsyncClient.chat = _patched_async_chat

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import Faithfulness, AnswerRelevancy, ContextPrecision
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings

from backend.rag import RAGPipeline

EVAL_DATA = [
    # Max — facts from Max_Character_Lore.pdf
    {"character_id": "max", "question": "Was studiert Max?",
     "ground_truth": "Max studiert Wirtschaftsinformatik und schließt seinen Bachelor ab."},
    {"character_id": "max", "question": "Wo arbeitet Max?",
     "ground_truth": "Max arbeitet als Werkstudent bei einer Strategieberatung."},
    {"character_id": "max", "question": "Mit wem wohnt Max zusammen?",
     "ground_truth": "Max wohnt mit Tomi zusammen in einer Zwei-Zimmer-Wohnung nahe dem Stadtzentrum."},
    {"character_id": "max", "question": "Welche Sprachen spricht Max?",
     "ground_truth": "Max spricht fließend Deutsch und Englisch, außerdem etwas Schulfranzösisch."},
    {"character_id": "max", "question": "Was liest Max gerne?",
     "ground_truth": "Max liest etwa vier ernsthafte Bücher und rund vierzig Science-Fiction-Romane pro Jahr."},
    # Tomi — facts from Tomi_Character_Lore.pdf
    {"character_id": "tomi", "question": "Was ist Tomis Beruf?",
     "ground_truth": "Tomi ist Junior-Koch in einem modernen Bistro."},
    {"character_id": "tomi", "question": "Was plant Tomi beruflich?",
     "ground_truth": "Tomi plant ein eigenes Pop-up-Dinner-Konzept."},
    {"character_id": "tomi", "question": "Welche Sprachen spricht Tomi?",
     "ground_truth": "Tomi spricht Deutsch, Italienisch (in Rom gelernt), fließend Englisch und etwas Kroatisch."},
    {"character_id": "tomi", "question": "Mit wem wohnt Tomi zusammen?",
     "ground_truth": "Tomi wohnt mit Max zusammen, und die Küche gehört ihm."},
    {"character_id": "tomi", "question": "Wann steht Tomi normalerweise auf?",
     "ground_truth": "Tomi steht meistens um 5:30 Uhr auf."},
    # Johannes — facts from Johannes_Character_Lore.pdf
    {"character_id": "johannes", "question": "Was ist Johannes' Beruf?",
     "ground_truth": "Johannes ist Sozialarbeiter mit Schwerpunkt auf gefährdete Jugendliche und kurz vor seinem Master-Abschluss."},
    {"character_id": "johannes", "question": "Wo wohnt Johannes?",
     "ground_truth": "Johannes wohnt in einer kleinen Wohnung über einer Bäckerei am Rand der Altstadt."},
    {"character_id": "johannes", "question": "Welche Tiere hat Johannes?",
     "ground_truth": "Johannes hat eine sehr alte Katze namens Birne."},
    {"character_id": "johannes", "question": "Was hat Johannes tätowiert?",
     "ground_truth": "Johannes hat auf der Innenseite seines linken Unterarms den Umriss eines Vogelflügels tätowiert."},
    {"character_id": "johannes", "question": "Welche Hobbys hat Johannes?",
     "ground_truth": "Johannes klettert, pflegt viele Pflanzen, liest Psychologie-Lehrbücher und engagiert sich bei einer Umwelt-NGO."},
]


def generate_answer(question: str, context: str) -> str:
    response = ollama.chat(
        model="llama3.2",
        messages=[{
            "role": "user",
            "content": (
                f"Basierend auf den folgenden Informationen:\n{context}\n\n"
                f"Frage: {question}\nAntwort:"
            ),
        }],
    )
    return response["message"]["content"].strip()


def main() -> None:
    if not INDEX_DIR.exists():
        print("ERROR: RAG-Index nicht gefunden. Bitte ausführen: python backend/build_index.py")
        sys.exit(1)
    try:
        ollama.list()
    except Exception:
        print("ERROR: Ollama nicht erreichbar. Starten mit: brew services start ollama")
        sys.exit(1)

    print("Lade RAG-Pipeline...")
    rag = RAGPipeline()

    questions, answers, contexts_list, ground_truths = [], [], [], []

    print(f"Generiere Antworten für {len(EVAL_DATA)} Queries...")
    for i, sample in enumerate(EVAL_DATA, 1):
        context = rag.query(sample["character_id"], sample["question"])
        answer = generate_answer(sample["question"], context)
        questions.append(sample["question"])
        answers.append(answer)
        contexts_list.append([context] if context else ["Keine Informationen gefunden."])
        ground_truths.append(sample["ground_truth"])
        print(f"  [{i}/{len(EVAL_DATA)}] {sample['character_id']}: {sample['question'][:50]}")

    dataset = Dataset.from_dict({
        "question": questions,
        "answer": answers,
        "contexts": contexts_list,
        "ground_truth": ground_truths,
    })

    print("\nStarte RAGAS-Evaluation (kann einige Minuten dauern)...")

    llm = LangchainLLMWrapper(ChatOllama(model="llama3.2", reasoning=False))
    emb = LangchainEmbeddingsWrapper(
        HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    )

    faithfulness = Faithfulness(llm=llm)
    answer_relevancy = AnswerRelevancy(llm=llm, embeddings=emb)
    context_precision = ContextPrecision(llm=llm)
    metrics = [faithfulness, answer_relevancy, context_precision]

    result = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=llm,
        embeddings=emb,
    )

    df = result.to_pandas()

    print("\n=== RAGAS Ergebnisse ===")
    metric_cols = [m.name for m in metrics]
    id_col = "user_input" if "user_input" in df.columns else "question"
    cols = [id_col] + [c for c in metric_cols if c in df.columns]
    print(df[cols].to_string(index=False))

    print("\n=== Mittelwerte ===")
    for metric in metric_cols:
        if metric in df.columns:
            print(f"{metric}: {df[metric].mean():.4f}")

    output_path = Path(__file__).parent / "ragas_results.csv"
    df.to_csv(output_path, index=False)
    print(f"\nErgebnisse gespeichert: {output_path}")


if __name__ == "__main__":
    main()
