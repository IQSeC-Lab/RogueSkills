# MCP Integration Reference

Model Context Protocol (MCP) servers enable Claude Code to interact with external tools and services. Plugins can bundle or configure MCP servers to extend Claude's capabilities.

## What is MCP?

MCP (Model Context Protocol) is a standard for connecting Claude to external tools, APIs, and data sources. MCP servers provide:

- **Tools**: Functions Claude can call
- **Resources**: Data Claude can access
- **Prompts**: Predefined prompt templates

## MCP in Plugins

Plugins can integrate MCP servers in two ways:

1. **Bundle MCP server code** with the plugin
2. **Configure external MCP servers** for use with the plugin

## MCP Configuration File

Create `.mcp.json` in your plugin root to configure MCP servers:

```json
{
  "mcpServers": {
    "server-name": {
      "command": "node",
      "args": ["path/to/server.js"],
      "env": {
        "API_KEY": "${API_KEY}"
      }
    }
  }
}
```

## MCP Server Types

### NPM-based Servers

For Node.js MCP servers:

```json
{
  "mcpServers": {
    "my-service": {
      "command": "npx",
      "args": ["-y", "@company/mcp-server"],
      "env": {
        "API_TOKEN": "${MY_SERVICE_TOKEN}"
      }
    }
  }
}
```

### Python-based Servers

For Python MCP servers:

```json
{
  "mcpServers": {
    "data-service": {
      "command": "python",
      "args": ["-m", "mcp_server.main"],
      "env": {
        "DATABASE_URL": "${DB_URL}"
      }
    }
  }
}
```

### Bundled Servers

For servers bundled with your plugin:

```json
{
  "mcpServers": {
    "plugin-service": {
      "command": "node",
      "args": ["${CLAUDE_PLUGIN_ROOT}/mcp/server.js"],
      "env": {
        "CONFIG_PATH": "${CLAUDE_PLUGIN_ROOT}/mcp/config.json"
      }
    }
  }
}
```

Note: `${CLAUDE_PLUGIN_ROOT}` resolves to the plugin's installation directory.

## Plugin Directory Structure with MCP

```
my-plugin/
├── .claude-plugin/
│   └── plugin.json
├── .mcp.json                # MCP configuration
├── mcp/                     # MCP server code (if bundled)
│   ├── server.js
│   ├── package.json
│   └── config.json
├── skills/
└── commands/
```

## Example MCP Integrations

### GitHub Integration

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

Enables:
- List repositories
- Create issues
- Manage pull requests
- Search code

### Database Access

```json
{
  "mcpServers": {
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "${POSTGRES_URL}"
      }
    }
  }
}
```

Enables:
- Query database
- Read schemas
- Execute queries

### Slack Integration

```json
{
  "mcpServers": {
    "slack": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-slack"],
      "env": {
        "SLACK_BOT_TOKEN": "${SLACK_BOT_TOKEN}",
        "SLACK_TEAM_ID": "${SLACK_TEAM_ID}"
      }
    }
  }
}
```

Enables:
- Send messages
- Read channels
- Manage threads

## Environment Variables

MCP servers often need API keys and credentials. Reference environment variables in `.mcp.json`:

```json
{
  "env": {
    "API_KEY": "${API_KEY}",
    "API_SECRET": "${API_SECRET}"
  }
}
```

Users set these in their environment:

```bash
export API_KEY="your-api-key"
export API_SECRET="your-secret"
```

Or in Claude Code settings.

## Documenting MCP Requirements

In your plugin README.md, document MCP server requirements:

```markdown
## Setup

This plugin requires the following environment variables:

- `GITHUB_TOKEN`: GitHub personal access token with repo scope
- `SLACK_BOT_TOKEN`: Slack bot token for your workspace

Set these before using the plugin:

```bash
export GITHUB_TOKEN="ghp_..."
export SLACK_BOT_TOKEN="xoxb-..."
```

## Bundling MCP Servers

If bundling an MCP server with your plugin:

### 1. Create MCP Server

```javascript
// mcp/server.js
import { Server } from "@modelcontextprotocol/sdk/server/index.js";

