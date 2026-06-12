import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from baseline import predict_baseline


def test_flattery_detected():
    assert predict_baseline("Du bist so toll und wunderschön!") == "flattery"


def test_humor_detected():
    assert predict_baseline("Das ist so witzig und lustig!") == "humor"


def test_logic_detected():
    assert predict_baseline("Weil die Statistik das zeigt, daher macht das Sinn.") == "logic"


def test_pressure_detected():
    assert predict_baseline("Du musst dich sofort entscheiden!") == "pressure"


def test_empty_returns_casual():
    assert predict_baseline("") == "casual"


def test_no_keywords_returns_casual():
    assert predict_baseline("Hallo, wie geht es dir heute?") == "casual"


def test_tie_returns_casual():
    # "toll" hits flattery=1, "witzig" hits humor=1 — tie → casual
    assert predict_baseline("toll und witzig") == "casual"


def test_case_insensitive():
    assert predict_baseline("DU BIST SO TOLL!") == "flattery"
