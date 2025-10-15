# Example MCP Server - Notes Manager

A complete example MCP server built in Python that demonstrates all three core primitives: Resources, Tools, and Prompts.

## Features

### Resources (Data AI Can Read)
- **Individual Notes**: Each note is exposed as a resource (`note:///[id]`)
- **Statistics**: Overview of all notes with tags and counts (`note:///stats`)

### Tools (Functions AI Can Execute)
- `create_note`: Create a new note with title, content, and tags
- `search_notes`: Search notes by keyword with optional tag filtering
- `update_note`: Update existing note fields
- `delete_note`: Remove a note by ID

### Prompts (Reusable Workflows)
- `summarize_notes`: Summarize all notes with a specific tag
- `weekly_review`: Generate a comprehensive weekly review
- `brainstorm_from_notes`: Generate new ideas based on existing notes

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make the server executable:
```bash
chmod +x example_mcp_server.py
```

## Running the Server

### Standalone Testing
```bash
python example_mcp_server.py
```

### With Claude Desktop

Add to your Claude Desktop configuration file:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "notes-manager": {
      "command": "python",
      "args": [
        "/absolute/path/to/example_mcp_server.py"
      ]
    }
  }
}
```

Replace `/absolute/path/to/example_mcp_server.py` with the actual path to the script.

## Usage Examples

Once connected to Claude Desktop, you can:

### Create a Note
> "Create a note titled 'Project Ideas' with the content 'Build an MCP server for email management' and tag it with 'projects' and 'ideas'"

### Search Notes
> "Search for all notes about 'MCP' tagged with 'projects'"

### View Statistics
> "Show me statistics about all my notes"

### Use Prompts
> "Run the weekly review prompt to summarize my notes"

## Data Storage

Notes are stored as JSON files in the `./notes_data` directory. Each note contains:
```json
{
  "id": "20250115_143022",
  "title": "Note Title",
  "content": "Note content here...",
  "tags": ["tag1", "tag2"],
  "created_at": "2025-01-15T14:30:22.123456",
  "updated_at": "2025-01-15T14:30:22.123456"
}
```

## Architecture

The server demonstrates:
- **Async/await**: Proper async handling with asyncio
- **Type hints**: Full type annotations for better code quality
- **Error handling**: Graceful error messages
- **JSON-RPC**: Communication via stdio transport
- **Modular design**: Clear separation of Resources, Tools, and Prompts

## Extending the Server

To add new functionality:

1. **New Resource**: Add to `list_resources()` and `read_resource()`
2. **New Tool**: Add to `list_tools()` and `call_tool()`
3. **New Prompt**: Add to `list_prompts()` and `get_prompt()`

## Security Considerations

This example server:
- ✅ Validates input parameters
- ✅ Uses safe file operations
- ✅ Handles errors gracefully
- ⚠️ Stores data locally (no authentication)
- ⚠️ No rate limiting (add for production)

For production use, consider:
- Adding authentication/authorization
- Implementing rate limiting
- Using a proper database
- Adding comprehensive logging
- Validating file paths more strictly

## Troubleshooting

**Server not appearing in Claude Desktop:**
- Check the configuration file path
- Ensure the Python path is correct
- Look at Claude's developer console for errors
- Restart Claude Desktop after configuration changes

**Notes not persisting:**
- Ensure the script has write permissions
- Check that `notes_data/` directory is created
- Verify the working directory is correct

**Import errors:**
- Ensure `mcp` package is installed: `pip install mcp`
- Use a virtual environment for clean dependencies

## Learn More

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://github.com/modelcontextprotocol/specification)
