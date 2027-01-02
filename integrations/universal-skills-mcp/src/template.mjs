import { createHash } from 'node:crypto';

const sha256 = text => createHash('sha256').update(text, 'utf8').digest('hex');

export function parseTemplateSections(text) {
  if (typeof text !== 'string' || !text.trim()) {
    throw new Error('Universal Template content is empty or unavailable.');
  }

  const matches = [];
  let inFence = false;
  const lines = text.split(/\r?\n/);
  const newlineLength = text.includes('\r\n') ? 2 : 1;
  let offset = 0;
  for (let index = 0; index < lines.length; index++) {
    const line = lines[index];
    if (/^```/.test(line.trim())) {
      inFence = !inFence;
      offset += line.length + newlineLength;
      continue;
    }
    if (!inFence) {
      const match = /^##\s+(.+?)\s*$/.exec(line);
      if (match) matches.push({ index: offset, title: match[1].trim() });
    }
    offset += line.length + newlineLength;
  }
  if (!matches.length) {
    throw new Error('Universal Template contains no recognizable top-level sections.');
  }

  return matches.map((match, index) => {
    const start = match.index;
    const end = index + 1 < matches.length ? matches[index + 1].index : text.length;
    const heading = match.title;
    const numberMatch = /^(\d+(?:\.\d+)*)\.\s*(.+)$/.exec(heading);
    const sectionNumber = numberMatch?.[1] || null;
    const title = numberMatch?.[2] || heading;
    const content = text.slice(start, end).trim();
    return {
      heading,
      section_number: sectionNumber,
      title,
      content,
      content_sha256: sha256(content),
      classification: classifyTemplateSection(content)
    };
  });
}

function classifyTemplateSection(content) {
  const lower = content.toLowerCase();
  const mandatory = /\b(must|mandatory|required|shall|never|not permitted|non-negotiable)\b/i.test(lower);
  const recommendations = /\b(should|recommend|prefer|optional|consider)\b/i.test(lower);
  const examples = /```|starter|example|illustrative|template/i.test(lower);
  return {
    mandatory,
    recommendations,
    examples,
    historical: /\bhistorical\b|\blegacy\b/i.test(lower)
  };
}

export function readTemplateSection(text, section) {
  if (typeof section !== 'string' || !section.trim()) {
    throw new Error('Template section is required.');
  }
  const requested = section.trim();
  const sections = parseTemplateSections(text);
  const exact = sections.find(item =>
    item.section_number === requested ||
    item.heading.toLowerCase() === requested.toLowerCase() ||
    item.title.toLowerCase() === requested.toLowerCase()
  );
  if (!exact) {
    throw new Error('Unknown Universal Template section: ' + requested);
  }
  return exact;
}

export function searchTemplateSections(text, query = '', limit = 12, offset = 0) {
  const terms = String(query).toLowerCase().trim().split(/\s+/).filter(Boolean);
  const sections = parseTemplateSections(text);
  const matches = sections.map(section => {
    const haystack = (section.heading + '\n' + section.content).toLowerCase();
    let score = 0;
    for (const term of terms) {
      if (section.title.toLowerCase().includes(term)) score += 5;
      if (section.heading.toLowerCase().includes(term)) score += 3;
      if (haystack.includes(term)) score += 1;
    }
    return { section, score };
  }).filter(item => !terms.length || item.score > 0)
    .sort((a, b) => b.score - a.score || (a.section.section_number || '').localeCompare(b.section.section_number || '', undefined, { numeric: true }));

  const size = Math.max(1, Math.min(30, Number(limit) || 12));
  const start = Math.max(0, Math.min(200, Number(offset) || 0));
  const results = matches.slice(start, start + size).map(item => item.section);
  return {
    matching: 'Case-insensitive lexical matching; not semantic/vector search.',
    query,
    total_matches: matches.length,
    offset: start,
    limit: size,
    has_more: start + results.length < matches.length,
    results
  };
}

export function selectRelevantTemplateSections(text, taskSummary = '', skillNames = [], limit = 6) {
  const stopWords = new Set(['the', 'and', 'for', 'with', 'from', 'into', 'about', 'that', 'this', 'your', 'user']);
  const queryParts = [taskSummary, ...skillNames].join(' ').toLowerCase();
  const terms = queryParts.split(/[^a-z0-9]+/).filter(term => term.length > 2 && !stopWords.has(term));
  const query = [...new Set(terms)].slice(0, 20).join(' ');
  const found = searchTemplateSections(text, query, limit, 0);
  return found.results;
}