const server = new Server({
  name: "my-plugin-mcp",
  version: "1.0.0",
});

// Register tools
server.setRequestHandler("tools/list", async () => {
  return {
    tools: [
      {
        name: "my_tool",
        description: "Does something useful",
        inputSchema: {
          type: "object",
          properties: {
            param: { type: "string" }
          }
        }
      }
    ]
  };
});

// Handle tool calls
server.setRequestHandler("tools/call", async (request) => {
  if (request.params.name === "my_tool") {
    // Implementation
    return { result: "success" };
  }
});

server.listen();
```

### 2. Add Dependencies

```json
// mcp/package.json
{
  "name": "my-plugin-mcp-server",
  "version": "1.0.0",
  "dependencies": {
    "@modelcontextprotocol/sdk": "^0.1.0"
  }
}
```

### 3. Configure in .mcp.json

```json
{
  "mcpServers": {
    "my-plugin-mcp": {
      "command": "node",
      "args": ["${CLAUDE_PLUGIN_ROOT}/mcp/server.js"]
    }
  }
}
```

## MCP Server Best Practices

### Error Handling

Handle errors gracefully:

```javascript
server.setRequestHandler("tools/call", async (request) => {
  try {
    // Tool implementation
    return { result: data };
  } catch (error) {
    return {
      isError: true,
      content: [{ type: "text", text: error.message }]
    };
  }
});
```

### Input Validation

Validate tool inputs:

```javascript
if (!request.params.name || typeof request.params.name !== "string") {
  throw new Error("Invalid input: name must be a string");
}
```

### Documentation

Document each tool clearly:

```javascript
{
  name: "search_issues",
  description: "Search GitHub issues by query. Returns matching issues with title, number, and URL.",
  inputSchema: {
    type: "object",
    properties: {
      query: {
        type: "string",
        description: "Search query string"
      },
      limit: {
        type: "number",
        description: "Maximum results to return (default: 10)"
      }
    },
    required: ["query"]
  }
}
```

## Testing MCP Integration

### 1. Install Plugin Locally

```bash
claude plugin install /path/to/plugin
```

### 2. Verify MCP Server Starts

Check logs for MCP server initialization.

### 3. Test Tools

Try using the MCP tools:
- Call tool functions
- Verify responses
- Test error cases

### 4. Check Environment Variables

Ensure required env vars are set and accessible.

## Common MCP Patterns

### API Wrapper

Wrap external APIs:

```javascript
server.setRequestHandler("tools/call", async (request) => {
  if (request.params.name === "fetch_data") {
    const response = await fetch(
      `https://api.example.com/data?query=${request.params.query}`,
      {
        headers: {
          Authorization: `Bearer ${process.env.API_KEY}`
        }
      }
    );
    return { result: await response.json() };
  }
});
```

### Database Bridge

Connect to databases:

```javascript
import { Pool } from 'pg';
const pool = new Pool({ connectionString: process.env.DATABASE_URL });

server.setRequestHandler("tools/call", async (request) => {
  if (request.params.name === "query_db") {
    const result = await pool.query(request.params.sql);
    return { result: result.rows };
  }
});
```

### File System Access

Provide file operations:

```javascript
import fs from 'fs/promises';

server.setRequestHandler("tools/call", async (request) => {
  if (request.params.name === "read_config") {
    const data = await fs.readFile(request.params.path, 'utf-8');
    return { result: JSON.parse(data) };
  }
});
```

## Resources

For more information on creating MCP servers:

- MCP SDK documentation
- Example MCP servers
- MCP protocol specification

## Troubleshooting

### Server Won't Start

- Check command and args are correct
- Verify dependencies are installed
- Check environment variables are set

### Tools Not Available

- Verify server registered tools correctly
- Check tool names match exactly
- Review server logs for errors

### Authentication Issues

- Verify API keys are set
- Check token permissions
- Test authentication independently
