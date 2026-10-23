
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from user_base import UserBase
from storage import load_data, save_data


def current_time() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_request(request: str) -> dict[str, Any]:
    """Parse a JSON request and ensure its root is an object."""
    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("Request must contain valid JSON.") from exc

    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object.")

    return data


class User(UserBase):

    @staticmethod
    def _find_user(db: dict[str, Any], user_id: str) -> dict[str, Any]:
        """Find a user by ID or raise a validation error."""
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user ID is required.")

        user = next(
            (u for u in db["users"] if u.get("id") == user_id),
            None,
        )

        if user is None:
            raise ValueError("User not found.")

        return user

    def create_user(self, request: str) -> str:
        data = _parse_request(request)

        name = data.get("name")
        display_name = data.get("display_name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("A valid username is required.")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("A valid display name is required.")

        name = name.strip()
        display_name = display_name.strip()

        if len(name) > 64:
            raise ValueError("Username cannot exceed 64 characters.")

        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters.")

        db = load_data()
        normalized_name = name.casefold()

        if any(
            u["name"].casefold() == normalized_name
            for u in db["users"]
        ):
            raise ValueError("Username already exists.")

        user_id = str(uuid.uuid4())

        db["users"].append({
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "creation_time": current_time(),
        })

        save_data(db)
        return json.dumps({"id": user_id})

    def list_users(self) -> str:
        db = load_data()

        users = [
            {
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"],
            }
            for user in db["users"]
        ]

        return json.dumps(users)

    def describe_user(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        user = self._find_user(db, data.get("id"))

        return json.dumps({
            "name": user["name"],
            "description": user["display_name"],
            "creation_time": user["creation_time"],
        })

    def update_user(self, request: str) -> str:
        data = _parse_request(request)
        updates = data.get("user")

        if not isinstance(updates, dict):
            raise ValueError("'user' must be a JSON object.")

        if "name" in updates:
            raise ValueError("Username cannot be updated.")

        display_name = updates.get("display_name")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("A valid display name is required.")

        display_name = display_name.strip()

        if len(display_name) > 128:
            raise ValueError("Display name cannot exceed 128 characters.")

        db = load_data()
        user = self._find_user(db, data.get("id"))

        user["display_name"] = display_name
        save_data(db)

        return json.dumps({"success": True})

    def get_user_teams(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        user_id = data.get("id")

        self._find_user(db, user_id)

        teams = [
            {
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
            }
            for team in db["teams"]
            if user_id in team.get("users", [])
        ]

        return json.dumps(teams)
