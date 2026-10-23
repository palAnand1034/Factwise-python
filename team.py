
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from team_base import TeamBase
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


class Team(TeamBase):

    @staticmethod
    def _find_team(db: dict[str, Any], team_id: str) -> dict[str, Any]:
        """Find a team by ID or raise a validation error."""
        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("A valid team ID is required.")

        team = next(
            (item for item in db["teams"] if item.get("id") == team_id),
            None,
        )

        if team is None:
            raise ValueError("Team not found.")

        return team

    @staticmethod
    def _validate_name_description(name: Any, description: Any) -> tuple[str, str]:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("A valid team name is required.")

        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters.")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters.")

        return name, description

    @staticmethod
    def _user_ids(db: dict[str, Any]) -> set[str]:
        return {user["id"] for user in db["users"]}

    def create_team(self, request: str) -> str:
        data = _parse_request(request)

        name, description = self._validate_name_description(
            data.get("name"),
            data.get("description", ""),
        )
        admin = data.get("admin")

        db = load_data()

        if any(t["name"].casefold() == name.casefold() for t in db["teams"]):
            raise ValueError("Team name already exists.")

        if admin not in self._user_ids(db):
            raise ValueError("Administrator user does not exist.")

        team_id = str(uuid.uuid4())

        db["teams"].append({
            "id": team_id,
            "name": name,
            "description": description,
            "admin": admin,
            "users": [admin],
            "creation_time": current_time(),
        })

        save_data(db)
        return json.dumps({"id": team_id})

    def list_teams(self) -> str:
        db = load_data()

        return json.dumps([
            {
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"],
            }
            for team in db["teams"]
        ])

    def describe_team(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        team = self._find_team(db, data.get("id"))

        return json.dumps({
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"],
        })

    def update_team(self, request: str) -> str:
        data = _parse_request(request)
        updates = data.get("team")

        if not isinstance(updates, dict):
            raise ValueError("'team' must be a JSON object.")

        db = load_data()
        team = self._find_team(db, data.get("id"))

        name, description = self._validate_name_description(
            updates.get("name", team["name"]),
            updates.get("description", team["description"]),
        )
        admin = updates.get("admin", team["admin"])

        if any(
            other["id"] != team["id"]
            and other["name"].casefold() == name.casefold()
            for other in db["teams"]
        ):
            raise ValueError("Team name already exists.")

        if admin not in self._user_ids(db):
            raise ValueError("Administrator user does not exist.")

        team["name"] = name
        team["description"] = description
        team["admin"] = admin

        # The new administrator must be a team member.
        if admin not in team["users"]:
            team["users"].append(admin)

        save_data(db)
        return json.dumps({"success": True})

    def add_users_to_team(self, request: str) -> str:
        data = _parse_request(request)
        users = data.get("users")

        if not isinstance(users, list):
            raise ValueError("'users' must be a list.")

        if len(users) > 50:
            raise ValueError("Cannot process more than 50 users in one request.")

        if any(not isinstance(user_id, str) or not user_id for user_id in users):
            raise ValueError("Every user ID must be a non-empty string.")

        db = load_data()
        team = self._find_team(db, data.get("id"))
        known_ids = self._user_ids(db)

        if any(user_id not in known_ids for user_id in users):
            raise ValueError("One or more users do not exist.")

        existing = set(team["users"])
        new_users = list(dict.fromkeys(
            user_id for user_id in users if user_id not in existing
        ))

        team["users"].extend(new_users)
        save_data(db)

        return json.dumps({"success": True})

    def remove_users_from_team(self, request: str) -> str:
        data = _parse_request(request)
        users = data.get("users")

        if not isinstance(users, list):
            raise ValueError("'users' must be a list.")

        if len(users) > 50:
            raise ValueError("Cannot process more than 50 users in one request.")

        if any(not isinstance(user_id, str) or not user_id for user_id in users):
            raise ValueError("Every user ID must be a non-empty string.")

        db = load_data()
        team = self._find_team(db, data.get("id"))
        known_ids = self._user_ids(db)

        if any(user_id not in known_ids for user_id in users):
            raise ValueError("One or more users do not exist.")

        if team["admin"] in users:
            raise ValueError("The team administrator cannot be removed.")

        users_to_remove = set(users)
        team["users"] = [
            user_id for user_id in team["users"]
            if user_id not in users_to_remove
        ]

        save_data(db)
        return json.dumps({"success": True})

    def list_team_users(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        team = self._find_team(db, data.get("id"))

        users_by_id = {
            user["id"]: user for user in db["users"]
        }

        members = [
            {
                "id": user_id,
                "name": users_by_id[user_id]["name"],
                "display_name": users_by_id[user_id]["display_name"],
            }
            for user_id in team["users"]
            if user_id in users_by_id
        ]

        return json.dumps(members)
