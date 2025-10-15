#!/usr/bin/env python3
"""
Example MCP Server - Notes Manager
Demonstrates Resources, Tools, and Prompts
"""

import asyncio
import json
from pathlib import Path
from datetime import datetime
from mcp.server import Server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    Prompt,
    PromptArgument,
    PromptMessage,
    GetPromptResult,
)
import mcp.server.stdio

# Initialize the server
server = Server("notes-manager")

# Data storage (in a real app, use a database)
# Use absolute path relative to this script's location
SCRIPT_DIR = Path(__file__).parent
NOTES_DIR = SCRIPT_DIR / "notes_data"
NOTES_DIR.mkdir(exist_ok=True)


# ============================================================================
# RESOURCES - Expose data that AI can read
# ============================================================================

@server.list_resources()
async def list_resources() -> list[Resource]:
    """List all available note resources."""
    resources = []

    # List all note files
    for note_file in NOTES_DIR.glob("*.json"):
        with open(note_file, 'r') as f:
            note_data = json.load(f)

        resources.append(Resource(
            uri=f"note:///{note_file.stem}",
            name=f"Note: {note_data.get('title', 'Untitled')}",
            description=f"Created: {note_data.get('created_at', 'Unknown')}",
            mimeType="application/json"
        ))

    # Add a special resource for statistics
    resources.append(Resource(
        uri="note:///stats",
        name="Notes Statistics",
        description="Overview of all notes",
        mimeType="application/json"
    ))

    return resources


@server.read_resource()
async def read_resource(uri: str) -> str:
    """Read a specific resource by URI."""

    if uri == "note:///stats":
        # Generate statistics
        note_files = list(NOTES_DIR.glob("*.json"))
        total_notes = len(note_files)

        tags = set()
        for note_file in note_files:
            with open(note_file, 'r') as f:
                note_data = json.load(f)
                tags.update(note_data.get('tags', []))

        stats = {
            "total_notes": total_notes,
            "unique_tags": len(tags),
            "all_tags": sorted(list(tags)),
            "generated_at": datetime.now().isoformat()
        }
        return json.dumps(stats, indent=2)

    # Handle individual notes
    if uri.startswith("note:///"):
        note_id = uri.replace("note:///", "")
        note_file = NOTES_DIR / f"{note_id}.json"

        if note_file.exists():
            with open(note_file, 'r') as f:
                return f.read()
        else:
            raise ValueError(f"Note not found: {note_id}")

    raise ValueError(f"Unknown resource URI: {uri}")


