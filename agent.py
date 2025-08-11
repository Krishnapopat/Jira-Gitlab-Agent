import os
import logging
from google.adk.agents import Agent
from dotenv import load_dotenv
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

load_dotenv()  

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# Suppress noisy loggers
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("google").setLevel(logging.WARNING)
logging.getLogger("google_genai").setLevel(logging.ERROR)
logging.getLogger("google_adk").setLevel(logging.ERROR)

logger = logging.getLogger(__name__)

# Create MCP Toolsets for each server
gitlab_mcp = MCPToolset(
    connection_params=StdioServerParameters(
        command="python",
        args=["mcp_Agent/Gitlab_server.py"]
    )
)

jira_mcp = MCPToolset(
    connection_params=StdioServerParameters(
        command="python", 
        args=["mcp_Agent/Jira_server.py"]  # Fixed: Added .py extension
    )
)

human_interaction_mcp = MCPToolset(
    connection_params=StdioServerParameters(
        command="python",
        args=["mcp_Agent/Human_server.py"]  # Fixed: Added .py extension
    )
)

# Create the root agent with all MCP toolsets
root_agent = Agent(
    name="gitlab_jira_agent",
    model="gemini-2.0-flash", 
    description="Agent that processes GitLab merge requests and updates Jira accordingly using MCP servers.",
    instruction="""
You are an agent that manages GitLab merge requests and Jira ticket integration through MCP servers.

Your workflow should be:

1. Use the GitLab MCP server to fetch open merge requests
2. For each merge request, check its mergeability status using the GitLab server
3. If it can be merged, use the Human Interaction MCP server to prompt for approval by showing the diff
4. If the human approves, merge the request using the GitLab server
5. After merging, extract the Jira ticket ID from the branch name using the GitLab server
6. If a Jira ticket ID is found, use the Jira MCP server to:
   - Add a comment to the Jira ticket with the merge details
   - Update the ticket status to 'Done'
7. If a merge request cannot be merged or is rejected by the human, skip it and log a message
8. Provide a final summary of all actions taken

You have access to three MCP servers:
- GitLab server: handles all GitLab operations (fetch MRs, check merge status, get diffs, merge, extract Jira tickets)
- Jira server: handles Jira operations (update status, add comments)  
- Human Interaction server: handles human approval requests

Always be thorough in your processing and provide clear status updates for each merge request.
""",
    tools=[gitlab_mcp, jira_mcp, human_interaction_mcp],
)