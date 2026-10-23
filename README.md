# FactWise Team Project Planner

## Overview

A Django-based REST API for managing users, teams, project boards, and tasks. The application uses local JSON file storage for persistence and provides HTTP endpoints for interacting with the project planner.

## Features

- **User Management:** Create, list, describe, and update users.
- **Team Management:** Create and manage teams, including adding and removing team members.
- **Project Boards:** Create boards, list open team boards, close boards, and export board details.
- **Task Management:** Add tasks to boards and update task statuses.
- **Data Persistence:** Store application data locally in JSON format.
- **Input Validation:** Validate incoming JSON requests and handle invalid inputs.
- **Django API:** Expose application functionality through HTTP endpoints.
- **Board Export:** Generate text reports containing board and task details.

## Technology Stack

- Python
- Django
- JSON for local data persistence

## Project Structure

```text
factwise-python/
├── api/
│   ├── urls.py              # API URL routes
│   └── views.py             # API request handlers
├── config/
│   ├── settings.py          # Django settings
│   └── urls.py              # Main URL configuration
├── db/                      # Local application data storage
├── out/                     # Generated board export reports
├── project_board.py         # Project board implementation
├── project_board_base.py    # Project board base class
├── team.py                  # Team implementation
├── team_base.py             # Team base class
├── user.py                  # User implementation
├── user_base.py             # User base class
├── storage.py               # JSON storage operations
├── manage.py                # Django management script
├── requirements.txt         # Python dependencies
├── ProblemStatement.md      # Original problem statement
└── README.md                # Project documentation
```

## Setup and Installation

### Prerequisites

- Python installed on your system.
- A terminal or command prompt.

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Windows Command Prompt:

```bat
.venv\Scripts\activate.bat
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Django development server

```bash
python manage.py runserver
```

The API server will be available at:

`http://127.0.0.1:8000/`

## API Endpoints

All endpoints are prefixed with `/api/`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/users/` | List users |
| POST | `/api/users/` | Create a user |
| GET | `/api/users/<user_id>/` | Get user details |
| PATCH | `/api/users/<user_id>/` | Update a user |
| GET | `/api/users/<user_id>/teams/` | List a user's teams |
| GET | `/api/teams/` | List teams |
| POST | `/api/teams/` | Create a team |
| GET | `/api/teams/<team_id>/` | Get team details |
| PATCH | `/api/teams/<team_id>/` | Update a team |
| GET | `/api/teams/<team_id>/users/` | List team members |
| POST | `/api/teams/<team_id>/users/` | Add team members |
| DELETE | `/api/teams/<team_id>/users/` | Remove team members |
| GET | `/api/teams/<team_id>/boards/` | List a team's open boards |
| POST | `/api/boards/` | Create a project board |
| POST | `/api/boards/<board_id>/` | Close or export a board |
| POST | `/api/tasks/` | Add a task or update task status |

Request bodies and responses use JSON. The required fields, validation rules, and constraints are enforced by the corresponding service methods.

### Board Actions

The board detail endpoint accepts a JSON body containing an `action` field.

Close a board:

```json
{
  "action": "close"
}
```

Export a board:

```json
{
  "action": "export"
}
```

### Task Actions

Add a task by sending the task details, including `board_id`, to `/api/tasks/`.

Update a task's status by including the `action` field:

```json
{
  "action": "update_status",
  "id": "TASK_ID",
  "status": "IN_PROGRESS"
}
```

Supported task statuses are:

- `OPEN`
- `IN_PROGRESS`
- `COMPLETE`

## Design Decisions and Assumptions

- **Base Classes:** The supplied abstract base classes define the expected interface and method-specific constraints. Concrete implementations extend these classes to keep the application modular.
- **JSON Persistence:** Application data is stored in a local JSON file, avoiding the need for an external database server.
- **Django Integration:** Django exposes the application through HTTP endpoints, while the core business logic remains separate from the API layer.
- **Input Validation:** Invalid JSON, malformed requests, and invalid operations return appropriate errors instead of silently succeeding.
- **Board Exports:** Exported board reports are written as text files to the `out/` directory.
- **Task Creation:** A `board_id` is required to associate each task with its project board, even though it is omitted from the example request in the supplied base-class docstring.
- **Task Statuses:** Tasks support `OPEN`, `IN_PROGRESS`, and `COMPLETE` statuses.
- **Board Closure:** A board can be closed only after all its tasks have reached the `COMPLETE` status.
- **Team Membership Limit:** A maximum of 50 user IDs can be submitted in a single add/remove members request.
- **Administrator Membership:** The current team administrator cannot be removed using the member-removal operation.
- **API Scope:** The API supports operations defined by the supplied interfaces. Unsupported operations return an appropriate HTTP error.
- **Generated Files:** The JSON data file and exported reports are generated at runtime. Test data and generated database files are excluded from the submission ZIP.

## Running Tests

Run the available test scripts from the project root:

```bash
python test_user.py
python test_team.py
python test_board.py
```

Check the Django project configuration:

```bash
python manage.py check
```

Compile the Python source files to check for syntax errors:

```bash
python -m compileall user.py team.py project_board.py storage.py api
```

## Submission Guidelines

Before creating the submission ZIP:

- Include the application source code and supplied base classes.
- Include `README.md` and `requirements.txt`.
- Include the Django project configuration and API files.
- Exclude the `.venv/` virtual environment.
- Exclude generated application data, including `db/store.json`, and test data.
- Exclude `db.sqlite3` if it is present and is not required by the application.
- Exclude Python cache directories such as `__pycache__/` and compiled `.pyc` files.
- Exclude generated export reports and other temporary files.

Keep the `db/` directory itself if required by the application, even when excluding its generated data files.

## Notes

This project was developed to satisfy the FactWise Team Project Planner assessment. The original requirements and method-specific constraints are documented in `ProblemStatement.md`.