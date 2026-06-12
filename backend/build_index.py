import json
from pathlib import Path

from llama_index.core import Document, Settings, SimpleDirectoryReader, VectorStoreIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

PDFS_DIR = Path(__file__).parent / "characters" / "pdfs"
INDEX_DIR = Path(__file__).parent / "characters" / "index"
RESPONSES_PATH = Path(__file__).parent / "characters" / "responses.json"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"


def load_response_docs(character_id: str) -> list[Document]:
    if not RESPONSES_PATH.exists():
        return []
    data = json.loads(RESPONSES_PATH.read_text(encoding="utf-8"))
    return [
        Document(text=f"Situation: {e['situation']}\nReaktion: {e['response']}")
        for e in data.get(character_id, [])
    ]


def main():
    Settings.llm = None
    Settings.embed_model = HuggingFaceEmbedding(model_name=EMBED_MODEL)

    for pdf_path in sorted(PDFS_DIR.glob("*.pdf")):
        character_id = pdf_path.stem.split("_")[0].lower()
        index_path = INDEX_DIR / character_id
        index_path.mkdir(parents=True, exist_ok=True)

        print(f"Indexing {pdf_path.name} → {character_id}")
        pdf_docs = SimpleDirectoryReader(input_files=[str(pdf_path)]).load_data()
        response_docs = load_response_docs(character_id)
        all_docs = pdf_docs + response_docs
        print(f"  → {len(pdf_docs)} PDF doc(s) + {len(response_docs)} response example(s)")

        index = VectorStoreIndex.from_documents(all_docs)
        index.storage_context.persist(persist_dir=str(index_path))

    print("Done.")


if __name__ == "__main__":
    main()
