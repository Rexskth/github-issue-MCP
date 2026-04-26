# GitHub Issue Agent MCP Server

This is a small Python MCP server that finds open GitHub issues labeled `good first issue`, then ranks them by your contribution preference:

1. Frontend/UI
2. Backend
3. Other/general

It is built as a working MVP using the official Python MCP SDK and GitHub REST API.

## Project Structure

```text
github-issue-agent/
├── mcp_server.py                 # MCP tools and server entrypoint
├── server.py                     # tiny compatibility wrapper
├── github_issue_agent/
│   ├── github_client.py          # GitHub REST API calls
│   ├── models.py                 # structured Repository and Issue models
│   └── ranking.py                # classification and scoring logic
├── tests/
│   └── test_ranking.py
├── pyproject.toml
├── .env.example
└── README.md
```

## Setup

Use Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Edit `.env` and add a GitHub token:

```bash
GITHUB_TOKEN=ghp_your_token_here
```

A token is optional for tiny tests, but GitHub rate limits unauthenticated API calls very quickly.

## Run Locally

Run the MCP server over stdio:

```bash
python mcp_server.py
```

For local tool debugging with the MCP inspector:

```bash
mcp dev mcp_server.py
```

Run tests:

```bash
pytest
```

## MCP Tools

### `search_issues`

Searches repositories by topic, fetches open issues labeled `good first issue`, classifies them, and returns ranked JSON.

Parameters:

```json
{
  "topic": "devtools",
  "priority": "frontend",
  "min_stars": 100,
  "max_repos": 8,
  "max_issues": 20,
  "active_within_days": 365
}
```

Example result:

```json
{
  "category": "frontend",
  "repo": "owner/project",
  "title": "Improve button styling",
  "url": "https://github.com/owner/project/issues/123",
  "labels": ["good first issue", "frontend"],
  "created_date": "2026-04-01",
  "updated_date": "2026-04-20",
  "score": 145.42,
  "description": "..."
}
```

### `explain_ranking`

Returns the keywords and scoring rules used by the server.

## Claude Desktop Setup

Find your Claude Desktop config file:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

Add this server:

```json
{
  "mcpServers": {
    "github-issue-agent": {
      "command": "/absolute/path/to/github-issue-agent/.venv/bin/python",
      "args": ["/absolute/path/to/github-issue-agent/mcp_server.py"],
      "env": {
        "GITHUB_TOKEN": "ghp_your_token_here"
      }
    }
  }
}
```

Restart Claude Desktop after saving.

## VS Code MCP Setup

In VS Code MCP configuration, add:

```json
{
  "servers": {
    "github-issue-agent": {
      "type": "stdio",
      "command": "/absolute/path/to/github-issue-agent/.venv/bin/python",
      "args": ["/absolute/path/to/github-issue-agent/mcp_server.py"],
      "env": {
        "GITHUB_TOKEN": "ghp_your_token_here"
      }
    }
  }
}
```

Restart the MCP client or reload VS Code.

## Example Queries

Try asking your MCP client:

- "Find frontend good first issues in devtools repositories."
- "Search for healthcare open source good first issues, prioritize UI work."
- "Find backend good first issues in AI repositories with at least 500 stars."
- "Show me beginner-friendly fintech issues from active repositories."
- "Explain how the GitHub Issue Agent ranks issues."

## How It Works

The server searches GitHub repositories with:

```text
topic:<topic> stars:>=<min_stars> pushed:>=<recent date>
```

Then it fetches open issues with the label `good first issue`, classifies each issue from its title, body, and labels, and scores it using:

- category preference
- recent updates
- description clarity
- a small repository-star boost

This keeps the MVP simple while still producing useful results.
