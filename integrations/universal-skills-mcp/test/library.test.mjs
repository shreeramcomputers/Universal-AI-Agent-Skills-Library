import test from 'node:test';
import assert from 'node:assert/strict';
import {
  DOCS, REPO, assertSkillId, createLibrary, searchCatalogue, validateCatalogue
} from '../src/library.mjs';
import {
  parseTemplateSections,
  searchTemplateSections,
  readTemplateSection,
  selectRelevantTemplateSections
} from '../src/template.mjs';

const SHA = 'a'.repeat(40);
const catalogue = {
  library: 'Universal AI Agent Skills Library',
  version: '4.5.3',
  skill_count: 2,
  skills: [
    { name: 'mcp-and-api-integration', title: 'MCP and API Integration', category: 'developer-tools',
      description: 'Build MCP servers and safe API integrations.', path: 'skills/mcp-and-api-integration/SKILL.md' },
    { name: 'frontend-ui-engineering', title: 'Frontend UI Engineering', category: 'web-development',
      description: 'Build responsive accessible web interfaces.', path: 'skills/frontend-ui-engineering/SKILL.md' }
  ]
};

function fakeFetchFactory() {
  const requests = [];
  const files = new Map([
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/VERSION.json',
      JSON.stringify({ repository: REPO.fullName, version: '4.2.0', release_date: '2026-12-15',
        components: { ai_repository_context: '1.17.0', catalogue: '4.5.3', global_rules: '5.0.0', skill_rules: '5.6.0' } })],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/CATALOG.json', JSON.stringify(catalogue)],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/skills/mcp-and-api-integration/SKILL.md', '# MCP Skill\nFull body.'],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/skills/frontend-ui-engineering/SKILL.md', '# Frontend Skill\nFrontend body.'],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/GLOBAL_RULES.md', '# Global rules\n- Must preserve the trust boundary.\nRule A.'],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/SKILL_RULES.md', '# Skill rules\nRule B.'],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/docs/MCP_SERVER.md', '# MCP guide\nGuide body.'],
    ['https://raw.githubusercontent.com/' + REPO.owner + '/' + REPO.name + '/' + SHA + '/docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md',
      '# Universal Template\n\n## 4. Product architecture — one system, clean boundaries\nMandatory required server-side authorization.\n\n## 12. Security baseline — implement, verify and record\nRecommended rate limiting and mandatory SSRF controls.']
  ]);
  const fetcher = async url => {
    const key = String(url);
    requests.push(key);
    if (key === 'https://api.github.com/repos/' + REPO.fullName + '/commits/main') {
      return new Response(JSON.stringify({ sha: SHA, commit: { committer: { date: '2026-12-15T00:00:00Z' } } }), { status: 200 });
    }
    if (files.has(key)) return new Response(files.get(key), { status: 200 });
    return new Response('Not found', { status: 404 });
  };
  return { fetcher, requests };
}

test('accepts only safe lowercase Skill IDs and fixed repository metadata', () => {
  assert.equal(REPO.fullName, 'shreeramcomputers/Universal-AI-Agent-Skills-Library');
  assert.equal(assertSkillId('mcp-and-api-integration'), 'mcp-and-api-integration');
  assert.throws(() => assertSkillId('../secret'));
  assert.throws(() => assertSkillId('UpperCase'));
  assert.throws(() => assertSkillId('x'.repeat(65)));
  assert.equal(DOCS.mcp_server_guide, 'docs/MCP_SERVER.md');
});

test('rejects malformed, duplicate or path-manipulated catalogue entries', () => {
  assert.throws(() => validateCatalogue({ ...catalogue, skill_count: 7 }));
  assert.throws(() => validateCatalogue({ skill_count: 1, skills: [{ ...catalogue.skills[0], path: 'skills/../../private/SKILL.md' }] }));
  assert.throws(() => validateCatalogue({ skill_count: 2, skills: [catalogue.skills[0], catalogue.skills[0]] }));
});

test('performs bounded case-insensitive lexical search and category filtering', () => {
  const matches = searchCatalogue(catalogue.skills, 'MCP server');
  assert.equal(matches[0].name, 'mcp-and-api-integration');
  assert.equal(searchCatalogue(catalogue.skills, '', 'web-development').length, 1);
  assert.equal(searchCatalogue(catalogue.skills, 'not-a-real-topic').length, 0);
});

test('resolves live main once and pins metadata and search to that commit', async () => {
  const { fetcher, requests } = fakeFetchFactory();
  const library = createLibrary({ fetcher });
  const status = await library.status();
  assert.equal(status.commit_sha, SHA);
  assert.equal(status.repository_version, '4.2.0');
  assert.equal(status.skill_count, 2);
  assert.equal(status.content_pinned_to_commit, true);
  assert.ok(requests.some(url => url.endsWith('/commits/main')));
  assert.ok(requests.some(url => url.includes('/' + SHA + '/CATALOG.json')));
  const page = await library.search({ query: '', limit: 1, offset: 1 });
  assert.equal(page.total_matches, 2);
  assert.equal(page.results.length, 1);
  assert.equal(page.results[0].name, 'mcp-and-api-integration');
});

