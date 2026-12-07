# TaskForge

TaskForge is a real full-stack project and issue-tracking application built for a developer portfolio. It helps small software teams manage workspaces, projects, tasks, bugs, features, priorities, assignees, comments, activity history, and filtered issue queues.

All seeded users, projects, issues, comments, and activities are simulated demonstration data. They are not real client records, real employees, or real production work.

## Screenshots

![TaskForge dashboard](assets/screenshots/dashboard.png)
![TaskForge issue list](assets/screenshots/issues.png)
![TaskForge issue details](assets/screenshots/issue-details.png)
![TaskForge mobile layout](assets/screenshots/mobile.png)

## Features

- Demo authentication checked by the backend with token-based session handling.
- Dashboard statistics calculated from SQLite records.
- Workspace and project views with create, edit, archive-status, and delete flows.
- Issue CRUD for tasks, bugs, features, and improvements.
- Search and filters by project, status, priority, assignee, and issue type.
- Status, priority, assignee, labels, and due-date management.
- Chronological comments with protected deletion for the signed-in demo user.
- Activity history for project creation, issue edits, status changes, assignee changes, comments, and demo resets.
- Protected demo reset endpoint and frontend confirmation control.
- Loading, empty, validation, error, and destructive-action confirmation states.
- Responsive dark admin interface with accessible focus styles and semantic HTML.

## Technology Stack

- Frontend: React, TypeScript, Vite, responsive CSS, Fetch API
- Backend: Python, FastAPI, Pydantic validation, REST API
- Database: SQLite for local development
- Testing: Pytest, Vitest, TypeScript production build

## Architecture

The frontend is a Vite React single-page application. It stores only the demo token in browser local storage and calls the FastAPI REST API through a small typed API client.

The backend initializes a local SQLite database, seeds demonstration records, validates request payloads with Pydantic, checks bearer-token authentication on protected routes, and records meaningful activity entries for user actions.

## Repository Structure

```text
taskforge/
|-- frontend/
|-- backend/
|-- assets/
|   |-- screenshots/
|   `-- capture_screenshots.py
|-- README.md
|-- .env.example
|-- .gitignore
|-- requirements.txt
`-- LICENSE
```

## Demo Credentials

```text
Email: demo@taskforge.dev
Password: demo1234
```

## Local Installation

Install backend dependencies from the repository root:

```bash
python -m pip install -r requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

## Backend Launch

From the repository root:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Default API URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Frontend Launch

In a second terminal:

```bash
cd frontend
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

If your backend runs on another port, create `frontend/.env`:

```text
VITE_API_BASE_URL=http://127.0.0.1:8001
```

## Test Commands

Backend:

```bash
python -m pytest
```

Frontend:

```bash
cd frontend
npm run test
npm run build
```

## Development Evidence

- Real source code for frontend, backend, database setup, seed data, API routes, and tests.
- Automated backend test suite covering health, login, invalid login, project creation, issue creation, issue update, issue deletion, filtering, comments, and demo reset.
- Frontend production build completed with TypeScript and Vite.
- FastAPI documentation available locally at `/docs`.
- Working CRUD operations for projects, issues, comments, filters, and demo reset.
- Demonstration credentials included for local review.
- Screenshots captured from the running local application.

Verified locally:

```text
python -m pytest
8 passed

npm run test
2 passed

npm run build
completed successfully
```

## API Endpoints

- `GET /health`
- `POST /auth/login`
- `GET /dashboard`
- `GET /workspaces`
- `GET /projects`
- `POST /projects`
- `GET /projects/{id}`
- `PUT /projects/{id}`
- `DELETE /projects/{id}`
- `GET /issues`
- `POST /issues`
- `GET /issues/{id}`
- `PUT /issues/{id}`
- `DELETE /issues/{id}`
- `GET /issues/{id}/comments`
- `POST /issues/{id}/comments`
- `DELETE /issues/{id}/comments/{comment_id}`
- `GET /activity`
- `GET /users`
- `POST /admin/reset-demo-data`

## Deployment Notes

The app is ready for later deployment without paid services. A typical deployment path is:

- Backend: Render, Railway, Fly.io, or a Python-capable VPS.
- Database: SQLite for small demos, or PostgreSQL if the app grows.
- Frontend: Netlify, Vercel, Cloudflare Pages, or GitHub Pages with an API URL configured.

Do not commit real secrets. Use environment variables for deployment-specific values.

## Future Improvements

- Add role-based permissions beyond the demonstration token.
- Add drag-and-drop board transitions.
- Add pagination for larger issue lists.
- Add project-level reporting charts.
- Add real deployment configuration and CI workflow.
