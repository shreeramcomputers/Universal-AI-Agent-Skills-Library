import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const expectedTools = [
  'get_library_status',
  'search_skills',
  'read_skill',
  'read_library_document',
  'read_universal_template_section',
  'search_universal_template',
  'prepare_task_context'
];

function startStdioServer() {
  const entry = fileURLToPath(new URL('../src/index.mjs', import.meta.url));
  const child = spawn(process.execPath, [entry], {
    stdio: ['pipe', 'pipe', 'pipe'],
    env: process.env
  });

  let buffer = '';
  const pending = new Map();
  const received = new Map();

  child.stdout.setEncoding('utf8');
  child.stdout.on('data', chunk => {
    buffer += chunk;
    while (true) {
      const newline = buffer.indexOf('\n');
      if (newline < 0) break;
      const line = buffer.slice(0, newline).trim();
      buffer = buffer.slice(newline + 1);
      if (!line) continue;
      let message;
      try { message = JSON.parse(line); } catch { continue; }
      if (message.id === undefined || message.id === null) continue;
      const waiter = pending.get(message.id);
      if (waiter) {
        clearTimeout(waiter.timer);
        pending.delete(message.id);
        waiter.resolve(message);
      } else {
        received.set(message.id, message);
      }
    }
  });

  child.stderr.setEncoding('utf8');
  let stderr = '';
  child.stderr.on('data', chunk => { stderr = (stderr + chunk).slice(-4000); });

  function waitFor(id) {
    if (received.has(id)) {
      const message = received.get(id);
      received.delete(id);
      return Promise.resolve(message);
    }
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        reject(new Error('Timed out waiting for MCP response ' + id + '. stderr: ' + stderr));
      }, 8000);
      pending.set(id, { resolve, reject, timer });
    });
  }

  function request(id, method, params = {}) {
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
    return waitFor(id);
  }

  function notify(method, params = {}) {
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n');
  }

  return { child, request, notify, stderr: () => stderr };
}

test('starts the stdio server, completes MCP initialize and registers all read-only tools', async () => {
  const client = startStdioServer();
  try {
    const initialized = await client.request(1, 'initialize', {
      protocolVersion: '2025-11-25',
      capabilities: {},
      clientInfo: { name: 'universal-skills-mcp-smoke-test', version: '1.0.0' }
    });

    assert.equal(initialized.error, undefined, JSON.stringify(initialized));
    assert.ok(initialized.result?.serverInfo?.name);
    assert.ok(initialized.result?.capabilities?.tools);

    client.notify('notifications/initialized');
    const listed = await client.request(2, 'tools/list');
    assert.equal(listed.error, undefined, JSON.stringify(listed));
    const names = listed.result.tools.map(tool => tool.name).sort();
    assert.deepEqual(names, [...expectedTools].sort());
    assert.ok(listed.result.tools.every(tool => tool.annotations?.readOnlyHint === true));
  } finally {
    for (const waiter of []) clearTimeout(waiter.timer);
    client.child.kill('SIGTERM');
  }
});
