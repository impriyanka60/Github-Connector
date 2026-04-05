import os
import httpx
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_API_URL = "https://api.github.com"


class GitHubService:
    def __init__(self):
        if not GITHUB_TOKEN:
            raise EnvironmentError("GITHUB_TOKEN is not set. Please configure your .env file.")
        self.headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json",
        }

    async def get_user_repositories(self):
        """Fetch all repositories for the authenticated user."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{GITHUB_API_URL}/user/repos",
                    headers=self.headers,
                    params={"per_page": 100, "sort": "updated"}
                )
                response.raise_for_status()
                return [
                    {
                        "id": r["id"],
                        "name": r["name"],
                        "full_name": r["full_name"],
                        "private": r["private"],
                        "url": r["html_url"],
                        "description": r["description"],
                        "stars": r["stargazers_count"],
                        "updated_at": r["updated_at"],
                    }
                    for r in response.json()
                ]
            except httpx.HTTPStatusError as exc:
                raise HTTPException(
                    status_code=exc.response.status_code,
                    detail=f"GitHub API error: {exc.response.text}"
                )
            except httpx.RequestError as exc:
                raise HTTPException(status_code=503, detail=f"Connection error: {str(exc)}")

    async def get_repo_issues(self, owner: str, repo: str):
        """List open issues for a specific repository."""
        async with httpx.AsyncClient() as client:
            try:
                url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/issues"
                response = await client.get(
                    url,
                    headers=self.headers,
                    params={"state": "open", "per_page": 50}
                )
                response.raise_for_status()
                return [
                    {
                        "id": i["id"],
                        "number": i["number"],
                        "title": i["title"],
                        "state": i["state"],
                        "url": i["html_url"],
                        "created_at": i["created_at"],
                        "user": i["user"]["login"],
                        "labels": [label["name"] for label in i.get("labels", [])],
                    }
                    for i in response.json()
                    if "pull_request" not in i  # Exclude PRs from issues list
                ]
            except httpx.HTTPStatusError as exc:
                raise HTTPException(
                    status_code=exc.response.status_code,
                    detail=f"GitHub API error: {exc.response.text}"
                )
            except httpx.RequestError as exc:
                raise HTTPException(status_code=503, detail=f"Connection error: {str(exc)}")

    async def create_repo_issue(self, owner: str, repo: str, title: str, body: str, labels: list[str]):
        """Create a new issue in a repository."""
        if not title.strip():
            raise HTTPException(status_code=422, detail="Issue title cannot be empty.")

        payload = {"title": title, "body": body, "labels": labels}

        async with httpx.AsyncClient() as client:
            try:
                url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/issues"
                response = await client.post(url, headers=self.headers, json=payload)
                response.raise_for_status()
                created = response.json()
                return {
                    "id": created["id"],
                    "number": created["number"],
                    "title": created["title"],
                    "url": created["html_url"],
                    "state": created["state"],
                    "created_at": created["created_at"],
                }
            except httpx.HTTPStatusError as exc:
                raise HTTPException(
                    status_code=exc.response.status_code,
                    detail=f"GitHub API error: {exc.response.text}"
                )
            except httpx.RequestError as exc:
                raise HTTPException(status_code=503, detail=f"Connection error: {str(exc)}")

    async def get_repo_commits(self, owner: str, repo: str):
        """Fetch recent commits from a repository."""
        async with httpx.AsyncClient() as client:
            try:
                url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/commits"
                response = await client.get(
                    url,
                    headers=self.headers,
                    params={"per_page": 30}
                )
                response.raise_for_status()
                return [
                    {
                        "sha": c["sha"][:7],
                        "message": c["commit"]["message"].split("\n")[0],
                        "author": c["commit"]["author"]["name"],
                        "date": c["commit"]["author"]["date"],
                        "url": c["html_url"],
                    }
                    for c in response.json()
                ]
            except httpx.HTTPStatusError as exc:
                raise HTTPException(
                    status_code=exc.response.status_code,
                    detail=f"GitHub API error: {exc.response.text}"
                )
            except httpx.RequestError as exc:
                raise HTTPException(status_code=503, detail=f"Connection error: {str(exc)}")