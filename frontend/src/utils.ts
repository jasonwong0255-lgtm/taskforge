import type { Issue, IssueStatus } from "./types";

export const statuses: IssueStatus[] = ["Backlog", "To Do", "In Progress", "Review", "Done"];

export function issueStatusCounts(issues: Issue[]): Record<IssueStatus, number> {
  return statuses.reduce(
    (counts, status) => ({
      ...counts,
      [status]: issues.filter((issue) => issue.status === status).length
    }),
    {} as Record<IssueStatus, number>
  );
}

export function splitLabels(labels: string): string[] {
  return labels
    .split(",")
    .map((label) => label.trim())
    .filter(Boolean);
}
