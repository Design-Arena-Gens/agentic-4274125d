"""Lightweight AI classifier placeholder."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


@dataclass(slots=True)
class ClassificationResult:
    label: str
    confidence: float


class RuleBasedClassifier:
    def __init__(self) -> None:
        self.keyword_map: dict[str, str] = {
            "spam": "spam",
            "scam": "fraud",
            "hilfe": "support",
            "support": "support",
        }

    async def classify(self, text: str, labels: Iterable[str] | None = None) -> ClassificationResult:
        lowered = text.lower()
        if labels:
            for label in labels:
                if label.lower() in lowered:
                    return ClassificationResult(label=label, confidence=0.9)
        for keyword, label in self.keyword_map.items():
            if re.search(rf"\b{re.escape(keyword)}\b", lowered):
                return ClassificationResult(label=label, confidence=0.75)
        return ClassificationResult(label="general", confidence=0.5)


classifier = RuleBasedClassifier()
