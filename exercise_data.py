"""Publiczny katalog US-01, niezależny od kont użytkowników."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def load_exercises() -> list[dict]:
    return json.loads((ROOT / 'exercises.json').read_text(encoding='utf-8'))

def filter_by_category(category: str) -> list[dict]:
    return [ex for ex in load_exercises() if ex['category'].casefold() == category.strip().casefold()]

def filter_by_body_part(body_part: str) -> list[dict]:
    return [ex for ex in load_exercises() if ex['body_part'].casefold() == body_part.strip().casefold()]
