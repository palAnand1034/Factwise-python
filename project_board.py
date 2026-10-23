
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from project_board_base import ProjectBoardBase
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


class ProjectBoard(ProjectBoardBase):

    @staticmethod
    def _find_item(items: list[dict], item_id: str, label: str) -> dict:
        """Find an item by ID or raise a clear validation error."""
        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(f"A valid {label.lower()} ID is required.")

        item = next(
            (entry for entry in items if entry.get("id") == item_id),
            None,
        )

        if item is None:
            raise ValueError(f"{label} not found.")

        return item

    @staticmethod
    def _validate_name_description(
        name: Any,
        description: Any,
        name_label: str,
    ) -> tuple[str, str]:
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"A valid {name_label.lower()} is required.")

        if not isinstance(description, str):
            raise ValueError("Description must be text.")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError(f"{name_label} cannot exceed 64 characters.")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters.")

        return name, description

    def create_board(self, request: str) -> str:
        data = _parse_request(request)

        name, description = self._validate_name_description(
            data.get("name"),
            data.get("description", ""),
            "Board name",
        )

        team_id = data.get("team_id")
        creation_time = data.get("creation_time", current_time())

        if not isinstance(creation_time, str) or not creation_time.strip():
            raise ValueError("creation_time must be a non-empty string.")

        db = load_data()
        self._find_item(db["teams"], team_id, "Team")

        if any(
            board["team_id"] == team_id
            and board["name"].casefold() == name.casefold()
            for board in db["boards"]
        ):
            raise ValueError("Board name already exists for this team.")

        board_id = str(uuid.uuid4())

        db["boards"].append({
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "status": "OPEN",
            "creation_time": creation_time,
            "end_time": None,
        })

        save_data(db)
        return json.dumps({"id": board_id})

    def close_board(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        board = self._find_item(db["boards"], data.get("id"), "Board")

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed.")

        if any(
            task["status"] != "COMPLETE"
            for task in db["tasks"]
            if task["board_id"] == board["id"]
        ):
            raise ValueError("All tasks must be COMPLETE before closing.")

        board["status"] = "CLOSED"
        board["end_time"] = current_time()

        save_data(db)
        return json.dumps({"success": True})

    def add_task(self, request: str) -> str:
        data = _parse_request(request)

        title, description = self._validate_name_description(
            data.get("title"),
            data.get("description", ""),
            "Task title",
        )

        board_id = data.get("board_id")
        user_id = data.get("user_id")

        db = load_data()
        board = self._find_item(db["boards"], board_id, "Board")

        if board["status"] != "OPEN":
            raise ValueError("Tasks can only be added to OPEN boards.")

        team = self._find_item(db["teams"], board["team_id"], "Team")

        if user_id not in team.get("users", []):
            raise ValueError("Task assignee must belong to the board's team.")

        if any(
            task["board_id"] == board_id
            and task["title"].casefold() == title.casefold()
            for task in db["tasks"]
        ):
            raise ValueError("Task title must be unique within the board.")

        task_id = str(uuid.uuid4())

        db["tasks"].append({
            "id": task_id,
            "board_id": board_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "status": "OPEN",
            "creation_time": current_time(),
        })

        save_data(db)
        return json.dumps({"id": task_id})

    def update_task_status(self, request: str) -> str:
        data = _parse_request(request)
        status = data.get("status")

        allowed_statuses = {"OPEN", "IN_PROGRESS", "COMPLETE"}

        if not isinstance(status, str) or status not in allowed_statuses:
            raise ValueError("Invalid task status.")

        db = load_data()
        task = self._find_item(db["tasks"], data.get("id"), "Task")
        board = self._find_item(db["boards"], task["board_id"], "Board")

        if board["status"] != "OPEN":
            raise ValueError("Cannot update tasks on a closed board.")

        task["status"] = status

        save_data(db)
        return json.dumps({"success": True})

    def list_boards(self, request: str) -> str:
        data = _parse_request(request)
        team_id = data.get("id")
        db = load_data()

        self._find_item(db["teams"], team_id, "Team")

        boards = [
            {"id": board["id"], "name": board["name"]}
            for board in db["boards"]
            if board["team_id"] == team_id and board["status"] == "OPEN"
        ]

        return json.dumps(boards)

    def export_board(self, request: str) -> str:
        data = _parse_request(request)
        db = load_data()
        board = self._find_item(db["boards"], data.get("id"), "Board")

        tasks = [
            task for task in db["tasks"]
            if task["board_id"] == board["id"]
        ]

        users_by_id = {user["id"]: user for user in db["users"]}

        lines = [
            "=" * 64,
            f"PROJECT BOARD: {board['name']}",
            "=" * 64,
            f"Description : {board['description']}",
            f"Status      : {board['status']}",
            f"Created     : {board['creation_time']}",
            f"Closed      : {board['end_time'] or 'Not closed'}",
            f"Total tasks : {len(tasks)}",
            "",
            "TASK DETAILS",
            "-" * 64,
        ]

        for index, task in enumerate(tasks, start=1):
            assignee = users_by_id.get(task["user_id"], {})
            assignee_name = assignee.get("display_name", "Unknown")

            lines.extend([
                f"{index}. {task['title']}",
                f"   Status      : {task['status']}",
                f"   Assigned to : {assignee_name}",
                f"   Description : {task['description']}",
                f"   Created     : {task['creation_time']}",
                "",
            ])

        lines.append("=" * 64)

        output_dir = Path(__file__).resolve().parent / "out"
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"board_{board['id']}.txt"
        output_file = output_dir / filename
        output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        return json.dumps({"out_file": filename})
