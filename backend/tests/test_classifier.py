from pathlib import Path

from classifier import PersuasionClassifier

LABELS = {"flattery", "humor", "logic", "pressure", "casual"}


def test_returns_valid_label():
    clf = PersuasionClassifier()
    result = clf.predict("Du siehst toll aus!")
    assert result in LABELS


def test_predict_returns_string():
    clf = PersuasionClassifier()
    assert isinstance(clf.predict("Hallo!"), str)


def test_fallback_without_model(tmp_path):
    clf = PersuasionClassifier(model_path=tmp_path / "nonexistent.pt")
    assert clf.predict("test") == "casual"
