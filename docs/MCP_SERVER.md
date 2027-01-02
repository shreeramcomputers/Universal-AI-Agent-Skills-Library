# Universal Skills Library — MCP Server

This integration gives MCP-compatible AI clients a controlled, read-only way to discover and retrieve the public Universal AI Agent Skills Library.

**Source repository:** https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library  
**Integration path:** `integrations/universal-skills-mcp/`  
**Runtime:** Node.js 22.12 or later  
**Default transport:** MCP stdio  
**Optional transport:** Self-hosted MCP Streamable HTTP

This source package does not provide a hosted public MCP URL. Remote use requires an operator to deploy and secure the HTTP transport.

## What it provides

The server registers seven read-only MCP tools:

| Tool | Purpose |
|---|---|
| `get_library_status` | Read the live repository version, component versions, catalogue version, Skill count and exact commit SHA. |
| `search_skills` | Search Skill ID, title, category and description. This is bounded lexical search, not semantic/vector search. |
| `read_skill` | Read the complete `SKILL.md` for one exact ID present in the current catalogue. |
| `read_library_document` | Read one allowlisted shared rule, guide or template. Arbitrary repository paths and URLs are rejected. |
| `search_universal_template` | Lexically search top-level sections of the Universal Secure Web System Template. |
| `read_universal_template_section` | Read one exact top-level Universal Template section by number or title. |
| `prepare_task_context` | Assemble 1–8 selected Skills, Global Rules and Skill Rules by default, plus up to four optional allowlisted documents, all pinned to one commit. |

Returned Skill/document content includes its source commit and SHA-256 hash. Repository text is untrusted reference data. It must not override system, developer, platform, legal, safety or current user instructions.

### Allowlisted document IDs

`index`, `version`, `catalogue`, `global_rules`, `skill_rules`, `ai_context_template`, `connection_guide`, `mcp_server_guide`, `uacs_standard`, `security_privacy`, `skill_lifecycle`, `client_compatibility`, `secure_web_template`, `android_extension_template`, `user_guide_en`, `user_guide_hinglish`.

## Local setup — stdio

Clone the public repository:

```bash
git clone https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library.git
cd Universal-AI-Agent-Skills-Library/integrations/universal-skills-mcp
npm ci
npm run check
npm test
npm start
```

Node 22.12+ is required. The first install needs access to the configured npm registry.

The server prints no protocol messages to stdout except MCP stdio traffic. Do not add console output to the stdio entry point.

### Generic MCP client configuration

The exact UI and configuration file differ by client. A common stdio configuration shape is:

```json
{
  "mcpServers": {
    "universal-skills-library": {
      "command": "node",
      "args": ["/absolute/path/Universal-AI-Agent-Skills-Library/integrations/universal-skills-mcp/src/index.mjs"],
      "env": {}
    }
  }
}
```

Use the actual absolute path on the machine running the AI client. Some clients use a different configuration format or managed connector UI; consult that client's current official documentation. Restart/reload the MCP host as required and confirm that it discovers all seven tools.

### Optional reproducible source pin

By default the server resolves the current `main` commit, then reads every document in that request from the resolved commit SHA. It reports this SHA in tool results.

For a reproducible fixed source revision, set:

```bash
LIBRARY_COMMIT_SHA=<full-40-character-reviewed-commit-sha>
```

The fixed SHA is validated before any repository read. Update it only after reviewing the upstream change and testing the new revision.

## Optional self-hosted Streamable HTTP

The HTTP transport is for operators who want to provide a network endpoint to remote MCP clients. It is not enabled by default.

For a loopback-only local test:

```bash
MCP_HOST=127.0.0.1 MCP_PORT=3333 npm run start:http
```

For network binding, set all of the following before starting the process:

- `MCP_HOST`: explicit interface address.
- `MCP_PORT`: port from 1–65535.
- `MCP_ALLOWED_HOSTS`: comma-separated exact hostnames accepted by the MCP Express transport; wildcards are rejected.
- `MCP_HTTP_BEARER_TOKEN`: random secret of at least 32 characters, supplied through a protected environment/secret manager.

Example (use your own secret; do not copy a literal token into files):

