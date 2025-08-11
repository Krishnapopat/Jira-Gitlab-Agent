# gitlab_server.py
import os
import re
import requests
from fastmcp import FastMCP
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from dotenv import load_dotenv

mcp = FastMCP("gitlab-mcp")
load_dotenv()

GITLAB_BASE_URL = os.getenv("GITLAB_BASE_URL")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN")
GITLAB_PROJECT_ID = os.getenv("GITLAB_PROJECT_ID")

class GitLabUser(BaseModel):
    id: int
    username: str
    name: str

class ApprovalInfo(BaseModel):
    user: GitLabUser

class MergeRequest(BaseModel):
    id: int
    iid: int
    project_id: int
    title: str
    description: Optional[str] = None
    state: str
    author: GitLabUser
    source_branch: str
    web_url: str
    merge_status: str

class MergeRequestApprovals(BaseModel):
    approved: bool
    approved_by: List[ApprovalInfo]

@mcp.tool()
async def fetch_merge_requests(state: str = "opened") -> Dict[str, Any]:
    """Fetches merge requests from GitLab."""
    try:
        url = f"{GITLAB_BASE_URL}/api/v4/projects/{GITLAB_PROJECT_ID}/merge_requests"
        headers = {"Authorization": f"Bearer {GITLAB_TOKEN}", "Content-Type": "application/json"}
        response = requests.get(url, headers=headers, params={'state': state, 'per_page': 100})
        response.raise_for_status()
        
        merge_requests = [MergeRequest.model_validate(mr).model_dump() for mr in response.json()]
        return {"status": "success", "merge_requests": merge_requests}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to fetch merge requests: {str(e)}"}

@mcp.tool()
async def get_merge_request_approvals(mr_iid: int) -> Dict[str, Any]:
    """Gets the approval status for a specific merge request."""
    try:
        url = f"{GITLAB_BASE_URL}/api/v4/projects/{GITLAB_PROJECT_ID}/merge_requests/{mr_iid}/approvals"
        headers = {"Authorization": f"Bearer {GITLAB_TOKEN}", "Content-Type": "application/json"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        approvals = MergeRequestApprovals.model_validate(response.json())
        return {"status": "success", "approvals": approvals.model_dump()}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to get approvals: {str(e)}"}

@mcp.tool()
async def get_merge_request_diff(mr_iid: int) -> Dict[str, Any]:
    """Gets the diff/changes for a specific merge request as a formatted string."""
    try:
        url = f"{GITLAB_BASE_URL}/api/v4/projects/{GITLAB_PROJECT_ID}/merge_requests/{mr_iid}/changes"
        headers = {"Authorization": f"Bearer {GITLAB_TOKEN}", "Content-Type": "application/json"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        changes = response.json()
        diff_text = "\n".join(f"File: {c.get('new_path', '')}\n---\n{c.get('diff', '')}" 
                             for c in changes.get('changes', []))
        return {"status": "success", "diff": diff_text}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to get diff: {str(e)}"}

@mcp.tool()
async def merge_request(mr_iid: int, commit_message: str) -> Dict[str, Any]:
    """Merges a specific merge request."""
    try:
        url = f"{GITLAB_BASE_URL}/api/v4/projects/{GITLAB_PROJECT_ID}/merge_requests/{mr_iid}/merge"
        headers = {"Authorization": f"Bearer {GITLAB_TOKEN}", "Content-Type": "application/json"}
        response = requests.put(url, headers=headers, json={"merge_commit_message": commit_message})
        response.raise_for_status()
        
        result = response.json()
        return {"status": "success", "merge_result": result}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to merge: {str(e)}"}

@mcp.tool()
async def extract_jira_ticket_from_branch(branch_name: str) -> Dict[str, Any]:
    """Extracts a Jira ticket ID (e.g., 'SUP-123') from a branch name."""
    match = re.search(r'(SUP-\d+)', branch_name.upper())
    ticket_id = match.group(1) if match else None
    return {"status": "success", "ticket_id": ticket_id}

@mcp.tool()
async def check_merge_status(mr_iid: int) -> Dict[str, Any]:
    """Checks if a merge request can be merged."""
    try:
        url = f"{GITLAB_BASE_URL}/api/v4/projects/{GITLAB_PROJECT_ID}/merge_requests/{mr_iid}"
        headers = {"Authorization": f"Bearer {GITLAB_TOKEN}", "Content-Type": "application/json"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        can_be_merged = data.get("merge_status") == "can_be_merged"
        return {"status": "success", "can_be_merged": can_be_merged, "merge_status": data.get("merge_status")}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to check merge status: {str(e)}", "can_be_merged": False}

if __name__ == "__main__":
    print("[MCP SERVER] Starting GitLab MCP Server...", flush=True)
    mcp.run()