
import json
import uuid

from user import User
from team import Team
from project_board import ProjectBoard

users = User()
teams = Team()
boards = ProjectBoard()
suffix = uuid.uuid4().hex[:8]

user_id = json.loads(users.create_user(json.dumps({
    "name": f"board_tester_{suffix}",
    "display_name": "Board Tester",
})))["id"]

team_id = json.loads(teams.create_team(json.dumps({
    "name": f"Board Testing Team {suffix}",
    "description": "Team for board testing",
    "admin": user_id,
})))["id"]

board_id = json.loads(boards.create_board(json.dumps({
    "name": f"Website Launch {suffix}",
    "description": "Track website development",
    "team_id": team_id,
})))["id"]

print("Open boards:", boards.list_boards(json.dumps({"id": team_id})))

task_id = json.loads(boards.add_task(json.dumps({
    "board_id": board_id,
    "title": f"Build Login Page {suffix}",
    "description": "Create the login screen",
    "user_id": user_id,
})))["id"]

print("Task update:", boards.update_task_status(json.dumps({
    "id": task_id,
    "status": "COMPLETE",
})))

print("Export:", boards.export_board(json.dumps({"id": board_id})))
print("Close board:", boards.close_board(json.dumps({"id": board_id})))
    