import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # repo root → backend
sys.path.insert(0, str(Path(__file__).parent))         # nlp/ → baseline (must be index 0 to win over root stub)

from sklearn.metrics import classification_report, f1_score

from baseline import predict_baseline
from backend.classifier import PersuasionClassifier

DATASET_PATH = Path(__file__).parent / "dataset.csv"
MODEL_PATH = Path(__file__).parent.parent / "backend" / "models" / "persuasion_classifier.pt"
LABELS = ["casual", "flattery", "humor", "logic", "pressure"]


def load_val_split() -> tuple[list[str], list[str]]:
    texts, labels = [], []
    with open(DATASET_PATH, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if len(row) < 2:
                continue
            label = row[-1].strip()
            text = ",".join(row[:-1]).strip()
            texts.append(text)
            labels.append(label)

    combined = list(zip(texts, labels))
    random.seed(42)
    random.shuffle(combined)
    texts, labels = zip(*combined)

    split = int(0.8 * len(texts))
    return list(texts[split:]), list(labels[split:])


def main() -> None:
    if not MODEL_PATH.exists():
        print(f"ERROR: Modell nicht gefunden: {MODEL_PATH}")
        print("Bitte zuerst ausführen: python nlp/finetune.py")
        sys.exit(1)

    texts, true_labels = load_val_split()
    print(f"Evaluierung auf {len(texts)} Validierungs-Beispielen...\n")

    clf = PersuasionClassifier(MODEL_PATH)
    distilbert_preds = [clf.predict(t) for t in texts]
    baseline_preds = [predict_baseline(t) for t in texts]

    print("=== DistilBERT (persuasion_classifier.pt) ===")
    print(classification_report(true_labels, distilbert_preds, labels=LABELS, zero_division=0))

    print("=== Keyword-Baseline ===")
    print(classification_report(true_labels, baseline_preds, labels=LABELS, zero_division=0))

    db_f1 = f1_score(true_labels, distilbert_preds, labels=LABELS, average="macro", zero_division=0)
    bl_f1 = f1_score(true_labels, baseline_preds, labels=LABELS, average="macro", zero_division=0)

    print("=== Zusammenfassung ===")
    print(f"DistilBERT Macro-F1:  {db_f1:.4f}")
    print(f"Baseline Macro-F1:    {bl_f1:.4f}")


if __name__ == "__main__":
    main()