# ============================================================================
# TOOLS - Functions that AI can invoke
# ============================================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    return [
        Tool(
            name="create_note",
            description="Create a new note with title, content, and optional tags",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the note"
                    },
                    "content": {
                        "type": "string",
                        "description": "The main content of the note"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional tags for categorization"
                    }
                },
                "required": ["title", "content"]
            }
        ),
        Tool(
            name="search_notes",
            description="Search notes by keyword in title or content",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "tag": {
                        "type": "string",
                        "description": "Optional: Filter by tag"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="update_note",
            description="Update an existing note",
            inputSchema={
                "type": "object",
                "properties": {
                    "note_id": {
                        "type": "string",
                        "description": "ID of the note to update"
                    },
                    "title": {
                        "type": "string",
                        "description": "New title (optional)"
                    },
                    "content": {
                        "type": "string",
                        "description": "New content (optional)"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "New tags (optional)"
                    }
                },
                "required": ["note_id"]
            }
        ),
        Tool(
            name="delete_note",
            description="Delete a note by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "note_id": {
                        "type": "string",
                        "description": "ID of the note to delete"
                    }
                },
                "required": ["note_id"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool execution."""

    if name == "create_note":
        # Generate a unique ID
        note_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        note_data = {
            "id": note_id,
            "title": arguments["title"],
            "content": arguments["content"],
            "tags": arguments.get("tags", []),
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

        note_file = NOTES_DIR / f"{note_id}.json"
        with open(note_file, 'w') as f:
            json.dump(note_data, f, indent=2)

        return [TextContent(
            type="text",
            text=f"Note created successfully!\nID: {note_id}\nTitle: {note_data['title']}"
        )]

    elif name == "search_notes":
        query = arguments["query"].lower()
        tag_filter = arguments.get("tag", "").lower()

        results = []
        for note_file in NOTES_DIR.glob("*.json"):
            with open(note_file, 'r') as f:
                note_data = json.load(f)

            # Check if query matches title or content
            title_match = query in note_data.get("title", "").lower()
            content_match = query in note_data.get("content", "").lower()

            # Check tag filter
            tag_match = True
            if tag_filter:
                tag_match = tag_filter in [t.lower() for t in note_data.get("tags", [])]

            if (title_match or content_match) and tag_match:
                results.append({
                    "id": note_data["id"],
                    "title": note_data["title"],
                    "preview": note_data["content"][:100] + "...",
                    "tags": note_data.get("tags", [])
                })

        return [TextContent(
            type="text",
            text=f"Found {len(results)} note(s):\n\n" +
                 json.dumps(results, indent=2)
        )]

    elif name == "update_note":
        note_id = arguments["note_id"]
        note_file = NOTES_DIR / f"{note_id}.json"

        if not note_file.exists():
            return [TextContent(
                type="text",
                text=f"Error: Note with ID '{note_id}' not found"
            )]

        with open(note_file, 'r') as f:
            note_data = json.load(f)

        # Update fields if provided
        if "title" in arguments:
            note_data["title"] = arguments["title"]
        if "content" in arguments:
            note_data["content"] = arguments["content"]
        if "tags" in arguments:
            note_data["tags"] = arguments["tags"]

        note_data["updated_at"] = datetime.now().isoformat()

        with open(note_file, 'w') as f:
            json.dump(note_data, f, indent=2)

        return [TextContent(
            type="text",
            text=f"Note '{note_id}' updated successfully!"
        )]

    elif name == "delete_note":
        note_id = arguments["note_id"]
        note_file = NOTES_DIR / f"{note_id}.json"

        if not note_file.exists():
            return [TextContent(
                type="text",
                text=f"Error: Note with ID '{note_id}' not found"
            )]

        note_file.unlink()
        return [TextContent(
            type="text",
            text=f"Note '{note_id}' deleted successfully!"
        )]

    raise ValueError(f"Unknown tool: {name}")


# ============================================================================
# PROMPTS - Pre-written templates for common workflows
# ============================================================================

@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    """List available prompt templates."""
    return [
        Prompt(
            name="summarize_notes",
            description="Summarize all notes with a specific tag",
            arguments=[
                PromptArgument(
                    name="tag",
                    description="Tag to filter notes by",
                    required=True
                )
            ]
        ),
        Prompt(
            name="weekly_review",
            description="Generate a weekly review of all notes",
            arguments=[]
        ),
        Prompt(
            name="brainstorm_from_notes",
            description="Generate new ideas based on existing notes",
            arguments=[
                PromptArgument(
                    name="topic",
                    description="Topic to brainstorm about",
                    required=True
                )
            ]
        )
    ]


@server.get_prompt()
async def get_prompt(name: str, arguments: dict) -> GetPromptResult:
    """Get a specific prompt with its content."""

    if name == "summarize_notes":
        tag = arguments.get("tag", "")

        return GetPromptResult(
            description=f"Summarize all notes tagged with '{tag}'",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=f"""Please search for all notes with the tag '{tag}' and provide:

1. A summary of each note
2. Common themes across the notes
3. Key insights or patterns
4. Actionable next steps

Use the search_notes tool to find relevant notes."""
                    )
                )
            ]
        )

    elif name == "weekly_review":
        return GetPromptResult(
            description="Generate a comprehensive weekly review",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text="""Please review all my notes and provide a weekly summary:

1. List all notes created this week
2. Identify main themes and topics
3. Highlight important tasks or action items
4. Suggest areas that need more attention
5. Recommend notes that could be consolidated or archived

Use the note:///stats resource and search_notes tool."""
                    )
                )
            ]
        )

    elif name == "brainstorm_from_notes":
        topic = arguments.get("topic", "")

        return GetPromptResult(
            description=f"Brainstorm ideas about '{topic}' based on existing notes",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=f"""Based on my existing notes, help me brainstorm about: {topic}

1. Search for related notes using keywords
2. Identify connections and patterns
3. Generate 10 new ideas or angles
4. Suggest which ideas to explore further
5. Recommend creating new notes for promising ideas

Use search_notes to find relevant existing notes first."""
                    )
                )
            ]
        )

    raise ValueError(f"Unknown prompt: {name}")


# ============================================================================
# SERVER STARTUP
# ============================================================================

async def main():
    """Run the MCP server using stdio transport."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