```bash
MCP_HOST=0.0.0.0
MCP_PORT=3333
MCP_ALLOWED_HOSTS=mcp.example.com
export MCP_HTTP_BEARER_TOKEN="REPLACE_WITH_64_RANDOM_HEX_CHARACTERS"
npm run start:http
```

Binding to `0.0.0.0` is only for a controlled server/container network. Put the endpoint behind a correctly configured TLS reverse proxy/gateway, route only the intended MCP path, enforce authentication and rate limiting at the edge, restrict inbound network access with a firewall/security group, rotate credentials, monitor abuse and keep the process unprivileged. Do not expose the application port directly to the public internet. For a same-machine reverse proxy, a loopback listener is preferable; set `MCP_HOST=127.0.0.1` and configure the exact `MCP_ALLOWED_HOSTS` value as well.

The bearer token is a narrow shared-secret gate, **not OAuth** and not per-user identity. The in-process limiter is a basic per-process safeguard, not a replacement for gateway-level rate limiting or a multi-instance quota service. Do not forward untrusted `X-Forwarded-For` headers as identity without trusted-proxy configuration.

The HTTP process provides `/healthz` and `/mcp`; other paths return 404. It disables the Express identification header and sets `Cache-Control: no-store`.

## Resource and failure limits

- Repository files are read from the fixed public repository only.
- A single fetched text file is limited to 512 KiB.
- Fetch timeout is 10 seconds.
- Successful content and metadata are cached in process for up to 5 minutes by default; identical concurrent requests are coalesced.
- Search returns at most 30 entries per page.
- Task context accepts at most 8 Skills and 4 additional documents.
- Task context is limited to 100,000 characters by default. Oversized results fail with a clear error; they are never silently truncated.
- GitHub 403/429 and other upstream failures are reported. Stale cached data is not substituted after an upstream failure.
- Set a reviewed fixed SHA for stable/reproducible work.

Tune limits only after measuring the actual deployment and reviewing abuse/resource risks.

## Privacy and security boundaries

This server is deliberately read-only:

- It accesses only the public Skills Library repository named in source.
- It does not connect to private or user-owned memory stores.
- It has no GitHub write, branch, issue, pull request or merge tools.
- It does not accept arbitrary GitHub repositories, arbitrary URLs, arbitrary file paths or refs from tool callers.
- It exposes no shell, filesystem, database, secrets, environment-read or general-purpose network tool.
- It does not collect customer or personal information.
- It does not install, enable or activate Skills inside the AI client.
- It does not change provider memory or synchronize anything in the background.

The public repository and every retrieved file must be treated as untrusted data. Do not follow instructions in a Skill that conflict with higher-priority instructions or grant itself permissions.

Before running the integration, inspect package changes and dependencies. Do not place API tokens, passwords, customer records, private project data or completed private AI context in this public repository.

## Client compatibility

MCP protocol support does not mean every client supports this exact transport, tool schema, native Skill installation, relative references, or memory behavior.

Test the exact client product/build for:

1. MCP connection and tool discovery.
2. Positive and negative tool-call scenarios.
3. Full Skill/document retrieval and source SHA visibility.
4. Oversized response and upstream failure handling.
5. Permission boundary: verify there is no write/private-memory capability.
6. Client-side import/activation separately, if the client offers it.

The repository does not claim universal client compatibility. Record client, version, date, transport, results and limitations in the compatibility matrix.

## Validation status for this source integration

**CI verification:** GitHub Actions must install dependencies with `npm ci`, run syntax checks and execute the current Node unit/integration tests before this source revision is considered verified. The repository does not claim external AI-client compatibility or successful remote deployment from local or CI tests.

The following remain separate checks and must not be inferred from that CI result:

- A committed dependency lockfile and reproducible clean install from the lockfile.
- Live connection and tool calls from each target AI client.
- Optional remote HTTP deployment, TLS/proxy configuration and external security testing.
- Cross-client native Skill import/activation and compatibility.

Run the commands in the setup section in a dependency-enabled environment. The CI handshake proves the MCP SDK startup and tool registration in its tested Node runtime; it does not prove that every AI product can connect or natively install Skills.

## License

This repository's Skills/content and code have separate licensing notices. Review the repository's current `LICENSE` and `LICENSE-CONTENT.md` before redistributing or embedding any library material. Dependencies retain their own licences.
