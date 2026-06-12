from pathlib import Path

from llama_index.core import Settings, StorageContext, load_index_from_storage
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

INDEX_DIR = Path(__file__).parent / "characters" / "index"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"


class RAGPipeline:
    def __init__(self):
        self._retrievers: dict = {}

        if not INDEX_DIR.exists():
            return

        Settings.llm = None
        Settings.embed_model = HuggingFaceEmbedding(model_name=EMBED_MODEL)

        for index_path in INDEX_DIR.iterdir():
            if not index_path.is_dir():
                continue
            character_id = index_path.name
            try:
                storage_context = StorageContext.from_defaults(
                    persist_dir=str(index_path)
                )
                index = load_index_from_storage(storage_context)
                self._retrievers[character_id] = index.as_retriever(
                    similarity_top_k=3
                )
            except Exception:
                pass

    def query(self, character_id: str, text: str) -> str:
        retriever = self._retrievers.get(character_id)
        if retriever is None:
            return ""

        nodes = retriever.retrieve(text)
        return "\n\n".join(node.get_content() for node in nodes)
