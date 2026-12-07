import type {
  Activity,
  Comment,
  DashboardStats,
  DemoUser,
  Filters,
  Issue,
  Project,
  Workspace
} from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export interface Session {
  token: string;
  user: DemoUser;
}

async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers
    }
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      message = body.detail ?? message;
    } catch {
      message = response.statusText || message;
    }
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export async function login(email: string, password: string): Promise<Session> {
  const body = await request<{ token: string; user: DemoUser }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password })
  });
  return { token: body.token, user: body.user };
}

export function loadDashboard(token: string) {
  return request<DashboardStats>("/dashboard", {}, token);
}

export function loadWorkspaces(token: string) {
  return request<Workspace[]>("/workspaces", {}, token);
}

export function loadUsers(token: string) {
  return request<DemoUser[]>("/users", {}, token);
}

export function loadProjects(token: string) {
  return request<Project[]>("/projects", {}, token);
}

export function saveProject(token: string, project: Partial<Project>, id?: number) {
  return request<Project>(id ? `/projects/${id}` : "/projects", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(project)
  }, token);
}

export function deleteProject(token: string, id: number) {
  return request<void>(`/projects/${id}`, { method: "DELETE" }, token);
}

export function loadIssues(token: string, filters: Filters) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value) {
      params.set(key, value);
    }
  });
  return request<Issue[]>(`/issues?${params.toString()}`, {}, token);
}

export function saveIssue(token: string, issue: Partial<Issue>, id?: number) {
  return request<Issue>(id ? `/issues/${id}` : "/issues", {
    method: id ? "PUT" : "POST",
    body: JSON.stringify(issue)
  }, token);
}

export function deleteIssue(token: string, id: number) {
  return request<void>(`/issues/${id}`, { method: "DELETE" }, token);
}

export function loadComments(token: string, issueId: number) {
  return request<Comment[]>(`/issues/${issueId}/comments`, {}, token);
}

export function addComment(token: string, issueId: number, authorId: number, body: string) {
  return request<Comment>(`/issues/${issueId}/comments`, {
    method: "POST",
    body: JSON.stringify({ author_id: authorId, body })
  }, token);
}

export function removeComment(token: string, issueId: number, commentId: number) {
  return request<void>(`/issues/${issueId}/comments/${commentId}`, { method: "DELETE" }, token);
}

export function loadActivity(token: string) {
  return request<Activity[]>("/activity", {}, token);
}

export function resetDemoData(token: string) {
  return request<{ status: string; message: string }>("/admin/reset-demo-data", { method: "POST" }, token);
}

export { API_BASE_URL };
