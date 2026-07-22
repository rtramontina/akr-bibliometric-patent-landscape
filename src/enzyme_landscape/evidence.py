"""Patent-disclosure evidence taxonomy.

The ladder describes what a patent family discloses. It is not independent
experimental validation, legal validity or commercial adoption.
"""

EVIDENCE_LEVELS = {
    "E0": "mention only; central technical relevance not established",
    "E1": "claimed use without a sufficient technical description",
    "E2": "technically described without reviewed experimental evidence",
    "E3": "experimentally demonstrated in a reviewed supporting passage",
    "E4": "quantified outcome reported in a reviewed supporting passage",
    "E5": "process, scale or production evidence reported",
}


def validate_evidence_level(value: str) -> str:
    level = value.strip().upper().split("_", 1)[0]
    if level not in EVIDENCE_LEVELS:
        raise ValueError(f"Unknown evidence level: {value!r}")
    return level

