// Walk a project and find every reference to a supported Apify Actor: "owner/name", "owner~name", Store and
// API URLs, and immutable Actor IDs (n8n and Make store those). Also reads the rival input options written
// next to each reference, so add-ons can be priced and unsupported options flagged.
import { lstatSync, readdirSync, readFileSync } from 'node:fs';
import { join, relative, sep, extname, basename } from 'node:path';
import { RIVALS, OURS, OURS_BY_ID, findRival, pairOf, rivalInputProps } from './catalog.mjs';

export const SKIP_DIRS = new Set([
  'node_modules', '.git', '.hg', '.svn', '__pycache__', '.venv', 'venv', '.tox', '.mypy_cache', '.pytest_cache',
  '.ruff_cache',
]);
export const COMPAT_FILES = new Set(['preternix_compat.mjs', 'preternix_compat.py']);
const MAX_BYTES = 5 * 1024 * 1024;

const KINDS = {
  '.js': 'javascript', '.mjs': 'javascript', '.cjs': 'javascript', '.jsx': 'javascript',
  '.ts': 'typescript', '.tsx': 'typescript', '.mts': 'typescript', '.cts': 'typescript',
  '.py': 'python', '.ipynb': 'notebook', '.json': 'json', '.jsonc': 'json',
  '.yaml': 'yaml', '.yml': 'yaml', '.toml': 'toml', '.ini': 'config', '.cfg': 'config', '.conf': 'config',
  '.env': 'env', '.sh': 'shell', '.bash': 'shell', '.zsh': 'shell',
};

/** The kind of a file by name, or null when it is not scanned. */
export function fileKind(name) {
  // Backups and half-written files from a migrate run are never scanned or rewritten.
  if (name.endsWith('.bak') || name.endsWith('.preternix-tmp')) return null;
  if (name === '.env' || name.startsWith('.env.')) return 'env';
  return KINDS[extname(name).toLowerCase()] ?? null;
}

/** n8n workflow, Make blueprint or plain JSON. */
export function jsonKind(text) {
  let doc;
  try { doc = JSON.parse(text); } catch { return 'json'; }
  if (doc && typeof doc === 'object' && !Array.isArray(doc)) {
    if (Array.isArray(doc.nodes) && doc.connections && typeof doc.connections === 'object') return 'n8n';
    if (Array.isArray(doc.flow) && doc.metadata && typeof doc.metadata === 'object') return 'make';
  }
  return 'json';
}

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\/-]/g, '\\$&');

function slugAlternatives() {
  const slugs = [...RIVALS.map((r) => r.rival), ...OURS.keys()];
  return slugs
    .sort((a, b) => b.length - a.length || (a < b ? -1 : 1))
    .map((s) => { const [o, n] = s.split('/'); return `${esc(o)}[/~]${esc(n)}`; });
}

// Before the match: a non-name character, or one of the Apify URL prefixes.
const BEFORE = '(?:(?<![A-Za-z0-9_.@/~-])|(?<=apify\\.com/)|(?<=acts/)|(?<=actors/))';
const AFTER = '(?![A-Za-z0-9_-]|\\.[A-Za-z0-9])';
export const SLUG_SOURCE = `${BEFORE}(?:${slugAlternatives().join('|')}|deepmine[/~][A-Za-z0-9][A-Za-z0-9-]*)${AFTER}`;
const ids = [...RIVALS.map((r) => r.rivalId), ...OURS.values()].sort();
export const ID_SOURCE = `(?<![A-Za-z0-9])(?:${ids.join('|')})(?![A-Za-z0-9])`;

/** Where a reference sits decides how it is rewritten: Store pages and MCP tool lists need owner/name. */
export function contextOf(line, start) {
  const before = line.slice(0, start);
  if (/acts\/$/i.test(before)) return 'rest';
  if (/console\.apify\.com\/(actors\/)?$/i.test(before) || /actors\/$/i.test(before)) return 'console';
  if (/mcp\.apify\.com/i.test(line)) return 'mcp';
  if (/apify\.com\/$/i.test(before) && !/(api|console)\.apify\.com\/$/i.test(before)) return 'store-url';
  return 'code';
}

