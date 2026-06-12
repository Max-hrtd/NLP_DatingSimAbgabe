import csv
import random
from pathlib import Path

import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from torch.optim import AdamW

LABELS = ["casual", "flattery", "humor", "logic", "pressure"]
LABEL2ID = {label: idx for idx, label in enumerate(LABELS)}
ID2LABEL = {idx: label for idx, label in enumerate(LABELS)}
MODEL_NAME = "distilbert-base-multilingual-cased"
DATASET_PATH = Path(__file__).parent / "dataset.csv"
MODEL_OUTPUT = (
    Path(__file__).parent.parent / "backend" / "models" / "persuasion_classifier.pt"
)


class PersuasionDataset(Dataset):
    def __init__(self, texts: list, labels: list, tokenizer):
        self.encodings = tokenizer(
            texts, truncation=True, padding=True, max_length=128, return_tensors="pt"
        )
        self.labels = labels

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, idx: int) -> dict:
        item = {k: v[idx] for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


def load_data() -> tuple:
    """Load CSV where last column is label and text may contain commas."""
    texts, labels = [], []
    with open(DATASET_PATH, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            if len(row) < 2:
                continue
            label = row[-1].strip()
            text = ",".join(row[:-1]).strip()
            texts.append(text)
            labels.append(LABEL2ID[label])
    return texts, labels


def get_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def main():
    device = get_device()
    print(f"Device: {device}")

    texts, labels = load_data()
    print(f"Loaded {len(texts)} examples")

    # Shuffle to ensure balanced label distribution across train/val splits
    combined = list(zip(texts, labels))
    random.seed(42)
    random.shuffle(combined)
    texts, labels = zip(*combined)

    split = int(0.8 * len(texts))
    train_texts, val_texts = list(texts[:split]), list(texts[split:])
    train_labels, val_labels = list(labels[:split]), list(labels[split:])

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    train_ds = PersuasionDataset(train_texts, train_labels, tokenizer)
    val_ds = PersuasionDataset(val_texts, val_labels, tokenizer)
    train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=16)

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME, num_labels=len(LABELS)
    )
    for name, param in model.named_parameters():
        if "classifier" not in name and "pre_classifier" not in name:
            param.requires_grad = False

    model.to(device)
    optimizer = AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=2e-4
    )

    best_val_acc = 0.0
    for epoch in range(10):
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            loss = model(**batch).loss
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            total_loss += loss.item()

        model.eval()
        correct = total = 0
        with torch.no_grad():
            for batch in val_loader:
                batch = {k: v.to(device) for k, v in batch.items()}
                preds = model(**batch).logits.argmax(dim=-1)
                correct += (preds == batch["labels"]).sum().item()
                total += len(batch["labels"])

        val_acc = correct / total
        avg_loss = total_loss / len(train_loader)
        print(f"Epoch {epoch + 1}/10 — loss: {avg_loss:.4f}, val_acc: {val_acc:.4f}")

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            MODEL_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "label2id": LABEL2ID,
                    "id2label": ID2LABEL,
                    "model_name": MODEL_NAME,
                },
                MODEL_OUTPUT,
            )
            print(f"  → Saved (val_acc={val_acc:.4f})")

    print(f"\nDone. Best val_acc: {best_val_acc:.4f} → {MODEL_OUTPUT}")


if __name__ == "__main__":
    main()
