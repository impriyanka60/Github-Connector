# GitHub Cloud Connector

A lightweight REST API built with **FastAPI** that connects to GitHub and exposes meaningful actions — list repositories, manage issues, and browse commits — all authenticated via a Personal Access Token.

---

## Tech Stack

- **Python 3.11+**
- **FastAPI** — REST API framework
- **httpx** — Async HTTP client for GitHub API calls
- **python-dotenv** — Secure environment variable management
- **Uvicorn** — ASGI server

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/github-connector.git
cd github-connector
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your GitHub token

Copy the example env file and fill in your token:

```bash
cp .env.example .env
```

Edit `.env`:

```
GITHUB_TOKEN=ghp_your_personal_access_token
```

> **How to generate a token:** Go to GitHub → Settings → Developer Settings → Personal Access Tokens → Generate New Token.  
> Required scopes: `repo`, `read:user`

---

## Running the Project

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

Interactive API docs (Swagger UI): `http://localhost:8000/docs`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/repos` | List all repos for the authenticated user |
| `GET` | `/repos/{owner}/{repo}/issues` | List open issues for a repository |
| `POST` | `/repos/{owner}/{repo}/issues` | Create a new issue in a repository |
| `GET` | `/repos/{owner}/{repo}/commits` | Fetch recent commits from a repository |

---

### Example Requests

**List your repositories**
```bash
curl http://localhost:8000/repos
```

**List issues for a repo**
```bash
curl http://localhost:8000/repos/octocat/Hello-World/issues
```

**Create an issue**
```bash
curl -X POST http://localhost:8000/repos/your-username/your-repo/issues \
  -H "Content-Type: application/json" \
  -d '{"title": "Bug: login page crash", "body": "Steps to reproduce...", "labels": ["bug"]}'
```

**Fetch commits**
```bash
curl http://localhost:8000/repos/your-username/your-repo/commits
```

---

## Project Structure

```
github-connector/
├── main.py           # FastAPI app and route definitions
├── gh_service.py     # GitHub API integration logic
├── requirements.txt  # Python dependencies
├── .env.example      # Environment variable template
└── README.md
```

---

## Design Decisions

- **Separation of concerns:** Route handlers in `main.py` stay thin; all GitHub API logic lives in `GitHubService`.
- **Async throughout:** Uses `httpx.AsyncClient` so the server never blocks on I/O.
- **Structured responses:** Raw GitHub responses are trimmed to return only the fields that matter.
- **Fail-fast on missing token:** The service raises a clear `EnvironmentError` at startup rather than failing silently at request time.
- **HTTP error handling:** Distinguishes between GitHub API errors (4xx/5xx) and network-level connection failures.