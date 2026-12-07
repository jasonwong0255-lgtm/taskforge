export type IssueType = "Task" | "Bug" | "Feature" | "Improvement";
export type IssueStatus = "Backlog" | "To Do" | "In Progress" | "Review" | "Done";
export type Priority = "Low" | "Medium" | "High" | "Critical";
export type ProjectStatus = "active" | "archived";

export interface DemoUser {
  id: number;
  name: string;
  email: string;
  role?: string;
  is_demo?: boolean;
}

export interface Workspace {
  id: number;
  name: string;
  description: string;
  created_at: string;
}

export interface Project {
  id: number;
  workspace_id: number;
  workspace_name: string;
  name: string;
  key: string;
  description: string;
  status: ProjectStatus;
  owner_id: number;
  owner_name: string;
  open_issues: number;
  created_at: string;
  updated_at: string;
}

export interface Issue {
  id: number;
  project_id: number;
  project_name: string;
  project_key: string;
  title: string;
  description: string;
  issue_type: IssueType;
  status: IssueStatus;
  priority: Priority;
  assignee_id: number | null;
  assignee_name: string | null;
  labels: string;
  due_date: string | null;
  comment_count: number;
  created_at: string;
  updated_at: string;
}

export interface Comment {
  id: number;
  issue_id: number;
  author_id: number;
  author_name: string;
  body: string;
  created_at: string;
}

export interface Activity {
  id: number;
  actor_id: number;
  actor_name: string;
  action: string;
  entity_type: string;
  entity_id: number;
  message: string;
  created_at: string;
}

export interface DashboardStats {
  active_projects: number;
  open_issues: number;
  issues_in_progress: number;
  completed_issues: number;
  high_priority_issues: number;
  recent_activity: Activity[];
  simulated_data_notice: string;
}

export interface Filters {
  search: string;
  project_id: string;
  status: string;
  priority: string;
  assignee_id: string;
  issue_type: string;
}
