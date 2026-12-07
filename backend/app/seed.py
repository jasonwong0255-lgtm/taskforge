from .database import execute, fetch_one, get_connection


USERS = [
    ("Alex Morgan", "alex.morgan@taskforge.demo", "Demo Product Lead", 1),
    ("Nina Patel", "nina.patel@taskforge.demo", "Demo Frontend Engineer", 1),
    ("Daniel Kim", "daniel.kim@taskforge.demo", "Demo Backend Engineer", 1),
    ("Sofia Reyes", "sofia.reyes@taskforge.demo", "Demo QA Engineer", 1),
]

WORKSPACES = [
    ("TaskForge Demo Workspace", "Simulated workspace for portfolio demonstration data."),
    ("Internal Tools Lab", "Fictional internal tools workspace with seeded project activity."),
]

PROJECTS = [
    (1, "Release Command Center", "RCC", "Plan release tasks, bug triage, QA review, and deployment readiness.", "active", 1),
    (1, "Customer Portal Refresh", "CPR", "Improve project navigation, issue visibility, and user-facing workflows.", "active", 2),
    (2, "Automation Rules Engine", "ARE", "Create configurable automation rules for repetitive team workflows.", "active", 3),
]

ISSUES = [
    (1, "Create release readiness checklist", "Add a checklist for QA, docs, rollback and deployment sign-off.", "Task", "In Progress", "High", 1, "release,checklist", "2026-07-18"),
    (1, "Fix deployment status badge overflow", "Long environment names overflow in release table on tablet screens.", "Bug", "Review", "Medium", 4, "ui,responsive", "2026-07-15"),
    (1, "Add incident rollback notes", "Capture rollback owner and validation steps on release cards.", "Improvement", "To Do", "High", 3, "release,ops", "2026-07-21"),
    (1, "Persist selected release filters", "Remember release filters across refreshes for demo users.", "Feature", "Backlog", "Low", 2, "filters,frontend", None),
    (1, "Review production deploy checklist copy", "Make checklist labels clearer for non-engineering stakeholders.", "Task", "Done", "Medium", 1, "copy,release", "2026-07-12"),
    (1, "Critical hotfix visibility", "Highlight critical hotfix tickets at the top of release views.", "Bug", "In Progress", "Critical", 3, "hotfix,priority", "2026-07-13"),
    (1, "Deployment audit activity entry", "Record an activity event whenever deployment status changes.", "Feature", "To Do", "High", 3, "activity,audit", "2026-07-19"),
    (2, "Redesign portal project overview", "Create a compact overview for project health, open issues and ownership.", "Feature", "In Progress", "High", 2, "dashboard,projects", "2026-07-22"),
    (2, "Comment editor loses focus", "Comment editor resets focus after validation message appears.", "Bug", "To Do", "Medium", 2, "comments,ux", "2026-07-16"),
    (2, "Add customer feedback label", "Support a label for issues imported from customer feedback review.", "Improvement", "Backlog", "Low", 1, "labels,feedback", None),
    (2, "Mobile issue drawer layout", "Issue drawer fields stack too tightly on small screens.", "Bug", "Review", "High", 4, "mobile,accessibility", "2026-07-17"),
    (2, "Keyboard navigation for issue filters", "Ensure filters can be reached and changed with keyboard interaction.", "Task", "Done", "Medium", 4, "accessibility,filters", "2026-07-11"),
    (2, "Project archive confirmation", "Add a clear confirmation step before archiving projects.", "Task", "To Do", "Medium", 1, "project-settings", "2026-07-24"),
    (3, "Rule builder API contract", "Define request and response models for automation rule creation.", "Task", "In Progress", "High", 3, "api,automation", "2026-07-20"),
    (3, "Automation run history view", "Show recent automation runs with status, trigger and duration.", "Feature", "Backlog", "Medium", 2, "automation,history", None),
    (3, "Prevent circular automation rules", "Detect automation rules that trigger each other repeatedly.", "Bug", "To Do", "Critical", 3, "automation,validation", "2026-07-14"),
    (3, "Rule disabled state", "Support pausing automation rules without deleting configuration.", "Improvement", "Review", "Medium", 1, "automation,settings", "2026-07-23"),
    (3, "Webhook retry policy", "Add retry settings for failed webhook automation actions.", "Feature", "To Do", "High", 3, "webhooks,retries", "2026-07-26"),
    (3, "Audit log export", "Allow exporting automation activity to CSV for review.", "Task", "Backlog", "Low", 4, "audit,csv", None),
    (3, "Improve validation messages", "Show exact rule field that failed validation.", "Improvement", "Done", "Medium", 4, "validation,ux", "2026-07-10"),
    (2, "Portal empty state polish", "Improve empty states for projects with no open issues.", "Improvement", "Backlog", "Low", 2, "empty-state,ui", None),
    (1, "Release owner reassignment flow", "Allow quick reassignment of release owner from issue detail.", "Feature", "To Do", "Medium", 1, "assignment,release", "2026-07-25"),
]

