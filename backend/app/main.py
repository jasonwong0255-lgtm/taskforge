from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from .auth import require_auth, verify_demo_password
from .config import settings
from .database import execute, fetch_all, fetch_one, get_connection, initialize_database
from .schemas import (
    Activity,
    Comment,
    CommentCreate,
    DashboardStats,
    Issue,
    IssueCreate,
    IssueUpdate,
    LoginRequest,
    LoginResponse,
    Project,
    ProjectCreate,
    ProjectUpdate,
    User,
    Workspace,
)
from .seed import reset_demo_data, seed_demo_data


SIMULATED_NOTICE = "All TaskForge records are simulated demonstration data for portfolio review."
DemoUser = Annotated[dict[str, str | int], Depends(require_auth)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    seed_demo_data()
    yield


app = FastAPI(
    title="TaskForge API",
    description="REST API for a simulated project and issue-tracking portfolio application.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def ensure_exists(table: str, record_id: int, label: str) -> None:
    if not fetch_one(f"SELECT id FROM {table} WHERE id = ?", (record_id,)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{label} not found.")


def ensure_project_key_available(key: str, project_id: int | None = None) -> None:
    existing = fetch_one("SELECT id FROM projects WHERE key = ?", (key,))
    if existing and existing["id"] != project_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Project key is already in use.")


def validate_project_refs(payload: ProjectCreate) -> None:
    ensure_exists("workspaces", payload.workspace_id, "Workspace")
    ensure_exists("users", payload.owner_id, "Owner")
    ensure_project_key_available(payload.key)


def validate_issue_refs(payload: IssueCreate) -> None:
    ensure_exists("projects", payload.project_id, "Project")
    if payload.assignee_id is not None:
        ensure_exists("users", payload.assignee_id, "Assignee")


def log_activity(actor_id: int, action: str, entity_type: str, entity_id: int, message: str) -> None:
    execute(
        """
        INSERT INTO activities (actor_id, action, entity_type, entity_id, message)
        VALUES (?, ?, ?, ?, ?)
        """,
        (actor_id, action, entity_type, entity_id, message),
    )


PROJECT_SELECT = """
    SELECT
        projects.*,
        workspaces.name AS workspace_name,
        users.name AS owner_name,
        COUNT(CASE WHEN issues.status != 'Done' THEN 1 END) AS open_issues
    FROM projects
    JOIN workspaces ON workspaces.id = projects.workspace_id
    JOIN users ON users.id = projects.owner_id
    LEFT JOIN issues ON issues.project_id = projects.id
"""


ISSUE_SELECT = """
    SELECT
        issues.*,
        projects.name AS project_name,
        projects.key AS project_key,
        users.name AS assignee_name,
        COUNT(comments.id) AS comment_count
    FROM issues
    JOIN projects ON projects.id = issues.project_id
    LEFT JOIN users ON users.id = issues.assignee_id
    LEFT JOIN comments ON comments.issue_id = issues.id
"""


def get_project_or_404(project_id: int) -> dict:
    project = fetch_one(
        PROJECT_SELECT + " WHERE projects.id = ? GROUP BY projects.id",
        (project_id,),
    )
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def get_issue_or_404(issue_id: int) -> dict:
    issue = fetch_one(
        ISSUE_SELECT + " WHERE issues.id = ? GROUP BY issues.id",
        (issue_id,),
    )
    if not issue:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issue not found.")
    return issue


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "TaskForge API"}


@app.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    if payload.email != settings.demo_email or not verify_demo_password(payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid demo credentials.")

    return LoginResponse(
        token=settings.demo_token,
        user={"id": 1, "name": "Alex Morgan", "email": settings.demo_email},
        simulated_data_notice=SIMULATED_NOTICE,
    )


@app.get("/dashboard", response_model=DashboardStats)
def dashboard(_: DemoUser) -> DashboardStats:
    active_projects = fetch_one("SELECT COUNT(*) AS total FROM projects WHERE status = 'active'")["total"]
    open_issues = fetch_one("SELECT COUNT(*) AS total FROM issues WHERE status != 'Done'")["total"]
    in_progress = fetch_one("SELECT COUNT(*) AS total FROM issues WHERE status = 'In Progress'")["total"]
    done = fetch_one("SELECT COUNT(*) AS total FROM issues WHERE status = 'Done'")["total"]
    high_priority = fetch_one(
        "SELECT COUNT(*) AS total FROM issues WHERE priority IN ('High', 'Critical') AND status != 'Done'"
    )["total"]
    return DashboardStats(
        active_projects=active_projects,
        open_issues=open_issues,
        issues_in_progress=in_progress,
        completed_issues=done,
        high_priority_issues=high_priority,
        recent_activity=list_activity(limit=8, _=_),
        simulated_data_notice=SIMULATED_NOTICE,
    )


@app.get("/workspaces", response_model=list[Workspace])
def list_workspaces(_: DemoUser) -> list[dict]:
    return fetch_all("SELECT * FROM workspaces ORDER BY id")


@app.get("/users", response_model=list[User])
def list_users(_: DemoUser) -> list[dict]:
    return fetch_all("SELECT id, name, email, role, is_demo FROM users ORDER BY id")


@app.get("/projects", response_model=list[Project])
def list_projects(_: DemoUser, include_archived: bool = False) -> list[dict]:
    where = "" if include_archived else " WHERE projects.status != 'archived'"
    return fetch_all(PROJECT_SELECT + where + " GROUP BY projects.id ORDER BY projects.updated_at DESC, projects.id")


@app.post("/projects", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, user: DemoUser) -> dict:
    validate_project_refs(payload)
    project_id = execute(
        """
        INSERT INTO projects (workspace_id, name, key, description, status, owner_id)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (payload.workspace_id, payload.name, payload.key, payload.description, payload.status, payload.owner_id),
    )
    log_activity(int(user["id"]), "project_created", "project", project_id, f"Created project {payload.name}.")
    return get_project_or_404(project_id)


@app.get("/projects/{project_id}", response_model=Project)
def get_project(project_id: int, _: DemoUser) -> dict:
    return get_project_or_404(project_id)


@app.put("/projects/{project_id}", response_model=Project)
def update_project(project_id: int, payload: ProjectUpdate, user: DemoUser) -> dict:
    get_project_or_404(project_id)
    ensure_exists("workspaces", payload.workspace_id, "Workspace")
    ensure_exists("users", payload.owner_id, "Owner")
    ensure_project_key_available(payload.key, project_id)
    execute(
        """
        UPDATE projects
        SET workspace_id = ?, name = ?, key = ?, description = ?, status = ?, owner_id = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (payload.workspace_id, payload.name, payload.key, payload.description, payload.status, payload.owner_id, project_id),
    )
    log_activity(int(user["id"]), "project_edited", "project", project_id, f"Updated project {payload.name}.")
    return get_project_or_404(project_id)


@app.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, user: DemoUser) -> None:
    project = get_project_or_404(project_id)
    execute("DELETE FROM projects WHERE id = ?", (project_id,))
    log_activity(int(user["id"]), "project_deleted", "project", project_id, f"Deleted project {project['name']}.")


@app.get("/issues", response_model=list[Issue])
def list_issues(
    _: DemoUser,
    search: str = "",
    project_id: int | None = None,
    status_filter: Annotated[str | None, Query(alias="status")] = None,
    priority: str | None = None,
    assignee_id: int | None = None,
    issue_type: str | None = None,
) -> list[dict]:
    clauses: list[str] = []
    params: list[str | int] = []

    if search:
        clauses.append("(issues.title LIKE ? OR issues.description LIKE ? OR issues.labels LIKE ?)")
        value = f"%{search}%"
        params.extend([value, value, value])
    if project_id:
        clauses.append("issues.project_id = ?")
        params.append(project_id)
    if status_filter:
        clauses.append("issues.status = ?")
        params.append(status_filter)
    if priority:
        clauses.append("issues.priority = ?")
        params.append(priority)
    if assignee_id:
        clauses.append("issues.assignee_id = ?")
        params.append(assignee_id)
    if issue_type:
        clauses.append("issues.issue_type = ?")
        params.append(issue_type)

    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    return fetch_all(
        ISSUE_SELECT + where + " GROUP BY issues.id ORDER BY issues.updated_at DESC, issues.id DESC",
        tuple(params),
    )


@app.post("/issues", response_model=Issue, status_code=status.HTTP_201_CREATED)
def create_issue(payload: IssueCreate, user: DemoUser) -> dict:
    validate_issue_refs(payload)
    issue_id = execute(
        """
        INSERT INTO issues (
            project_id, title, description, issue_type, status, priority, assignee_id, labels, due_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.project_id,
            payload.title,
            payload.description,
            payload.issue_type,
            payload.status,
            payload.priority,
            payload.assignee_id,
            payload.labels,
            payload.due_date,
        ),
    )
    log_activity(int(user["id"]), "issue_created", "issue", issue_id, f"Created issue {payload.title}.")
    return get_issue_or_404(issue_id)


@app.get("/issues/{issue_id}", response_model=Issue)
def get_issue(issue_id: int, _: DemoUser) -> dict:
    return get_issue_or_404(issue_id)


@app.put("/issues/{issue_id}", response_model=Issue)
def update_issue(issue_id: int, payload: IssueUpdate, user: DemoUser) -> dict:
    current = get_issue_or_404(issue_id)
    validate_issue_refs(payload)
    execute(
        """
        UPDATE issues
        SET project_id = ?, title = ?, description = ?, issue_type = ?, status = ?, priority = ?,
            assignee_id = ?, labels = ?, due_date = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            payload.project_id,
            payload.title,
            payload.description,
            payload.issue_type,
            payload.status,
            payload.priority,
            payload.assignee_id,
            payload.labels,
            payload.due_date,
            issue_id,
        ),
    )
    if current["status"] != payload.status:
        action = "status_changed"
        message = f"Moved {payload.title} from {current['status']} to {payload.status}."
    elif current["assignee_id"] != payload.assignee_id:
        action = "assignee_changed"
        message = f"Changed assignee for {payload.title}."
    else:
        action = "issue_edited"
        message = f"Updated issue {payload.title}."
    log_activity(int(user["id"]), action, "issue", issue_id, message)
    return get_issue_or_404(issue_id)


@app.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_issue(issue_id: int, user: DemoUser) -> None:
    issue = get_issue_or_404(issue_id)
    execute("DELETE FROM issues WHERE id = ?", (issue_id,))
    log_activity(int(user["id"]), "issue_deleted", "issue", issue_id, f"Deleted issue {issue['title']}.")


@app.get("/issues/{issue_id}/comments", response_model=list[Comment])
def list_comments(issue_id: int, _: DemoUser) -> list[dict]:
    ensure_exists("issues", issue_id, "Issue")
    return fetch_all(
        """
        SELECT comments.*, users.name AS author_name
        FROM comments
        JOIN users ON users.id = comments.author_id
        WHERE issue_id = ?
        ORDER BY comments.created_at, comments.id
        """,
        (issue_id,),
    )


@app.post("/issues/{issue_id}/comments", response_model=Comment, status_code=status.HTTP_201_CREATED)
def create_comment(issue_id: int, payload: CommentCreate, user: DemoUser) -> dict:
    issue = get_issue_or_404(issue_id)
    ensure_exists("users", payload.author_id, "Author")
    comment_id = execute(
        "INSERT INTO comments (issue_id, author_id, body) VALUES (?, ?, ?)",
        (issue_id, payload.author_id, payload.body),
    )
    log_activity(int(user["id"]), "comment_added", "issue", issue_id, f"Added a comment to {issue['title']}.")
    comment = fetch_one(
        """
        SELECT comments.*, users.name AS author_name
        FROM comments
        JOIN users ON users.id = comments.author_id
        WHERE comments.id = ?
        """,
        (comment_id,),
    )
    return comment


@app.delete("/issues/{issue_id}/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(issue_id: int, comment_id: int, user: DemoUser) -> None:
    comment = fetch_one("SELECT * FROM comments WHERE id = ? AND issue_id = ?", (comment_id, issue_id))
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found.")
    if comment["author_id"] != int(user["id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only your demonstration comments can be deleted.")
    execute("DELETE FROM comments WHERE id = ?", (comment_id,))
    log_activity(int(user["id"]), "comment_deleted", "issue", issue_id, "Deleted a demonstration comment.")


@app.get("/activity", response_model=list[Activity])
def list_activity(limit: int = 20, _: DemoUser = None) -> list[dict]:
    return fetch_all(
        """
        SELECT activities.*, users.name AS actor_name
        FROM activities
        JOIN users ON users.id = activities.actor_id
        ORDER BY activities.created_at DESC, activities.id DESC
        LIMIT ?
        """,
        (limit,),
    )


@app.post("/admin/reset-demo-data")
def reset_data(user: DemoUser) -> dict[str, str]:
    reset_demo_data()
    log_activity(int(user["id"]), "demo_reset", "workspace", 1, "Restored the original TaskForge simulated dataset.")
    return {"status": "reset", "message": "Demo data restored to the original simulated dataset."}
