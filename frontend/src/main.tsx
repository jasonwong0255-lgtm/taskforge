import React, { FormEvent, useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  API_BASE_URL,
  addComment,
  deleteIssue,
  deleteProject,
  loadActivity,
  loadComments,
  loadDashboard,
  loadIssues,
  loadProjects,
  loadUsers,
  loadWorkspaces,
  login,
  removeComment,
  resetDemoData,
  saveIssue,
  saveProject
} from "./api";
import "./styles.css";
import type { Activity, Comment, DashboardStats, DemoUser, Filters, Issue, IssueStatus, IssueType, Priority, Project, Workspace } from "./types";
import { issueStatusCounts, splitLabels, statuses } from "./utils";

const issueTypes: IssueType[] = ["Task", "Bug", "Feature", "Improvement"];
const priorities: Priority[] = ["Low", "Medium", "High", "Critical"];

const emptyFilters: Filters = {
  search: "",
  project_id: "",
  status: "",
  priority: "",
  assignee_id: "",
  issue_type: ""
};

function App() {
  const [session, setSession] = useState(() => {
    const stored = localStorage.getItem("taskforge-session");
    return stored ? JSON.parse(stored) as { token: string; user: DemoUser } : null;
  });
  const [email, setEmail] = useState("demo@taskforge.dev");
  const [password, setPassword] = useState("demo1234");
  const [loginError, setLoginError] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);

  if (!session) {
    async function handleLogin(event: FormEvent) {
      event.preventDefault();
      setLoginError("");
      setLoginLoading(true);
      try {
        const nextSession = await login(email, password);
        localStorage.setItem("taskforge-session", JSON.stringify(nextSession));
        setSession(nextSession);
      } catch (error) {
        setLoginError(error instanceof Error ? error.message : "Unable to log in.");
      } finally {
        setLoginLoading(false);
      }
    }

    return (
      <main className="login-shell">
        <section className="login-panel" aria-labelledby="login-title">
          <p className="eyebrow">Simulated portfolio application</p>
          <h1 id="login-title">TaskForge</h1>
          <p>Project and issue tracking for small software teams, backed by a real FastAPI REST service.</p>
          <form onSubmit={handleLogin} className="form-grid">
            <label>
              Email
              <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" autoComplete="email" required />
            </label>
            <label>
              Password
              <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" autoComplete="current-password" required />
            </label>
            {loginError && <p className="error" role="alert">{loginError}</p>}
            <button className="primary" disabled={loginLoading}>{loginLoading ? "Signing in..." : "Sign in to demo workspace"}</button>
          </form>
          <div className="credentials">
            <span>Demo credentials</span>
            <code>demo@taskforge.dev</code>
            <code>demo1234</code>
          </div>
        </section>
      </main>
    );
  }

  return <DashboardApp session={session} onLogout={() => {
    localStorage.removeItem("taskforge-session");
    setSession(null);
  }} />;
}

