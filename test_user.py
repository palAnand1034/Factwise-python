
import json
import uuid

from user import User

user_service = User()
suffix = uuid.uuid4().hex[:8]

request = json.dumps({
    "name": f"test_user_{suffix}",
    "display_name": "Test User",
})

result = user_service.create_user(request)
user_id = json.loads(result)["id"]

print("Create user:", result)
print("List users:", user_service.list_users())
print(
    "Describe user:",
    user_service.describe_user(json.dumps({"id": user_id})),
)
