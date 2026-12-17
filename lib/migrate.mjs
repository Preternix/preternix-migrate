// Rewrite Actor references to Preternix immutable Actor IDs. Dry run by default; --apply writes files
// atomically and keeps a .bak copy of each original. Running it twice changes nothing the second time.
import { copyFileSync, existsSync, readFileSync, renameSync, statSync, writeFileSync, chmodSync } from 'node:fs';
import { join, dirname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { listFiles, readText, scanText } from './scan.mjs';
import { RIVALS } from './catalog.mjs';

const COMPAT_DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'compat');
const PY_KINDS = new Set(['python', 'notebook']);
const JS_KINDS = new Set(['javascript', 'typescript']);

/** The text a reference becomes, or null when it stays as it is. */
export function replacementFor(ref, idStyle = 'id') {
  const slugForm = ref.context === 'store-url' || ref.context === 'mcp';
  if (ref.status === 'supported') {
    if (slugForm || idStyle === 'slug') {
      const sep = ref.form === 'tilde' && !slugForm ? '~' : '/';
      return ref.target.replace('/', sep);
    }
    return ref.targetId;
  }
  if (ref.status === 'preternix-slug' && !slugForm && idStyle === 'id') return ref.targetId;
  return null;
}

/** Apply the edits for one file's text. Returns {text, edits}. */
export function rewriteText(text, name, rel, idStyle = 'id') {
  const { kind, refs, options } = scanText(text, name, rel);
  const lines = text.split('\n');
  const edits = [];
  const byLine = new Map();
  for (const ref of refs) {
    const to = replacementFor(ref, idStyle);
    if (to === null || to === ref.text) continue;
    (byLine.get(ref.line) ?? byLine.set(ref.line, []).get(ref.line)).push({ ref, to });
  }
  for (const [lineNo, list] of byLine) {
    let line = lines[lineNo - 1];
    const before = line;
    // Right to left so earlier columns stay valid. Columns are code points; convert to string offsets.
    const chars = [...line];
    const lineEdits = [];
    for (const { ref, to } of [...list].sort((a, b) => b.ref.column - a.ref.column)) {
      chars.splice(ref.column - 1, [...ref.text].length, ...to);
      lineEdits.push({ file: rel, line: lineNo, column: ref.column, from: ref.text, to, actor: ref.actor, status: ref.status, context: ref.context });
    }
    line = chars.join('');
    lines[lineNo - 1] = line;
    for (const e of lineEdits) edits.push({ ...e, before, after: line });
  }
  edits.sort((a, b) => a.line - b.line || a.column - b.column);
  return { kind, text: lines.join('\n'), edits, refs, options };
}

function compatLanguages(found, choice) {
  if (choice === 'none') return [];
  if (choice === 'js') return ['mjs'];
  if (choice === 'py') return ['py'];
  if (choice === 'both') return ['mjs', 'py'];
  const langs = [];
  if (found.some((k) => JS_KINDS.has(k))) langs.push('mjs');
  if (found.some((k) => PY_KINDS.has(k))) langs.push('py');
  return langs.length ? langs : ['mjs', 'py'];
}

function writeAtomic(path, text) {
  const tmp = join(dirname(path), `.${basename(path)}.preternix-tmp`);
  writeFileSync(tmp, text, 'utf8');
  try { chmodSync(tmp, statSync(path).mode & 0o7777); } catch { /* new file: keep default mode */ }
  renameSync(tmp, path);
}

/**
 * options: {apply, backup (default true), idStyle "id"|"slug", compat "auto"|"js"|"py"|"both"|"none",
 * compatDir, forceCompat}
 */
