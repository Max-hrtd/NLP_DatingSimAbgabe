KEYWORDS = {
    "flattery": [
        "toll", "beeindruckend", "bewundernswert", "einzigartig", "faszinierend",
        "fantastisch", "wunderschön", "klug", "talentiert", "großartig",
        "unglaublich", "wunderbar", "brillant", "genial",
    ],
    "humor": [
        "witzig", "lustig", "lachen", "scherz", "spaß", "joke", "haha",
        "komisch", "amüsant", "witzchen", "lachhaft", "ulkig",
    ],
    "logic": [
        "weil", "deshalb", "daher", "statistik", "beweis", "fakt", "studien",
        "logisch", "vernünftig", "daten", "belegt", "zeigt", "ergibt",
    ],
    "pressure": [
        "musst", "letzte chance", "jetzt oder nie", "bitte bitte", "ich flehe",
        "dringend", "schnell entscheiden", "sofort", "unbedingt", "keine zeit",
    ],
}


def predict_baseline(text: str) -> str:
    """Keyword-based persuasion classifier. Returns: casual, flattery, humor, logic, pressure."""
    text_lower = text.lower()
    scores = {
        label: sum(1 for kw in keywords if kw in text_lower)
        for label, keywords in KEYWORDS.items()
    }
    max_score = max(scores.values())
    if max_score == 0:
        return "casual"
    winners = [label for label, score in scores.items() if score == max_score]
    if len(winners) == 1:
        return winners[0]
    return "casual"
