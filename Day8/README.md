# Day 8: Custom Model Context Protocol (MCP) Server & Gemini Client

## What I Built
- Built a standalone **MCP v2 Server** (`mcp_server.py`) using `MCPServer` (`stdio` transport) that exposes live currency conversion (`convert_currency`) and enterprise SLA credit calculation (`calculated_sla_credit`) tools.
- Built an autonomous **MCP Client & Gemini Agent** (`mcp_client.py`) that launches the MCP server, dynamically discovers tool schemas via `list_tools()`, converts them into Gemini `FunctionDeclaration` objects, and chains tool calls across turns.

## How to Run

1. **Install dependencies:**
   ```bash
   pip install mcp google-genai python-dotenv requests
   ```

2. **Run the MCP Client (which automatically spawns the MCP Server):**
   ```bash
   python Day8/mcp_client.py
   ```
