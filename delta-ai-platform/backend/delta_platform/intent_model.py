"""Small, transparent command-intent classifier trained from local examples.

This is an educational statistical classifier, not a generative language model.
It only proposes fixed, read-only commands from the bundled intent catalogue.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_DATASET = Path(__file__).with_name("intent_examples.json")
CONFIDENCE_THRESHOLD = 0.42


def tokenize(text: str) -> list[str]:
    """Normalize Arabic/English text and return word tokens."""
    value = unicodedata.normalize("NFKC", text).lower()
    value = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", value)
    value = value.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"}))
    return re.findall(r"[a-z0-9]+|[\u0600-\u06ff]+", value)


class CommandIntentModel:
    """Multinomial Naive Bayes model trained locally from labelled examples."""

    def __init__(self, dataset: dict[str, Any]):
        self.intents = dataset["intents"]
        self.examples = dataset["examples"]
        self.labels = sorted(self.intents)
        self.vocabulary: set[str] = set()
        self.word_counts: dict[str, Counter[str]] = defaultdict(Counter)
        self.total_words: Counter[str] = Counter()
        self.example_counts: Counter[str] = Counter()
        self._train()

    @classmethod
    def from_file(cls, path: Path = DEFAULT_DATASET) -> "CommandIntentModel":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(data)

    def _train(self) -> None:
        for example in self.examples:
            label = example["intent"]
            if label not in self.intents:
                raise ValueError(f"Unknown intent label: {label}")
            tokens = tokenize(example["text"])
            if not tokens:
                raise ValueError("Training examples must contain at least one token.")
            self.example_counts[label] += 1
            self.word_counts[label].update(tokens)
            self.total_words[label] += len(tokens)
            self.vocabulary.update(tokens)
        if not self.examples or not self.vocabulary:
            raise ValueError("The local intent dataset is empty.")

    def classify(self, text: str) -> dict[str, Any]:
        tokens = tokenize(text)
        if not tokens:
            return self._unknown("لم أتعرف على كلمات كافية في الطلب.")
        if not any(token in self.vocabulary for token in tokens):
            return self._unknown("لا توجد كلمات معروفة في هذا الطلب. لن أقترح أمراً.")

        vocab_size = max(1, len(self.vocabulary))
        total_examples = sum(self.example_counts.values())
        log_scores: dict[str, float] = {}
        for label in self.labels:
            prior = self.example_counts[label] / total_examples
            score = math.log(prior)
            denominator = self.total_words[label] + vocab_size
            for token in tokens:
                score += math.log(
                    (self.word_counts[label][token] + 1) / denominator
                )
            log_scores[label] = score

        max_score = max(log_scores.values())
        exp_scores = {key: math.exp(value - max_score) for key, value in log_scores.items()}
        normalizer = sum(exp_scores.values())
        probabilities = {key: value / normalizer for key, value in exp_scores.items()}
        ranked = sorted(probabilities.items(), key=lambda item: item[1], reverse=True)
        best_label, confidence = ranked[0]
        second_confidence = ranked[1][1] if len(ranked) > 1 else 0.0
        recognized = confidence >= CONFIDENCE_THRESHOLD and (confidence - second_confidence) >= 0.08

        result: dict[str, Any] = {
            "recognized": recognized,
            "intent": best_label if recognized else None,
            "confidence": round(confidence, 4),
            "alternatives": [
                {"intent": label, "confidence": round(probability, 4)}
                for label, probability in ranked[:3]
            ],
            "training_examples": len(self.examples),
            "vocabulary_size": len(self.vocabulary),
            "model": "multinomial-naive-bayes-v0.1",
        }
        if recognized:
            definition = self.intents[best_label]
            result.update({
                "command": definition["command"],
                "description": definition["description"],
                "safety": "read-only",
            })
        else:
            result.update({
                "command": None,
                "description": "لم أصل إلى ثقة كافية. لن أقترح أمراً للتنفيذ.",
                "safety": "no-command",
            })
        return result

    def _unknown(self, message: str) -> dict[str, Any]:
        return {
            "recognized": False,
            "intent": None,
            "confidence": 0.0,
            "alternatives": [],
            "command": None,
            "description": message,
            "safety": "no-command",
            "training_examples": len(self.examples),
            "vocabulary_size": len(self.vocabulary),
            "model": "multinomial-naive-bayes-v0.1",
        }

    def model_info(self) -> dict[str, Any]:
        return {
            "name": "Delta Command Intent Model",
            "version": "0.1.0",
            "algorithm": "Multinomial Naive Bayes",
            "training_examples": len(self.examples),
            "intent_count": len(self.intents),
            "vocabulary_size": len(self.vocabulary),
            "intents": [
                {"id": key, "description": value["description"], "command": value["command"]}
                for key, value in sorted(self.intents.items())
            ],
            "execution": "disabled; this model only proposes commands",
            "training": "local labelled examples; no pretrained weights or network calls",
        }