function DashboardApp({ session, onLogout }: { session: { token: string; user: DemoUser }; onLogout: () => void }) {
  const [view, setView] = useState<"dashboard" | "projects" | "issues" | "activity">("dashboard");
  const [dashboard, setDashboard] = useState<DashboardStats | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [users, setUsers] = useState<DemoUser[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [activity, setActivity] = useState<Activity[]>([]);
  const [comments, setComments] = useState<Comment[]>([]);
  const [selectedIssue, setSelectedIssue] = useState<Issue | null>(null);
  const [editingProject, setEditingProject] = useState<Project | null>(null);
  const [editingIssue, setEditingIssue] = useState<Issue | null>(null);
  const [filters, setFilters] = useState<Filters>(emptyFilters);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [commentBody, setCommentBody] = useState("");

  async function refresh() {
    setLoading(true);
    setError("");
    try {
      const [dashboardData, workspaceData, userData, projectData, issueData, activityData] = await Promise.all([
        loadDashboard(session.token),
        loadWorkspaces(session.token),
        loadUsers(session.token),
        loadProjects(session.token),
        loadIssues(session.token, filters),
        loadActivity(session.token)
      ]);
      setDashboard(dashboardData);
      setWorkspaces(workspaceData);
      setUsers(userData);
      setProjects(projectData);
      setIssues(issueData);
      setActivity(activityData);
    } catch (refreshError) {
      setError(refreshError instanceof Error ? refreshError.message : "Unable to load TaskForge data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, [session.token, filters]);

  useEffect(() => {
    async function fetchComments() {
      if (!selectedIssue) {
        setComments([]);
        return;
      }
      try {
        setComments(await loadComments(session.token, selectedIssue.id));
      } catch (commentError) {
        setError(commentError instanceof Error ? commentError.message : "Unable to load comments.");
      }
    }
    fetchComments();
  }, [selectedIssue, session.token]);

  const statusCounts = useMemo(() => issueStatusCounts(issues), [issues]);

  async function handleProjectSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const payload = {
      workspace_id: Number(form.get("workspace_id")),
      name: String(form.get("name")),
      key: String(form.get("key")).toUpperCase(),
      description: String(form.get("description")),
      status: String(form.get("status")) as Project["status"],
      owner_id: Number(form.get("owner_id"))
    };
    await saveProject(session.token, payload, editingProject?.id);
    setEditingProject(null);
    await refresh();
  }

  async function handleIssueSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const assignee = String(form.get("assignee_id"));
    const payload = {
      project_id: Number(form.get("project_id")),
      title: String(form.get("title")),
      description: String(form.get("description")),
      issue_type: String(form.get("issue_type")) as IssueType,
      status: String(form.get("status")) as IssueStatus,
      priority: String(form.get("priority")) as Priority,
      assignee_id: assignee ? Number(assignee) : null,
      labels: String(form.get("labels")),
      due_date: String(form.get("due_date")) || null
    };
    const saved = await saveIssue(session.token, payload, editingIssue?.id);
    setEditingIssue(null);
    setSelectedIssue(saved);
    await refresh();
  }

  async function handleAddComment(event: FormEvent) {
    event.preventDefault();
    if (!selectedIssue || !commentBody.trim()) {
      return;
    }
    await addComment(session.token, selectedIssue.id, Number(session.user.id), commentBody.trim());
    setCommentBody("");
    setComments(await loadComments(session.token, selectedIssue.id));
    await refresh();
  }

  async function handleReset() {
    if (!window.confirm("Restore the original simulated TaskForge demo dataset? Current demo edits will be removed.")) {
      return;
    }
    await resetDemoData(session.token);
    setSelectedIssue(null);
    setEditingIssue(null);
    setEditingProject(null);
    setFilters(emptyFilters);
    await refresh();
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">TF</span>
          <div>
            <strong>TaskForge</strong>
            <small>Demo team workspace</small>
          </div>
        </div>
        <nav aria-label="Primary navigation">
          {(["dashboard", "projects", "issues", "activity"] as const).map((item) => (
            <button key={item} className={view === item ? "active" : ""} onClick={() => setView(item)}>
              {item[0].toUpperCase() + item.slice(1)}
            </button>
          ))}
        </nav>
        <button className="ghost" onClick={handleReset}>Reset demo data</button>
        <button className="ghost" onClick={onLogout}>Sign out</button>
        <p className="notice">Portfolio application using simulated demonstration data.</p>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">REST API connected at {API_BASE_URL}</p>
            <h1>{view === "dashboard" ? "Engineering dashboard" : view[0].toUpperCase() + view.slice(1)}</h1>
          </div>
          <div className="user-chip" aria-label="Signed in user">
            <span>{session.user.name}</span>
            <small>Demo session</small>
          </div>
        </header>

        {error && <p className="error" role="alert">{error}</p>}
        {loading && <div className="loading">Loading live demo data...</div>}

        {!loading && view === "dashboard" && dashboard && (
          <DashboardView dashboard={dashboard} projects={projects} issues={issues} statusCounts={statusCounts} />
        )}

        {!loading && view === "projects" && (
          <ProjectsView
            projects={projects}
            workspaces={workspaces}
            users={users}
            editingProject={editingProject}
            setEditingProject={setEditingProject}
            onSubmit={handleProjectSubmit}
            onDelete={async (project) => {
              if (window.confirm(`Delete ${project.name}? This also removes its demo issues.`)) {
                await deleteProject(session.token, project.id);
                await refresh();
              }
            }}
          />
        )}

        {!loading && view === "issues" && (
          <IssuesView
            issues={issues}
            projects={projects}
            users={users}
            filters={filters}
            setFilters={setFilters}
            editingIssue={editingIssue}
            setEditingIssue={setEditingIssue}
            selectedIssue={selectedIssue}
            setSelectedIssue={setSelectedIssue}
            comments={comments}
            commentBody={commentBody}
            setCommentBody={setCommentBody}
            onIssueSubmit={handleIssueSubmit}
            onAddComment={handleAddComment}
            onDeleteIssue={async (issue) => {
              if (window.confirm(`Delete issue "${issue.title}"?`)) {
                await deleteIssue(session.token, issue.id);
                setSelectedIssue(null);
                await refresh();
              }
            }}
            onRemoveComment={async (comment) => {
              if (selectedIssue && window.confirm("Delete this demonstration comment?")) {
                await removeComment(session.token, selectedIssue.id, comment.id);
                setComments(await loadComments(session.token, selectedIssue.id));
              }
            }}
          />
        )}

        {!loading && view === "activity" && (
          <ActivityTimeline activity={activity} />
        )}
      </main>
    </div>
  );
}

function DashboardView({ dashboard, projects, issues, statusCounts }: { dashboard: DashboardStats; projects: Project[]; issues: Issue[]; statusCounts: Record<IssueStatus, number> }) {
  const critical = issues.filter((issue) => issue.priority === "Critical");
  return (
    <section className="stack">
      <div className="metric-grid">
        <Metric label="Active projects" value={dashboard.active_projects} />
        <Metric label="Open issues" value={dashboard.open_issues} />
        <Metric label="In progress" value={dashboard.issues_in_progress} />
        <Metric label="Completed" value={dashboard.completed_issues} />
        <Metric label="High priority" value={dashboard.high_priority_issues} tone="warning" />
      </div>
      <div className="two-column">
        <section className="panel">
          <h2>Issue flow</h2>
          <div className="board">
            {statuses.map((status) => (
              <div className="board-column" key={status}>
                <strong>{status}</strong>
                <span>{statusCounts[status]} issues</span>
              </div>
            ))}
          </div>
        </section>
        <section className="panel">
          <h2>Project health</h2>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Project</th><th>Owner</th><th>Open</th><th>Status</th></tr></thead>
              <tbody>{projects.map((project) => (
                <tr key={project.id}>
                  <td><strong>{project.name}</strong><small>{project.key}</small></td>
                  <td>{project.owner_name}</td>
                  <td>{project.open_issues}</td>
                  <td><Badge value={project.status} /></td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        </section>
      </div>
      <div className="two-column">
        <ActivityTimeline activity={dashboard.recent_activity} compact />
        <section className="panel">
          <h2>Critical attention</h2>
          {critical.length === 0 ? <EmptyState text="No critical issues in the current filtered dataset." /> : critical.map((issue) => <IssueRow key={issue.id} issue={issue} />)}
        </section>
      </div>
    </section>
  );
}

function ProjectsView(props: {
  projects: Project[];
  workspaces: Workspace[];
  users: DemoUser[];
  editingProject: Project | null;
  setEditingProject: (project: Project | null) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onDelete: (project: Project) => void;
}) {
  const project = props.editingProject;
  return (
    <section className="two-column align-start">
      <div className="panel">
        <h2>{project ? "Edit project" : "Create project"}</h2>
        <form className="form-grid" onSubmit={props.onSubmit}>
          <label>Workspace<select name="workspace_id" defaultValue={project?.workspace_id ?? 1}>{props.workspaces.map((workspace) => <option key={workspace.id} value={workspace.id}>{workspace.name}</option>)}</select></label>
          <label>Name<input name="name" defaultValue={project?.name ?? ""} required minLength={2} /></label>
          <label>Key<input name="key" defaultValue={project?.key ?? ""} required pattern="[A-Z0-9]{2,12}" /></label>
          <label>Owner<select name="owner_id" defaultValue={project?.owner_id ?? 1}>{props.users.map((user) => <option key={user.id} value={user.id}>{user.name}</option>)}</select></label>
          <label>Status<select name="status" defaultValue={project?.status ?? "active"}><option value="active">Active</option><option value="archived">Archived</option></select></label>
          <label className="full">Description<textarea name="description" defaultValue={project?.description ?? ""} required minLength={3} /></label>
          <div className="button-row">
            <button className="primary">{project ? "Save project" : "Create project"}</button>
            {project && <button type="button" className="ghost" onClick={() => props.setEditingProject(null)}>Cancel</button>}
          </div>
        </form>
      </div>
      <div className="panel">
        <h2>Projects</h2>
        {props.projects.length === 0 ? <EmptyState text="No projects found. Create one to start planning." /> : props.projects.map((item) => (
          <article className="project-card" key={item.id}>
            <div>
              <p className="eyebrow">{item.workspace_name}</p>
              <h3>{item.name}</h3>
              <p>{item.description}</p>
              <div className="meta-row"><Badge value={item.key} /><span>{item.owner_name}</span><span>{item.open_issues} open issues</span></div>
            </div>
            <div className="button-row">
              <button className="secondary" onClick={() => props.setEditingProject(item)}>Edit</button>
              <button className="danger" onClick={() => props.onDelete(item)}>Delete</button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function IssuesView(props: {
  issues: Issue[];
  projects: Project[];
  users: DemoUser[];
  filters: Filters;
  setFilters: (filters: Filters) => void;
  editingIssue: Issue | null;
  setEditingIssue: (issue: Issue | null) => void;
  selectedIssue: Issue | null;
  setSelectedIssue: (issue: Issue | null) => void;
  comments: Comment[];
  commentBody: string;
  setCommentBody: (body: string) => void;
  onIssueSubmit: (event: FormEvent<HTMLFormElement>) => void;
  onAddComment: (event: FormEvent) => void;
  onDeleteIssue: (issue: Issue) => void;
  onRemoveComment: (comment: Comment) => void;
}) {
  const issue = props.editingIssue;
  return (
    <section className="stack">
      <div className="panel">
        <h2>Search and filters</h2>
        <div className="filters">
          <input aria-label="Search issues" placeholder="Search title, description, labels" value={props.filters.search} onChange={(event) => props.setFilters({ ...props.filters, search: event.target.value })} />
          <FilterSelect label="Project" value={props.filters.project_id} onChange={(value) => props.setFilters({ ...props.filters, project_id: value })} options={props.projects.map((project) => [String(project.id), project.name])} />
          <FilterSelect label="Status" value={props.filters.status} onChange={(value) => props.setFilters({ ...props.filters, status: value })} options={statuses.map((status) => [status, status])} />
          <FilterSelect label="Priority" value={props.filters.priority} onChange={(value) => props.setFilters({ ...props.filters, priority: value })} options={priorities.map((priority) => [priority, priority])} />
          <FilterSelect label="Assignee" value={props.filters.assignee_id} onChange={(value) => props.setFilters({ ...props.filters, assignee_id: value })} options={props.users.map((user) => [String(user.id), user.name])} />
          <FilterSelect label="Type" value={props.filters.issue_type} onChange={(value) => props.setFilters({ ...props.filters, issue_type: value })} options={issueTypes.map((type) => [type, type])} />
          <button className="ghost" onClick={() => props.setFilters(emptyFilters)}>Clear</button>
        </div>
      </div>
      <div className="issue-layout">
        <section className="panel">
          <h2>{issue ? "Edit issue" : "Create issue"}</h2>
          <form className="form-grid" onSubmit={props.onIssueSubmit}>
            <label>Project<select name="project_id" defaultValue={issue?.project_id ?? props.projects[0]?.id}>{props.projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label>
            <label>Type<select name="issue_type" defaultValue={issue?.issue_type ?? "Task"}>{issueTypes.map((type) => <option key={type}>{type}</option>)}</select></label>
            <label>Status<select name="status" defaultValue={issue?.status ?? "Backlog"}>{statuses.map((status) => <option key={status}>{status}</option>)}</select></label>
            <label>Priority<select name="priority" defaultValue={issue?.priority ?? "Medium"}>{priorities.map((priority) => <option key={priority}>{priority}</option>)}</select></label>
            <label>Assignee<select name="assignee_id" defaultValue={issue?.assignee_id ?? ""}><option value="">Unassigned</option>{props.users.map((user) => <option key={user.id} value={user.id}>{user.name}</option>)}</select></label>
            <label>Due date<input type="date" name="due_date" defaultValue={issue?.due_date ?? ""} /></label>
            <label className="full">Title<input name="title" defaultValue={issue?.title ?? ""} required minLength={3} /></label>
            <label className="full">Description<textarea name="description" defaultValue={issue?.description ?? ""} required minLength={3} /></label>
            <label className="full">Labels<input name="labels" defaultValue={issue?.labels ?? ""} placeholder="api, frontend, validation" /></label>
            <div className="button-row">
              <button className="primary">{issue ? "Save issue" : "Create issue"}</button>
              {issue && <button type="button" className="ghost" onClick={() => props.setEditingIssue(null)}>Cancel</button>}
            </div>
          </form>
        </section>
        <section className="panel">
          <h2>Issue queue</h2>
          {props.issues.length === 0 ? <EmptyState text="No issues match the current filters." /> : props.issues.map((item) => (
            <article className={`issue-card ${props.selectedIssue?.id === item.id ? "selected" : ""}`} key={item.id} tabIndex={0} onClick={() => props.setSelectedIssue(item)} onKeyDown={(event) => event.key === "Enter" && props.setSelectedIssue(item)}>
              <IssueRow issue={item} />
              <div className="button-row">
                <button className="secondary" onClick={(event) => { event.stopPropagation(); props.setEditingIssue(item); }}>Edit</button>
                <button className="danger" onClick={(event) => { event.stopPropagation(); props.onDeleteIssue(item); }}>Delete</button>
              </div>
            </article>
          ))}
        </section>
        <IssueDetails issue={props.selectedIssue} comments={props.comments} commentBody={props.commentBody} setCommentBody={props.setCommentBody} onAddComment={props.onAddComment} onRemoveComment={props.onRemoveComment} />
      </div>
    </section>
  );
}

function IssueDetails({ issue, comments, commentBody, setCommentBody, onAddComment, onRemoveComment }: {
  issue: Issue | null;
  comments: Comment[];
  commentBody: string;
  setCommentBody: (body: string) => void;
  onAddComment: (event: FormEvent) => void;
  onRemoveComment: (comment: Comment) => void;
}) {
  if (!issue) {
    return <section className="panel"><h2>Issue details</h2><EmptyState text="Select an issue to inspect comments, labels, due dates and activity context." /></section>;
  }
  return (
    <section className="panel">
      <p className="eyebrow">{issue.project_key}-{issue.id}</p>
      <h2>{issue.title}</h2>
      <p>{issue.description}</p>
      <div className="meta-row">
        <Badge value={issue.issue_type} />
        <Badge value={issue.status} />
        <Badge value={issue.priority} />
        <span>{issue.assignee_name ?? "Unassigned"}</span>
        <span>{issue.due_date ?? "No due date"}</span>
      </div>
      <div className="label-row">{splitLabels(issue.labels).map((label) => <span key={label}>{label}</span>)}</div>
      <h3>Comments</h3>
      <form className="comment-form" onSubmit={onAddComment}>
        <textarea value={commentBody} onChange={(event) => setCommentBody(event.target.value)} placeholder="Add a demonstration comment" />
        <button className="primary">Add comment</button>
      </form>
      <div className="comment-list">
        {comments.length === 0 ? <EmptyState text="No comments yet." /> : comments.map((comment) => (
          <article className="comment" key={comment.id}>
            <div><strong>{comment.author_name}</strong><time>{formatDate(comment.created_at)}</time></div>
            <p>{comment.body}</p>
            {comment.author_id === 1 && <button className="ghost small" onClick={() => onRemoveComment(comment)}>Delete</button>}
          </article>
        ))}
      </div>
    </section>
  );
}

function ActivityTimeline({ activity, compact = false }: { activity: Activity[]; compact?: boolean }) {
  return (
    <section className="panel">
      <h2>{compact ? "Recent activity" : "Activity history"}</h2>
      {activity.length === 0 ? <EmptyState text="No activity has been recorded yet." /> : (
        <ol className="timeline">
          {activity.map((item) => (
            <li key={item.id}>
              <span className="dot" />
              <div>
                <strong>{item.message}</strong>
                <small>{item.actor_name} - {formatDate(item.created_at)}</small>
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

function IssueRow({ issue }: { issue: Issue }) {
  return (
    <div className="issue-row">
      <div>
        <p className="eyebrow">{issue.project_key}-{issue.id} · {issue.issue_type}</p>
        <h3>{issue.title}</h3>
        <p>{issue.description}</p>
      </div>
      <div className="meta-row">
        <Badge value={issue.status} />
        <Badge value={issue.priority} />
        <span>{issue.assignee_name ?? "Unassigned"}</span>
        <span>{issue.comment_count} comments</span>
      </div>
    </div>
  );
}

function Metric({ label, value, tone = "" }: { label: string; value: number; tone?: string }) {
  return <article className={`metric ${tone}`}><span>{label}</span><strong>{value}</strong></article>;
}

function Badge({ value }: { value: string }) {
  return <span className={`badge ${value.toLowerCase().replace(/\s+/g, "-")}`}>{value}</span>;
}

function EmptyState({ text }: { text: string }) {
  return <p className="empty">{text}</p>;
}

function FilterSelect({ label, value, onChange, options }: { label: string; value: string; onChange: (value: string) => void; options: string[][] }) {
  return (
    <label className="filter-label">
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map(([optionValue, optionLabel]) => <option key={optionValue} value={optionValue}>{optionLabel}</option>)}
      </select>
    </label>
  );
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }).format(new Date(value));
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