export function migrateProject(root, options = {}) {
  const apply = options.apply === true;
  const backup = options.backup !== false;
  const idStyle = options.idStyle ?? 'id';
  if (!['id', 'slug'].includes(idStyle)) throw new Error('--id-style must be id or slug.');
  const result = { root, mode: apply ? 'apply' : 'dry-run', idStyle, files: [], options: [], compat: [], backups: [], unknownPreternix: [] };
  const kindsWithRivals = [];
  for (const { full, rel } of listFiles(root)) {
    const text = readText(full);
    if (text === null) continue;
    const out = rewriteText(text, basename(full), rel, idStyle);
    result.options.push(...out.options.filter((o) => o.status !== 'ok'));
    for (const r of out.refs) if (r.status === 'preternix-unknown') result.unknownPreternix.push({ file: rel, line: r.line, text: r.text });
    if (out.refs.some((r) => r.status === 'supported')) kindsWithRivals.push(out.kind);
    if (!out.edits.length) continue;
    result.files.push({ file: rel, kind: out.kind, edits: out.edits });
    if (apply) {
      const bak = `${full}.bak`;
      if (backup && !existsSync(bak)) { copyFileSync(full, bak); result.backups.push(`${rel}.bak`); }
      writeAtomic(full, out.text);
    }
  }
  const compatDir = options.compatDir ?? root;
  const choice = options.compat ?? 'auto';
  let langs = compatLanguages(kindsWithRivals, choice);
  // Already migrated: no references left, so only look after the compat files that are already there.
  if (!kindsWithRivals.length && choice === 'auto') langs = ['mjs', 'py'].filter((ext) => existsSync(join(compatDir, `preternix_compat.${ext}`)));
  for (const ext of langs) {
    const name = `preternix_compat.${ext}`;
    const source = readFileSync(join(COMPAT_DIR, name), 'utf8');
    const dest = join(compatDir, name);
    let action;
    if (!existsSync(dest)) action = 'create';
    else if (readFileSync(dest, 'utf8') === source) action = 'unchanged';
    else action = options.forceCompat ? 'replace' : 'kept-yours';
    if (apply && (action === 'create' || action === 'replace')) writeAtomic(dest, source);
    result.compat.push({ file: name, action });
  }
  result.summary = {
    filesChanged: result.files.length,
    referencesRewritten: result.files.reduce((s, f) => s + f.edits.length, 0),
    actorsRewritten: [...new Set(result.files.flatMap((f) => f.edits.map((e) => e.actor)).filter(Boolean))].sort(),
    optionsNeedingEdits: result.options.filter((o) => o.status === 'rename').length,
    optionsConverted: result.options.filter((o) => o.status === 'convert').length,
    optionsLeftOut: result.options.filter((o) => o.status === 'left-out').length,
  };
  return result;
}

export function migrateText(result) {
  const out = [];
  const verb = result.mode === 'apply' ? 'Changed' : 'Would change';
  out.push(result.mode === 'apply' ? 'Preternix migrate: applied' : 'Preternix migrate: dry run (no files written; add --apply to write)');
  out.push(`Actor references become ${result.idStyle === 'id' ? 'immutable Actor IDs' : 'deepmine/<name> slugs'}; Store page links and MCP tool lists keep owner/name.`);
  out.push('');
  if (!result.files.length) out.push('Nothing to rewrite: no supported Actor references left.');
  for (const f of result.files) {
    out.push(`${f.file} (${f.kind})`);
    for (const e of f.edits) {
      const who = e.actor ? `${e.actor}` : 'deepmine slug';
      out.push(`  line ${e.line}: ${e.from} -> ${e.to}  [${who}, ${e.context}]`);
    }
  }
  const flagged = result.options.filter((o) => o.status !== 'ok');
  if (flagged.length) {
    out.push('');
    out.push('Input options to check (files are not edited for these):');
    for (const o of flagged) {
      const tag = { rename: 'RENAME', convert: 'CONVERT', 'left-out': 'LEFT OUT', note: 'NOTE' }[o.status];
      out.push(`  ${o.file}:${o.line} ${o.option} (${o.actor}) ${tag}: ${o.reason}`);
    }
  }
  if (result.unknownPreternix.length) {
    out.push('');
    out.push('deepmine/ references with no Actor ID on file (look the ID up in Apify Console):');
    for (const u of result.unknownPreternix) out.push(`  ${u.file}:${u.line} ${u.text}`);
  }
  if (result.compat.length) {
    out.push('');
    for (const c of result.compat) {
      const what = { create: result.mode === 'apply' ? 'written' : 'would be written', unchanged: 'already up to date', replace: result.mode === 'apply' ? 'replaced' : 'would be replaced', 'kept-yours': 'exists with your edits, kept (use --force-compat to replace)' }[c.action];
      out.push(`Output-column normalizer ${c.file}: ${what}.`);
    }
  }
  if (result.backups.length) out.push(`Backups: ${result.backups.length} .bak file${result.backups.length === 1 ? '' : 's'} next to the originals.`);
  const s = result.summary;
  out.push('');
  out.push(`${verb} ${s.referencesRewritten} reference${s.referencesRewritten === 1 ? '' : 's'} in ${s.filesChanged} file${s.filesChanged === 1 ? '' : 's'}. Options: ${s.optionsNeedingEdits} to rename, ${s.optionsConverted} converted by toPreternixInput(), ${s.optionsLeftOut} left out (reason shown).`);
  return out.join('\n') + '\n';
}

export function supportedCount() {
  return RIVALS.length;
}
