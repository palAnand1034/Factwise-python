
import json
import os
import tempfile
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
DB_FILE = DB_DIR / "store.json"

DATA_KEYS = ("users", "teams", "boards", "tasks")


def load_data() -> dict[str, Any]:
    """Load application data from the JSON storage file."""
    DB_DIR.mkdir(parents=True, exist_ok=True)

    if not DB_FILE.exists():
        return {key: [] for key in DATA_KEYS}

    try:
        with DB_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Storage file contains invalid JSON: {DB_FILE}"
        ) from exc

    if not isinstance(data, dict):
        raise ValueError("Storage file must contain a JSON object.")

    for key in DATA_KEYS:
        if key not in data:
            data[key] = []
        elif not isinstance(data[key], list):
            raise ValueError(
                f"Invalid storage data: '{key}' must be a list."
            )

    return data


def save_data(data: dict[str, Any]) -> None:
    """Atomically save application data to the JSON storage file."""
    if not isinstance(data, dict):
        raise ValueError("Data must be a dictionary.")

    for key in DATA_KEYS:
        if key not in data or not isinstance(data[key], list):
            raise ValueError(f"'{key}' must exist and contain a list.")

    DB_DIR.mkdir(parents=True, exist_ok=True)

    fd, temp_path = tempfile.mkstemp(
        dir=DB_DIR,
        prefix="store_",
        suffix=".tmp",
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temp_path, DB_FILE)

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
