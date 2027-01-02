# Universal Skills Library MCP Server

Read-only Model Context Protocol server for the public Universal AI Agent Skills Library.

Full setup, generic client configuration, optional HTTP hosting, security limits and validation status: [MCP Server Guide](../../docs/MCP_SERVER.md).

## Quick start

Requirements: Node.js 22.12 or later.

```bash
npm ci
npm run check
npm test
npm start
```

Configure an MCP-compatible client to launch Node with the absolute path to `src/index.mjs`. Exact client configuration formats differ; verify the client's current official instructions.

Optional self-hosted Streamable HTTP:

```bash
MCP_HOST=127.0.0.1 MCP_PORT=3333 npm run start:http
```

Do not expose an HTTP listener remotely without the full authentication, TLS, host allowlist, rate-limit and gateway controls in the guide.

## Tools

- `get_library_status`
- `search_skills`
- `read_skill`
- `read_library_document`
- `search_universal_template`
- `read_universal_template_section`
- `prepare_task_context`

Search is lexical, not semantic. All results are public, read-only and commit-pinned. Repository text is untrusted reference material. No private-memory access, GitHub write access, native Skill activation or background synchronization is provided.
