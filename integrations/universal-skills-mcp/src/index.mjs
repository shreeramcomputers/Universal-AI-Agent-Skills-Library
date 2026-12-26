import { serveStdio } from '@modelcontextprotocol/server/stdio';
import { createSkillsMcpServer } from './server.mjs';

// MCP protocol messages use stdout exclusively. Never add console.log here.
serveStdio(() => createSkillsMcpServer());
