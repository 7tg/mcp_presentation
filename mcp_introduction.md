---
title: "Introduction to Model Context Protocol (MCP)"
subtitle: "Connecting AI Models to Real-World Data"
author: "Barbaros Goren - Bidnamic"
date: \today
theme: "Madrid"
colortheme: "default"
fontsize: 10pt
aspectratio: 169
---

# What is MCP?

## Model Context Protocol

- **Open protocol** for connecting AI assistants to data sources
- Developed by **Anthropic** (creators of Claude)
- Standardizes how AI models access external context
- Think of it as **USB for AI applications**

## The Problem MCP Solves

::: columns

:::: column
**Before MCP:**

- Custom integrations for each tool
- Fragmented ecosystem
- Difficult maintenance
- Limited interoperability
::::

:::: column
**With MCP:**

- Universal protocol
- Plug-and-play architecture
- Standardized interface
- Reusable components
::::

:::

# Architecture Overview

## Core Components

```
          +-------------+         +-------------+
          |   MCP Host  |<--------|  MCP Client |
          |  (Claude,   |         |  (Built-in) |
          |   IDE, etc) |         +-------------+
          +------+------+
                 |
                 v
          +---------------------------------+
          |        MCP Servers              |
          +---------------------------------+
          | - File System                   |
          | - Databases                     |
          | - APIs                          |
          | - Git repositories              |
          | - Web search                    |
          +---------------------------------+
```

## Key Concepts

- **Host**: Application using AI (e.g., Claude Desktop, IDEs)
- **Client**: Component within host that maintains connections
- **Server**: Lightweight program exposing specific capabilities
- **Protocol**: JSON-RPC based communication standard

# MCP Capabilities

## Three Core Primitives

1. **Resources**
   - File contents, database schemas, API responses
   - URI-addressable content
   - Read by AI for context

2. **Tools**
   - Functions AI can invoke
   - Execute operations, fetch data
   - Return structured results

3. **Prompts**
   - Pre-written templates
   - Standardized workflows
   - Reusable instructions

## Resources Example

```json
{
  "uri": "file:///project/README.md",
  "mimeType": "text/markdown",
  "content": "# Project Documentation..."
}
```

- Expose data to AI models
- Examples: files, database records, API data

## Tools Example

```json
{
  "name": "search_database",
  "description": "Search customer records",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {"type": "string"}
    }
  }
}
```

- AI can execute functions
- Examples: database queries, API calls, calculations

## Prompts Example

```json
{
  "name": "code_review",
  "description": "Review code for best practices",
  "arguments": [
    {
      "name": "file_path",
      "required": true
    }
  ]
}
```

- Reusable workflows
- Consistent AI interactions

# Building MCP Servers

## Quick Start

MCP servers can be built in:

- **Python** (official SDK)
- **TypeScript/JavaScript** (official SDK)
- Any language supporting JSON-RPC over stdio

## Python Example

```python
from mcp.server import Server
from mcp.types import Resource, Tool

server = Server("my-mcp-server")

@server.list_resources()
async def list_resources():
    return [Resource(
        uri="file:///data.json",
        name="Dataset",
        mimeType="application/json"
    )]

if __name__ == "__main__":
    server.run()
```

## TypeScript Example

```typescript
import { Server } from "@modelcontextprotocol/sdk/server";
import { StdioServerTransport } from
  "@modelcontextprotocol/sdk/server/stdio";

const server = new Server({
  name: "my-mcp-server",
  version: "1.0.0"
});

server.setRequestHandler(
  ListResourcesRequestSchema,
  async () => ({
    resources: [/* ... */]
  })
);
```

# Real-World Use Cases

## Common Applications

::: columns

:::: column
**Development**

- Access local files
- Query Git history
- Run tests
- Database inspection
::::

:::: column
**Business**

- CRM integration
- Analytics data
- Document repositories
- Internal wikis
::::

:::

## Example: Database Integration

An MCP server for PostgreSQL:

- **Resources**: Schema information, table structures
- **Tools**: Execute queries, insert data, create tables
- **Prompts**: Common query templates

Result: Claude can help you write queries, analyze data, and understand your database structure

## Example: File System Access

An MCP server for local files:

- **Resources**: Directory listings, file contents
- **Tools**: Search files, read/write operations
- **Prompts**: Code review, documentation generation

Result: Claude can work with your local codebase seamlessly

# Getting Started

## Installation (Claude Desktop)

1. Install Claude Desktop application
2. Create configuration file:
   ```
   ~/Library/Application Support/Claude/
     claude_desktop_config.json
   ```
3. Add MCP server configuration
4. Restart Claude Desktop

## Configuration Example

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/allowed/directory"
      ]
    }
  }
}
```

## Available MCP Servers

Official servers by Anthropic:

- Filesystem access
- PostgreSQL database
- GitHub integration
- Google Drive
- Slack
- Brave Search

Community servers: Growing ecosystem on GitHub

# Security Considerations

## Important Principles

- **Least Privilege**: Only grant necessary access
- **Sandboxing**: Limit server capabilities
- **Validation**: Verify inputs and outputs
- **Audit Logging**: Track server operations

## Best Practices

::: columns

:::: column
**Do:**

- Restrict file system access
- Use environment variables
- Implement authentication
- Log all operations
::::

:::: column
**Don't:**

- Give unrestricted access
- Hard-code credentials
- Skip input validation
- Ignore security updates
::::

:::

# The Future of MCP

## Vision

- **Universal Standard**: Like HTTP for AI context
- **Rich Ecosystem**: Thousands of integrations
- **Enterprise Adoption**: Secure, scalable deployments
- **Multi-Modal Support**: Beyond text to images, audio, video

## Current State

- Open source protocol
- Active development
- Growing community
- Production-ready

## Get Involved

- **Spec**: github.com/modelcontextprotocol/specification
- **SDK**: github.com/modelcontextprotocol/sdk
- **Community**: Discord, GitHub Discussions
- **Examples**: Official and community servers

# Summary

## Key Takeaways

1. MCP standardizes AI-to-data connections
2. Three primitives: Resources, Tools, Prompts
3. Easy to build servers in Python or TypeScript
4. Growing ecosystem of integrations
5. Production-ready today

## Next Steps

- Try existing MCP servers with Claude Desktop
- Build your own server for your use case
- Join the community and contribute
- Follow the specification development

---

# Thank You!

## Questions?

**Resources:**

- Documentation: modelcontextprotocol.io
- GitHub: github.com/modelcontextprotocol
- Claude Desktop: claude.ai/download
