# jira_server.py
import os
import requests
from fastmcp import FastMCP
from typing import Dict, Any
from dotenv import load_dotenv

mcp = FastMCP("jira-mcp")
load_dotenv()

JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

@mcp.tool()
async def add_comment(ticket_key: str, comment: str) -> Dict[str, Any]:
    """Adds a comment to a Jira ticket."""
    try:
        url = f"{JIRA_BASE_URL}/rest/api/3/issue/{ticket_key}/comment"
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
        auth = (JIRA_EMAIL, JIRA_API_TOKEN)
        
        data = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "text": comment,
                                "type": "text"
                            }
                        ]
                    }
                ]
            }
        }
        
        response = requests.post(url, auth=auth, headers=headers, json=data)
        response.raise_for_status()
        
        return {"status": "success", "message": f"Comment added to {ticket_key}"}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to add comment: {str(e)}"}

@mcp.tool()
async def update_ticket_status(ticket_key: str, new_status: str) -> Dict[str, Any]:
    """Updates the status of a Jira ticket (e.g., 'To Do', 'Done')."""
    try:
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
        auth = (JIRA_EMAIL, JIRA_API_TOKEN)
        
        # Get available transitions
        trans_url = f"{JIRA_BASE_URL}/rest/api/3/issue/{ticket_key}/transitions"
        trans_res = requests.get(trans_url, auth=auth, headers=headers)
        trans_res.raise_for_status()
        
        transitions = trans_res.json()['transitions']
        target = next((t for t in transitions if t['to']['name'].lower() == new_status.lower()), None)
        
        if not target:
            available_statuses = [t['to']['name'] for t in transitions]
            return {
                "status": "error", 
                "message": f"Status '{new_status}' not available for {ticket_key}",
                "available_statuses": available_statuses
            }
        
        # Update the status
        data = {"transition": {"id": target['id']}}
        response = requests.post(trans_url, auth=auth, headers=headers, json=data)
        response.raise_for_status()
        
        return {"status": "success", "message": f"Status updated to '{new_status}' for {ticket_key}"}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to update status: {str(e)}"}

@mcp.tool()
async def get_ticket_info(ticket_key: str) -> Dict[str, Any]:
    """Gets basic information about a Jira ticket."""
    try:
        url = f"{JIRA_BASE_URL}/rest/api/3/issue/{ticket_key}"
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json'}
        auth = (JIRA_EMAIL, JIRA_API_TOKEN)
        
        response = requests.get(url, auth=auth, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        ticket_info = {
            "key": data["key"],
            "summary": data["fields"]["summary"],
            "status": data["fields"]["status"]["name"],
            "assignee": data["fields"]["assignee"]["displayName"] if data["fields"]["assignee"] else None,
            "created": data["fields"]["created"],
            "updated": data["fields"]["updated"]
        }
        
        return {"status": "success", "ticket_info": ticket_info}
    except requests.RequestException as e:
        return {"status": "error", "message": f"Failed to get ticket info: {str(e)}"}

if __name__ == "__main__":
    print("[MCP SERVER] Starting Jira MCP Server...", flush=True)
    mcp.run()