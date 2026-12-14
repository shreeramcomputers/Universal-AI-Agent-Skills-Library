# Repository Integrations

This directory contains optional, focused integrations for AI applications and developer tools.

## Available integration

### Universal Skills Library MCP Server

[Source](universal-skills-mcp/) · [Setup and security guide](../docs/MCP_SERVER.md)

A read-only MCP server that lets compatible AI clients discover the public Skill catalogue, search relevant Skills, read complete Skill instructions and shared library documents, and assemble a commit-pinned task context.

It supports local stdio and optional self-hosted Streamable HTTP. It does not access private SRC Memory, write to GitHub, install/activate Skills in a client, synchronize provider memory, or provide a hosted endpoint.

See the full guide before connecting a network-facing MCP service.