function referenceAt(text, kind) {
  const isId = !/[/~]/.test(text);
  if (isId) {
    const rival = findRival(text);
    if (rival) return { status: 'supported', form: 'id', entry: rival };
    return { status: 'preternix-id', form: 'id', ours: OURS_BY_ID.get(text) };
  }
  const form = text.includes('~') ? 'tilde' : 'slug';
  const rival = findRival(text);
  if (rival) return { status: 'supported', form, entry: rival };
  const slug = text.replace('~', '/').toLowerCase();
  if (OURS.has(slug)) return { status: 'preternix-slug', form, ours: slug };
  return { status: 'preternix-unknown', form, ours: slug };
}

// ------------------------------------------------------------------------------------- option detection

/** Read a literal value written after "key:" or "key=" on one line. */
export function parseValue(raw) {
  const v = raw.replace(/^\s+/, '');
  let m;
  if ((m = /^(true|True)(?![A-Za-z0-9_])/.exec(v))) return { kind: 'bool', value: true };
  if ((m = /^(false|False)(?![A-Za-z0-9_])/.exec(v))) return { kind: 'bool', value: false };
  if ((m = /^(null|None|undefined)(?![A-Za-z0-9_])/.exec(v))) return { kind: 'null', value: null };
  if ((m = /^-?\d+(\.\d+)?(?![A-Za-z0-9_.])/.exec(v))) return { kind: 'number', value: Number(m[0]) };
  if ((m = /^\\?(["'`])((?:(?!\\?\1).)*)\\?\1/.exec(v))) return { kind: 'string', value: m[2] };
  if (/^\[\s*\]/.test(v)) return { kind: 'list', value: [] };
  if (/^\[/.test(v)) return { kind: 'list', value: null };
  if (/^\{\s*\}/.test(v)) return { kind: 'object', value: {} };
  if (/^\{/.test(v)) return { kind: 'object', value: null };
  return { kind: 'expression', value: null };
}

/** true / false, or null when the value is not a literal. */
export function isOn(parsed, when = 'truthy', values = []) {
  switch (parsed.kind) {
    case 'bool': return parsed.value;
    case 'null': return false;
    case 'number': return parsed.value !== 0 && (when !== 'notIn' || !values.includes(parsed.value));
    case 'string': return parsed.value.trim() !== '' && (when !== 'notIn' || !values.includes(parsed.value));
    case 'list': return parsed.value === null;
    case 'object': return parsed.value === null;
    default: return null;
  }
}

/** For each rival input option: ok, rename, convert, left-out or note, with the reason. */
export function optionStatuses(rival) {
  const pair = pairOf(rival);
  const out = {};
  for (const key of pair.input.shared || []) out[key] = { status: 'ok' };
  for (const rule of pair.input.rules || []) {
    if (!rule.from || out[rule.from]) continue;
    if (rule.drop !== undefined) out[rule.from] = { status: 'left-out', reason: rule.drop };
    else if (rule.pass !== undefined) out[rule.from] = { status: 'note', reason: rule.pass };
    else if (rule.to !== rule.from && !rule.map && !rule.transform) out[rule.from] = { status: 'rename', to: rule.to, reason: `Write ${rule.to} instead of ${rule.from}.` };
    else out[rule.from] = { status: 'convert', to: rule.to, reason: `Becomes ${rule.to}${rule.map ? ' with new values' : ''}; toPreternixInput() converts it.` };
  }
  for (const key of Object.keys(rivalInputProps(rival))) {
    if (!out[key]) out[key] = { status: 'convert', reason: 'toPreternixInput() in preternix_compat converts this field.' };
  }
  return out;
}

function optionRegex(keys) {
  const alt = [...keys].sort((a, b) => b.length - a.length || (a < b ? -1 : 1)).map(esc).join('|');
  return new RegExp(`(?<![A-Za-z0-9_$])\\\\?["']?(${alt})\\\\?["']?\\s*(?::|=(?!=))([\\s\\S]*)$`, 'g');
}

/** 1-based column in Unicode code points (the same number Python reports). */
const col = (line, index) => [...line.slice(0, index)].length + 1;

// ------------------------------------------------------------------------------------------------ walk

export function listFiles(root) {
  const files = [];
  const walk = (dir) => {
    const entries = readdirSync(dir, { withFileTypes: true }).map((e) => e.name).sort();
    for (const name of entries) {
      const full = join(dir, name);
      const st = lstatSync(full);
      if (st.isSymbolicLink()) continue;
      if (st.isDirectory()) { if (!SKIP_DIRS.has(name)) walk(full); continue; }
      if (!st.isFile() || st.size > MAX_BYTES || COMPAT_FILES.has(name) || !fileKind(name)) continue;
      files.push(full);
    }
  };
  walk(root);
  return files.map((f) => ({ full: f, rel: relative(root, f).split(sep).join('/') }))
    .sort((a, b) => (a.rel < b.rel ? -1 : a.rel > b.rel ? 1 : 0));
}

export function readText(full) {
  const buf = readFileSync(full);
  if (buf.subarray(0, 8192).includes(0)) return null;
  // ignoreBOM keeps a byte order mark in the text, so a rewrite writes it back unchanged.
  try { return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(buf); } catch { return null; }
}

/** Scan one file's text. Returns {kind, refs, options}. */
export function scanText(text, name, rel = name) {
  let kind = fileKind(name) ?? 'text';
  if (kind === 'json') kind = jsonKind(text);
  const refs = [];
  const lines = text.split('\n');
  const slugRe = new RegExp(SLUG_SOURCE, 'gi');
  const idRe = new RegExp(ID_SOURCE, 'g');
  lines.forEach((line, i) => {
    for (const re of [slugRe, idRe]) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(line))) {
        const ref = referenceAt(m[0], kind);
        refs.push({
          file: rel, line: i + 1, column: col(line, m.index), text: m[0], kind,
          context: contextOf(line, m.index), form: ref.form, status: ref.status,
          actor: ref.entry ? ref.entry.rival : null,
          target: ref.entry ? ref.entry.target : (OURS.has(ref.ours) ? ref.ours : null),
          targetId: ref.entry ? ref.entry.targetId : (OURS.get(ref.ours) ?? null),
        });
      }
    }
  });
  refs.sort((a, b) => a.line - b.line || a.column - b.column);

  const options = [];
  const rivals = [...new Set(refs.filter((r) => r.status === 'supported').map((r) => r.actor))].sort();
  for (const slug of rivals) {
    const rival = findRival(slug);
    const statuses = optionStatuses(rival);
    const re = optionRegex(Object.keys(statuses));
    lines.forEach((raw, i) => {
      // An option can sit after another one on the same line (one-line JSON bodies): resume after each key.
      const line = raw.endsWith('\r') ? raw.slice(0, -1) : raw;
      let pos = 0;
      while (pos <= line.length) {
        re.lastIndex = pos;
        const m = re.exec(line);
        if (!m) break;
        const key = m[1];
        const parsed = parseValue(m[2]);
        options.push({
          file: rel, line: i + 1, column: col(line, m.index), actor: slug, option: key,
          value: parsed.kind === 'expression' ? null : parsed.value, valueKind: parsed.kind,
          ...statuses[key],
        });
        pos = m.index + m[0].length - m[2].length;
      }
    });
  }
  options.sort((a, b) => a.line - b.line || a.column - b.column || (a.actor < b.actor ? -1 : 1));
  return { kind, refs, options };
}

/** Scan a project folder. Paths in the result are relative to root, with "/" separators. */
export function scanProject(root) {
  const files = listFiles(root);
  const result = { root, filesScanned: 0, files: [], references: [], options: [] };
  for (const { full, rel } of files) {
    const text = readText(full);
    if (text === null) continue;
    result.filesScanned += 1;
    const { kind, refs, options } = scanText(text, basename(full), rel);
    if (refs.length) result.files.push({ file: rel, kind, references: refs.length });
    result.references.push(...refs);
    result.options.push(...options);
  }
  return result;
}

export function summarize(scan) {
  const rivals = {};
  for (const r of scan.references) {
    if (r.status !== 'supported') continue;
    rivals[r.actor] ??= { actor: r.actor, target: r.target, targetId: r.targetId, references: 0, files: new Set() };
    rivals[r.actor].references += 1;
    rivals[r.actor].files.add(r.file);
  }
  return Object.values(rivals)
    .map((x) => ({ ...x, files: x.files.size }))
    .sort((a, b) => (a.actor < b.actor ? -1 : 1));
}
