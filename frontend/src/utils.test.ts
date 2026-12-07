import { describe, expect, it } from "vitest";
import { issueStatusCounts, splitLabels } from "./utils";
import type { Issue } from "./types";

const baseIssue: Issue = {
  id: 1,
  project_id: 1,
  project_name: "Demo",
  project_key: "DMO",
  title: "Demo issue",
  description: "Demo issue",
  issue_type: "Task",
  status: "Backlog",
  priority: "Medium",
  assignee_id: null,
  assignee_name: null,
  labels: "",
  due_date: null,
  comment_count: 0,
  created_at: "",
  updated_at: ""
};

describe("issue helpers", () => {
  it("counts issues by status", () => {
    const counts = issueStatusCounts([
      baseIssue,
      { ...baseIssue, id: 2, status: "Done" },
      { ...baseIssue, id: 3, status: "Done" }
    ]);
    expect(counts.Backlog).toBe(1);
    expect(counts.Done).toBe(2);
  });

  it("splits comma-separated labels", () => {
    expect(splitLabels("api, demo, validation")).toEqual(["api", "demo", "validation"]);
  });
});
