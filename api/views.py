
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from user import User
from team import Team
from project_board import ProjectBoard


user_service = User()
team_service = Team()
board_service = ProjectBoard()


def parse_body(request):
    """Parse a JSON request body and require a JSON object."""
    try:
        data = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("Request body must contain valid JSON.")

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object.")

    return data


def api_response(operation, *args):
    """Run a service method and convert its JSON-string result to a response."""
    try:
        result = operation(*args)
        return JsonResponse(json.loads(result), safe=False)
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        return JsonResponse({"error": str(exc)}, status=400)


def body_response(request, operation, build_payload=None):
    """Parse a request body and invoke a service method."""
    try:
        data = parse_body(request)
        payload = build_payload(data) if build_payload else data
        return api_response(operation, json.dumps(payload))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)


def method_not_allowed():
    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def users(request):
    if request.method == "GET":
        return api_response(user_service.list_users)

    if request.method == "POST":
        return body_response(request, user_service.create_user)

    return method_not_allowed()


@csrf_exempt
def user_detail(request, user_id):
    payload = json.dumps({"id": user_id})

    if request.method == "GET":
        return api_response(user_service.describe_user, payload)

    if request.method == "PATCH":
        return body_response(
            request,
            user_service.update_user,
            lambda data: {"id": user_id, "user": data},
        )

    if request.method == "DELETE":
        return JsonResponse(
            {"error": "User deletion is not part of the supplied interface"},
            status=405,
        )

    return method_not_allowed()


@csrf_exempt
def user_teams(request, user_id):
    if request.method != "GET":
        return method_not_allowed()

    return api_response(
        user_service.get_user_teams,
        json.dumps({"id": user_id}),
    )


@csrf_exempt
def teams(request):
    if request.method == "GET":
        return api_response(team_service.list_teams)

    if request.method == "POST":
        return body_response(request, team_service.create_team)

    return method_not_allowed()


@csrf_exempt
def team_detail(request, team_id):
    payload = json.dumps({"id": team_id})

    if request.method == "GET":
        return api_response(team_service.describe_team, payload)

    if request.method == "PATCH":
        return body_response(
            request,
            team_service.update_team,
            lambda data: {"id": team_id, "team": data},
        )

    return method_not_allowed()


@csrf_exempt
def team_users(request, team_id):
    if request.method == "GET":
        return api_response(
            team_service.list_team_users,
            json.dumps({"id": team_id}),
        )

    if request.method in ("POST", "DELETE"):
        operation = (
            team_service.add_users_to_team
            if request.method == "POST"
            else team_service.remove_users_from_team
        )
        return body_response(
            request,
            operation,
            lambda data: {"id": team_id, "users": data.get("users")},
        )

    return method_not_allowed()


@csrf_exempt
def boards(request):
    if request.method != "POST":
        return method_not_allowed()

    return body_response(request, board_service.create_board)


@csrf_exempt
def team_boards(request, team_id):
    if request.method != "GET":
        return method_not_allowed()

    return api_response(
        board_service.list_boards,
        json.dumps({"id": team_id}),
    )


@csrf_exempt
def board_detail(request, board_id):
    if request.method != "POST":
        return method_not_allowed()

    try:
        data = parse_body(request)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    action = data.get("action")
    operations = {
        "close": board_service.close_board,
        "export": board_service.export_board,
    }

    operation = operations.get(action)
    if operation is None:
        return JsonResponse(
            {"error": "Unsupported board action. Use 'close' or 'export'."},
            status=400,
        )

    return api_response(operation, json.dumps({"id": board_id}))


@csrf_exempt
def tasks(request):
    if request.method != "POST":
        return method_not_allowed()

    try:
        data = parse_body(request)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    action = data.get("action")

    if action == "update_status":
        return api_response(board_service.update_task_status, json.dumps(data))

    if action in (None, "add"):
        return api_response(board_service.add_task, json.dumps(data))

    return JsonResponse({"error": "Unsupported task action"}, status=400)