COMMENTS = [
    (1, 1, "Demo note: QA checklist needs deployment smoke test coverage."),
    (1, 4, "Confirmed the current checklist covers rollback but not monitoring sign-off."),
    (2, 4, "Reproduced on 768px viewport with long staging environment names."),
    (6, 3, "Critical priority is correct; this should remain visible across all filtered views."),
    (8, 2, "Added first pass wireframe for the overview panel."),
    (11, 4, "Mobile layout passes on narrow viewport after latest spacing changes."),
    (14, 3, "API contract should keep rule conditions separate from actions."),
    (16, 3, "Need validation before enabling chained automation rules."),
    (20, 4, "Validation messages now point to the exact field in the form."),
]

ACTIVITIES = [
    (1, "project_created", "project", 1, "Created project Release Command Center."),
    (2, "project_created", "project", 2, "Created project Customer Portal Refresh."),
    (3, "project_created", "project", 3, "Created project Automation Rules Engine."),
    (1, "issue_created", "issue", 1, "Created issue Create release readiness checklist."),
    (3, "status_changed", "issue", 6, "Moved Critical hotfix visibility to In Progress."),
    (4, "comment_added", "issue", 11, "Added a comment to Mobile issue drawer layout."),
    (2, "issue_edited", "issue", 8, "Updated project overview requirements."),
    (3, "assignee_changed", "issue", 16, "Assigned circular rule validation to Daniel Kim."),
    (4, "status_changed", "issue", 20, "Moved Improve validation messages to Done."),
]


def seed_demo_data() -> None:
    if fetch_one("SELECT id FROM users LIMIT 1"):
        return

    for user in USERS:
        execute("INSERT INTO users (name, email, role, is_demo) VALUES (?, ?, ?, ?)", user)

    for workspace in WORKSPACES:
        execute("INSERT INTO workspaces (name, description) VALUES (?, ?)", workspace)

    for project in PROJECTS:
        execute(
            """
            INSERT INTO projects (workspace_id, name, key, description, status, owner_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            project,
        )

    for issue in ISSUES:
        execute(
            """
            INSERT INTO issues (
                project_id, title, description, issue_type, status, priority,
                assignee_id, labels, due_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            issue,
        )

    for comment in COMMENTS:
        execute("INSERT INTO comments (issue_id, author_id, body) VALUES (?, ?, ?)", comment)

    for activity in ACTIVITIES:
        execute(
            """
            INSERT INTO activities (actor_id, action, entity_type, entity_id, message)
            VALUES (?, ?, ?, ?, ?)
            """,
            activity,
        )


def reset_demo_data() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            DELETE FROM activities;
            DELETE FROM comments;
            DELETE FROM issues;
            DELETE FROM projects;
            DELETE FROM workspaces;
            DELETE FROM users;
            DELETE FROM sqlite_sequence WHERE name IN ('activities', 'comments', 'issues', 'projects', 'workspaces', 'users');
            """
        )
        connection.commit()
    seed_demo_data()
