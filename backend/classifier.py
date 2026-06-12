from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class PersuasionClassifier:
    def __init__(self, model_path: Path = None):
        if model_path is None:
            model_path = Path(__file__).parent / "models" / "persuasion_classifier.pt"

        self._ready = False
        if not model_path.exists():
            return

        checkpoint = torch.load(model_path, map_location="cpu", weights_only=False)
        self._id2label: dict = checkpoint["id2label"]
        model_name: str = checkpoint["model_name"]

        self._tokenizer = AutoTokenizer.from_pretrained(model_name)
        self._model = AutoModelForSequenceClassification.from_pretrained(
            model_name, num_labels=len(self._id2label)
        )
        self._model.load_state_dict(checkpoint["model_state_dict"])

        self._device = (
            torch.device("mps")
            if torch.backends.mps.is_available()
            else torch.device("cpu")
        )
        self._model.to(self._device)
        self._model.eval()
        self._ready = True

    def predict(self, text: str) -> str:
        if not self._ready:
            return "casual"

        inputs = self._tokenizer(
            text, return_tensors="pt", truncation=True, max_length=128
        )
        inputs = {k: v.to(self._device) for k, v in inputs.items()}

        with torch.no_grad():
            idx = self._model(**inputs).logits.argmax(dim=-1).item()

        return self._id2label[idx]
