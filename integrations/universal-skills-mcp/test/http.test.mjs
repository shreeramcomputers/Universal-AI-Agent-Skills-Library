import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

function startHttpServer(port) {
  const entry = fileURLToPath(new URL('../src/http.mjs', import.meta.url));
  const child = spawn(process.execPath, [entry], {
    stdio: ['ignore', 'pipe', 'pipe'],
    env: {
      ...process.env,
      MCP_HOST: '127.0.0.1',
      MCP_PORT: String(port),
      MCP_ALLOWED_HOSTS: '127.0.0.1,localhost',
      MCP_HTTP_BEARER_TOKEN: 'test-token-that-is-at-least-32-characters'
    }
  });
  let stderr = '';
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', chunk => { stderr += chunk; });
  return { child, stderr: () => stderr };
}

async function waitForHealth(base) {
  for (let attempt = 0; attempt < 40; attempt++) {
    try {
      const response = await fetch(base + '/healthz');
      if (response.ok) return response;
    } catch {}
    await new Promise(resolve => setTimeout(resolve, 50));
  }
  throw new Error('HTTP MCP server did not become ready');
}

test('HTTP transport enforces bearer auth and exposes loopback health', async () => {
  const port = 3341;
  const server = startHttpServer(port);
  try {
    const health = await waitForHealth('http://127.0.0.1:' + port);
    assert.equal(health.status, 200);
    assert.equal((await health.json()).mode, 'read-only');

    const unauthorized = await fetch('http://127.0.0.1:' + port + '/mcp', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {} })
    });
    assert.equal(unauthorized.status, 401);

    const authorized = await fetch('http://127.0.0.1:' + port + '/mcp', {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        'accept': 'application/json, text/event-stream',
        'authorization': 'Bearer test-token-that-is-at-least-32-characters'
      },
      body: JSON.stringify({
        jsonrpc: '2.0',
        id: 1,
        method: 'initialize',
        params: {
          protocolVersion: '2025-11-25',
          capabilities: {},
          clientInfo: { name: 'http-test', version: '1.0.0' }
        }
      })
    });
    assert.equal(authorized.status, 200);
  } finally {
    server.child.kill('SIGTERM');
  }
});

test('remote HTTP binding fails closed without host and bearer configuration', async () => {
  const entry = fileURLToPath(new URL('../src/http.mjs', import.meta.url));
  const child = spawn(process.execPath, [entry], {
    stdio: ['ignore', 'pipe', 'pipe'],
    env: {
      ...process.env,
      MCP_HOST: '0.0.0.0',
      MCP_PORT: '3342',
      MCP_ALLOWED_HOSTS: '',
      MCP_HTTP_BEARER_TOKEN: ''
    }
  });
  let stderr = '';
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', chunk => { stderr += chunk; });
  const exitCode = await new Promise(resolve => child.once('exit', resolve));
  assert.notEqual(exitCode, 0);
  assert.match(stderr, /Remote binding requires explicit MCP_ALLOWED_HOSTS entries/);
});
