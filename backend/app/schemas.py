from typing import Literal

from pydantic import BaseModel, EmailStr, Field


IssueType = Literal["Task", "Bug", "Feature", "Improvement"]
IssueStatus = Literal["Backlog", "To Do", "In Progress", "Review", "Done"]
Priority = Literal["Low", "Medium", "High", "Critical"]
ProjectStatus = Literal["active", "archived"]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4, max_length=100)


class LoginResponse(BaseModel):
    token: str
    user: dict[str, str | int]
    simulated_data_notice: str


class User(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_demo: bool


class Workspace(BaseModel):
    id: int
    name: str
    description: str
    created_at: str


class ProjectCreate(BaseModel):
    workspace_id: int = Field(gt=0)
    name: str = Field(min_length=2, max_length=120)
    key: str = Field(min_length=2, max_length=12, pattern=r"^[A-Z0-9]+$")
    description: str = Field(min_length=3, max_length=500)
    owner_id: int = Field(gt=0)
    status: ProjectStatus = "active"


class ProjectUpdate(ProjectCreate):
    pass


class Project(ProjectCreate):
    id: int
    workspace_name: str
    owner_name: str
    open_issues: int
    created_at: str
    updated_at: str


class IssueCreate(BaseModel):
    project_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=3, max_length=1200)
    issue_type: IssueType
    status: IssueStatus = "Backlog"
    priority: Priority = "Medium"
    assignee_id: int | None = Field(default=None, gt=0)
    labels: str = Field(default="", max_length=160)
    due_date: str | None = Field(default=None, max_length=20)


class IssueUpdate(IssueCreate):
    pass


class Issue(IssueCreate):
    id: int
    project_name: str
    project_key: str
    assignee_name: str | None
    comment_count: int
    created_at: str
    updated_at: str


class CommentCreate(BaseModel):
    body: str = Field(min_length=2, max_length=1000)
    author_id: int = Field(gt=0)


class Comment(BaseModel):
    id: int
    issue_id: int
    author_id: int
    author_name: str
    body: str
    created_at: str


class Activity(BaseModel):
    id: int
    actor_id: int
    actor_name: str
    action: str
    entity_type: str
    entity_id: int
    message: str
    created_at: str


class DashboardStats(BaseModel):
    active_projects: int
    open_issues: int
    issues_in_progress: int
    completed_issues: int
    high_priority_issues: int
    recent_activity: list[Activity]
    simulated_data_notice: str
