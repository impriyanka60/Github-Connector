from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from gh_service import GitHubService

app = FastAPI(
    title="GitHub Cloud Connector",
    description="A cloud connector to interact with GitHub APIs.",
    version="1.0.0"
)

github_service = GitHubService()


class IssueRequest(BaseModel):
    title: str
    body: str = ""
    labels: list[str] = []


@app.get("/")
async def root():
    return {"message": "GitHub Cloud Connector is running"}


@app.get("/repos")
async def list_repositories():
    """Fetch all repositories for the authenticated GitHub user."""
    return await github_service.get_user_repositories()


@app.get("/repos/{owner}/{repo}/issues")
async def list_issues(owner: str, repo: str):
    """List all open issues for a given repository."""
    return await github_service.get_repo_issues(owner, repo)


@app.post("/repos/{owner}/{repo}/issues")
async def create_issue(owner: str, repo: str, issue: IssueRequest):
    """Create a new issue in a given repository."""
    return await github_service.create_repo_issue(owner, repo, issue.title, issue.body, issue.labels)


@app.get("/repos/{owner}/{repo}/commits")
async def list_commits(owner: str, repo: str):
    """Fetch recent commits from a given repository."""
    return await github_service.get_repo_commits(owner, repo)