test('reads exact current catalogue Skill IDs and returns integrity metadata', async () => {
  const { fetcher } = fakeFetchFactory();
  const library = createLibrary({ fetcher });
  const skill = await library.readSkill({ name: 'mcp-and-api-integration' });
  assert.match(skill.content, /Full body/);
  assert.equal(skill.skill.path, 'skills/mcp-and-api-integration/SKILL.md');
  assert.match(skill.content_sha256, /^[a-f0-9]{64}$/);
  await assert.rejects(library.readSkill({ name: '../private' }), /exact lowercase Skill ID/);
  await assert.rejects(library.readSkill({ name: 'unknown-skill' }), /Unknown Skill ID/);
});

test('reads allowlisted documents and rejects arbitrary document paths', async () => {
  const { fetcher } = fakeFetchFactory();
  const library = createLibrary({ fetcher });
  const doc = await library.readDocument({ document: 'mcp_server_guide' });
  assert.match(doc.content, /Guide body/);
  await assert.rejects(library.readDocument({ document: '../../secrets' }), /Unknown document ID/);
});

test('assembles one commit-pinned context and refuses silent truncation', async () => {
  const { fetcher } = fakeFetchFactory();
  const library = createLibrary({ fetcher, maxChars: 500 });
  const bundle = await library.taskContext({ skillNames: ['mcp-and-api-integration'], additionalDocuments: ['mcp_server_guide'] });
  assert.equal(bundle.source.commit_sha, SHA);
  assert.equal(bundle.selected_skill_ids[0], 'mcp-and-api-integration');
  assert.match(bundle.documents.global_rules, /Rule A/);
  assert.match(bundle.documents.mcp_server_guide, /Guide body/);
  assert.match(bundle.skills['mcp-and-api-integration'], /Full body/);

  const limited = createLibrary({ fetcher, maxChars: 5 });
  await assert.rejects(limited.taskContext({ skillNames: ['mcp-and-api-integration'] }), /nothing was truncated/);
});

test('reports upstream errors without silently substituting stale content', async () => {
  let fail = false;
  const { fetcher: baseFetcher } = fakeFetchFactory();
  const fetcher = async (url, options) => {
    if (fail && String(url).endsWith('/commits/main')) return new Response('rate limited', { status: 429 });
    return baseFetcher(url, options);
  };
  const library = createLibrary({ fetcher, ttl: 0 });
  await library.status();
  fail = true;
  await assert.rejects(library.status(), /rate limit or access restriction/);
});

test('uses a fixed commit and does not resolve moving main', async () => {
  const { fetcher, requests } = fakeFetchFactory();
  const library = createLibrary({ fetcher, pinnedSha: SHA });
  const status = await library.status();
  assert.equal(status.source_mode, 'PINNED_COMMIT_READ_ONLY');
  assert.equal(status.commit_sha, SHA);
  assert.equal(status.branch, null);
  assert.equal(requests.some(url => url.endsWith('/commits/main')), false);
});

test('coalesces concurrent snapshot reads and rejects oversized files', async () => {
  const { fetcher, requests } = fakeFetchFactory();
  const library = createLibrary({ fetcher });
  await Promise.all([library.status(), library.status(), library.status()]);
  assert.equal(requests.filter(url => url.endsWith('/commits/main')).length, 1);
  const limited = createLibrary({ fetcher, maxBytes: 8 });
  await assert.rejects(limited.status(), /512 KiB safety limit/);
});

test('retrieves and searches bounded Universal Template sections', async () => {
  const { fetcher } = fakeFetchFactory();
  const library = createLibrary({ fetcher, pinnedSha: SHA });
  const section = await library.readTemplateSection({ section: '4' });
  assert.equal(section.section.section_number, '4');
  assert.equal(section.source.path, 'docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md');
  assert.match(section.section.content_sha256, /^[a-f0-9]{64}$/);
  await assert.rejects(library.readTemplateSection({ section: 'unknown-section' }), /Unknown Universal Template section/);

  const search = await library.searchTemplate({ query: 'SSRF', limit: 5 });
  assert.equal(search.matching, 'Case-insensitive lexical matching; not semantic/vector search.');
  assert.ok(search.results.some(item => item.section_number === '12'));
});

test('Template section parser ignores headings inside fenced examples', () => {
  const text = '## 1. One\ntext\n```md\n## Verdict\nexample\n```\n\n## 2. Two\nmore';
  const sections = parseTemplateSections(text);
  assert.deepEqual(sections.map(section => section.section_number), ['1', '2']);
});

test('adds relevant Template guidance and structured uncertainty to task context', async () => {
  const { fetcher } = fakeFetchFactory();
  const library = createLibrary({ fetcher, pinnedSha: SHA });
  const context = await library.taskContext({
    skillNames: ['mcp-and-api-integration'],
    taskSummary: 'Build a secure MCP API integration with SSRF controls',
    includeGlobalRules: true,
    includeSkillRules: true
  });
  assert.ok(context.task_summary);
  assert.ok(context.template_guidance.length);
  assert.ok(context.applicable_mandatory_rules.length);
  assert.ok(context.known_limitations.some(text => /lexical/i.test(text)));
  assert.ok(context.security_constraints.some(text => /untrusted/i.test(text)));
});
