import json
import os
from collections import Counter

MEMORY_FILE = "logs/memory.json"
HISTORY_FILE = "logs/evaluation_history.json"


def _ensure_json_file(path: str, default_value):
    """
    Create the JSON file if it does not exist or is empty.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    if not os.path.exists(path) or os.path.getsize(path) == 0:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(default_value, file, indent=2)


def load_memory() -> list[str]:
    """
    Load persistent feedback learned from previous runs.
    """
    _ensure_json_file(MEMORY_FILE, {"learned_feedback": []})

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("learned_feedback", [])


def save_evaluation_history(entry: dict):
    """
    Save every evaluation attempt for observability and audit history.
    """
    _ensure_json_file(HISTORY_FILE, [])

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)

    history.append(entry)

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2, ensure_ascii=False)


def update_memory_from_failures(failed_reasons: list[str]):
    """
    Learn from repeated failures.

    If similar failure feedback appears multiple times across runs,
    store it as reusable persistent memory.
    """
    if not failed_reasons:
        return

    _ensure_json_file(HISTORY_FILE, [])
    _ensure_json_file(MEMORY_FILE, {"learned_feedback": []})

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)

    all_failures = []

    for item in history:
        all_failures.extend(item.get("failed_reasons", []))

    all_failures.extend(failed_reasons)

    failure_counts = Counter(all_failures)

    repeated_failures = [
        reason
        for reason, count in failure_counts.items()
        if count >= 2
    ]

    with open(MEMORY_FILE, "r", encoding="utf-8") as file:
        memory_data = json.load(file)

    learned_feedback = memory_data.get("learned_feedback", [])

    for reason in repeated_failures:
        lesson = f"Avoid this repeated issue in future lessons: {reason}"

        if lesson not in learned_feedback:
            learned_feedback.append(lesson)

    memory_data["learned_feedback"] = learned_feedback

    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(
            memory_data,
            file,
            indent=2,
            ensure_ascii=False
        )