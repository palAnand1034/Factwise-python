
from django.urls import path
from . import views

urlpatterns = [
    # Users
    path("users/", views.users, name="users"),
    path("users/<str:user_id>/", views.user_detail, name="user-detail"),
    path("users/<str:user_id>/teams/", views.user_teams, name="user-teams"),

    # Teams
    path("teams/", views.teams, name="teams"),
    path("teams/<str:team_id>/", views.team_detail, name="team-detail"),
    path("teams/<str:team_id>/users/", views.team_users, name="team-users"),
    path("teams/<str:team_id>/boards/", views.team_boards, name="team-boards"),

    # Boards
    path("boards/", views.boards, name="boards"),
    path("boards/<str:board_id>/", views.board_detail, name="board-detail"),

    # Tasks
    path("tasks/", views.tasks, name="tasks"),
]
