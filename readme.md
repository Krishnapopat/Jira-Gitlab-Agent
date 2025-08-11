# GitLab-Jira MCP Integration

A modular system using Model Context Protocol (MCP) servers to automate GitLab merge request processing and Jira ticket management.

## 🏗️ Architecture

This project consists of three separate MCP servers:

- **GitLab MCP Server**: Handles GitLab API operations (merge requests, approvals, diffs)
- **Jira MCP Server**: Manages Jira ticket operations (comments, status updates)
- **Human MCP Server**: Provides human interaction capabilities (approvals, confirmations)

## 📋 Prerequisites

- Python 3.8+
- GitLab API access token
- Jira API token
- Google Cloud SDK (for ADK agent)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone https://gitlab.searce.com/ojas.mahajan/dataminr-usecase.git
cd dataminr-usecase
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
# GitLab Configuration
GITLAB_BASE_URL=https://gitlab.example.com
GITLAB_TOKEN=your_gitlab_personal_access_token
GITLAB_PROJECT_ID=12345

# Jira Configuration
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_jira_api_token

# Google API (for ADK agent)
GOOGLE_API_KEY=your_google_api_key
```

### 3. Run the ADK Web

Run the ADK command to open the ADK Web UI:

```bash
adk web
```

## 🔧 Configuration Details

### GitLab Setup

1. Generate a Personal Access Token in GitLab:
   - Go to GitLab → Settings → Access Tokens
   - Create token with `api`, `read_repository`, `write_repository` scopes
   - Copy the token to your `.env` file

2. Find your Project ID:
   - Go to your GitLab project
   - Project ID is shown in the project overview page

### Jira Setup

1. Generate API Token:
   - Go to https://id.atlassian.com/manage-profile/security/api-tokens
   - Create API token
   - Use your Atlassian email and the token for authentication


## 🛠️ Available Tools

### GitLab MCP Server
- `fetch_merge_requests()` - Get open/closed merge requests
- `get_merge_request_approvals()` - Check approval status
- `get_merge_request_diff()` - Get diff for review
- `merge_request()` - Merge approved requests
- `extract_jira_ticket_from_branch()` - Extract Jira ticket IDs
- `check_merge_status()` - Check if MR can be merged

### Jira MCP Server
- `add_comment()` - Add comments to tickets
- `update_ticket_status()` - Change ticket status
- `get_ticket_info()` - Get ticket details

### Human MCP Server
- `ask_for_manual_approval()` - Request human approval for merges
- `ask_simple_question()` - Ask questions to humans
- `confirm_action()` - Confirm actions before execution

## 🔄 Workflow

1. **Fetch Open MRs**: Agent retrieves all open merge requests
2. **Check Merge Status**: Verifies if each MR can be merged
3. **Human Approval**: Shows diff to human for approval decision
4. **Merge Process**: Merges approved requests
5. **Jira Integration**: 
   - Extracts Jira ticket ID from branch name
   - Adds merge comment to Jira ticket
   - Updates ticket status to "Done"
6. **Summary**: Provides final report of all actions


## 🔒 Security Considerations

- Store API tokens securely using environment variables
- Use least-privilege access for API tokens
- Regularly rotate API tokens
- Monitor API usage and logs
- Consider using service accounts for production deployments
