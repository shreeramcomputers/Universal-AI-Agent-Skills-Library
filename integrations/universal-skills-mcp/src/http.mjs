import { timingSafeEqual } from 'node:crypto';
import { createMcpExpressApp } from '@modelcontextprotocol/express';
import { toNodeHandler } from '@modelcontextprotocol/node';
import { createMcpHandler } from '@modelcontextprotocol/server';
import { createSkillsMcpServer } from './server.mjs';

const host = process.env.MCP_HOST?.trim() || '127.0.0.1';
const port = Number(process.env.MCP_PORT || 3333);
const allowedHosts = (process.env.MCP_ALLOWED_HOSTS || '').split(',').map(v => v.trim().toLowerCase()).filter(Boolean);
const token = process.env.MCP_HTTP_BEARER_TOKEN || '';
const loopback = ['127.0.0.1', '::1', 'localhost'].includes(host);

if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('MCP_PORT must be between 1 and 65535.');
if (!loopback && !allowedHosts.length) throw new Error('Remote binding requires explicit MCP_ALLOWED_HOSTS entries.');
if (!loopback && token.length < 32) throw new Error('Remote binding requires MCP_HTTP_BEARER_TOKEN with at least 32 characters.');
if (allowedHosts.some(v => !/^(?:[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?|\[[0-9a-f:]+\])$/.test(v) || v.includes('..'))) {
  throw new Error('MCP_ALLOWED_HOSTS contains an invalid host. Wildcards are not allowed.');
}

const app = createMcpExpressApp({ host, allowedHosts: allowedHosts.length ? allowedHosts : undefined, jsonLimit: '256kb' });
app.disable('x-powered-by');
app.use((_req, res, next) => { res.setHeader('Cache-Control', 'no-store'); next(); });
const nodeHandler = toNodeHandler(createMcpHandler(() => createSkillsMcpServer()));
const buckets = new Map();
const windowMs = 60_000;
const maxRequests = 90;
const maxBuckets = 2_000;

function rateLimit(req, res, next) {
  const key = req.socket.remoteAddress || 'unknown';
  const now = Date.now();
  let bucket = buckets.get(key);
  if (!bucket || now - bucket.startedAt >= windowMs) bucket = { startedAt: now, count: 0 };
  bucket.count += 1;
  buckets.set(key, bucket);
  if (buckets.size > maxBuckets) {
    for (const [ip, value] of buckets) {
      if (now - value.startedAt >= windowMs) buckets.delete(ip);
      if (buckets.size <= maxBuckets) break;
    }
    while (buckets.size > maxBuckets) buckets.delete(buckets.keys().next().value);
  }
  if (bucket.count > maxRequests) {
    res.setHeader('Retry-After', '60');
    return res.status(429).json({ error: 'Rate limit exceeded. Retry after 60 seconds.' });
  }
  return next();
}

function tokenMatches(received, expected) {
  const a = Buffer.from(received, 'utf8');
  const b = Buffer.from(expected, 'utf8');
  return a.length === b.length && timingSafeEqual(a, b);
}

function authenticate(req, res, next) {
  if (!token) return next();
  const match = /^Bearer ([^\s]+)$/i.exec(req.get('authorization') || '');
  if (!match || !tokenMatches(match[1], token)) return res.status(401).json({ error: 'Valid bearer authentication is required.' });
  return next();
}

app.get('/healthz', (_req, res) => res.json({
  status: 'ok',
  service: 'universal-ai-agent-skills-library-mcp',
  mode: 'read-only'
}));
app.all('/mcp', rateLimit, authenticate, (req, res, next) => {
  try {
    Promise.resolve(nodeHandler(req, res, req.body)).catch(next);
  } catch (error) {
    next(error);
  }
});
app.use((error, _req, res, next) => {
  if (res.headersSent) return next(error);
  return res.status(500).json({ error: 'MCP request failed.' });
});
app.use((_req, res) => res.status(404).json({ error: 'Not found.' }));

app.listen(port, host, () => {
  console.error('Universal Skills MCP HTTP endpoint listening on ' + host + ':' + port + '/mcp');
  console.error('Allowed hosts: ' + (loopback ? 'localhost only' : allowedHosts.join(', ')));
  console.error('Bearer authentication: ' + (token ? 'enabled' : 'disabled (loopback only)'));
});
