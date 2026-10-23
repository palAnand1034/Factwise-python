
import json
import uuid

from user import User
from team import Team

users = User()
teams = Team()
suffix = uuid.uuid4().hex[:8]

user_result = users.create_user(json.dumps({
    "name": f"team_admin_{suffix}",
    "display_name": "Team Administrator",
}))
admin_id = json.loads(user_result)["id"]

team_result = teams.create_team(json.dumps({
    "name": f"Practice Team {suffix}",
    "description": "Testing team functionality",
    "admin": admin_id,
}))
team_id = json.loads(team_result)["id"]

print("Created team:", teams.describe_team(json.dumps({"id": team_id})))
print("All teams:", teams.list_teams())
print("Team members:", teams.list_team_users(json.dumps({"id": team_id})))
print("User teams:", users.get_user_teams(json.dumps({"id": admin_id})))
