// Command line: scan, estimate, migrate and list. Same commands, flags and output as preternix_migrate.py.
import { statSync } from 'node:fs';
import { resolve } from 'node:path';
import { RIVALS, SNAPSHOT, VERSION, eventNano, fmtNano } from './catalog.mjs';
import { scanProject, summarize } from './scan.mjs';
import { estimate, toJson, toText, ENTERPRISE } from './estimate.mjs';
import { migrateProject, migrateText } from './migrate.mjs';

export const HELP = `preternix-migrate ${VERSION}: scan, estimate and preview changes to Apify Actor references.

Usage:
  preternix-migrate scan <dir> [--json]
  preternix-migrate estimate [<dir>] [--actor <owner/name>]... [--monthly-rows N] [--plan free|starter|scale|business]
                    [--addons like-for-like|none|auto|<event,event>] [--runs-per-month N] [--json]
  preternix-migrate migrate <dir> [--dry-run | --apply] [--no-backup] [--id-style id|slug]
                    [--compat auto|js|py|both|none] [--compat-dir <dir>] [--force-compat] [--check] [--json]
  preternix-migrate list [--json]

scan      Find supported Actor references (owner/name, owner~name, URLs and Actor IDs) with file:line.
estimate  Compare bundled Apify Store prices for your Actors and Preternix, including add-ons and
          start fees. Defaults: 100,000 rows per Actor, Business plan, 30 runs, like-for-like add-ons
          (auto when you pass a folder: the add-ons your code turns on).
migrate   Dry run by default. --apply rewrites references to immutable Preternix Actor IDs (a .bak copy of
          each changed file is kept unless --no-backup) and writes the preternix_compat output-column
          normalizer. --check exits with code 1 when changes are pending.
list      Every supported Actor with its Preternix drop-in, Actor IDs and snapshot prices.

Nothing is sent anywhere: every command runs offline on the bundled price snapshot.
High volume or custom terms: ${ENTERPRISE}
`;

const BOOL_FLAGS = new Set(['--json', '--dry-run', '--apply', '--no-backup', '--force-compat', '--check', '--help', '-h', '--version']);
const VALUE_FLAGS = new Set(['--actor', '--monthly-rows', '--plan', '--addons', '--runs-per-month', '--id-style', '--compat', '--compat-dir']);

export function parseArgs(argv) {
  const args = { _: [], actor: [] };
  for (let i = 0; i < argv.length; i += 1) {
    let a = argv[i];
    let inline = null;
    if (a.startsWith('--') && a.includes('=')) { inline = a.slice(a.indexOf('=') + 1); a = a.slice(0, a.indexOf('=')); }
    if (BOOL_FLAGS.has(a)) {
      if (inline !== null) throw new Error(`${a} does not take a value. Omit the flag to leave it off.`);
      args[a.replace(/^-+/, '')] = true;
      continue;
    }
    if (VALUE_FLAGS.has(a)) {
      const v = inline ?? argv[i += 1];
      if (!v?.trim() || (inline === null && v.startsWith('--'))) throw new Error(`${a} needs a value.`);
      if (a === '--actor') args.actor.push(v); else args[a.slice(2)] = v;
      continue;
    }
    if (a.startsWith('-') && a !== '-') throw new Error(`Unknown option ${a}. Run preternix-migrate --help.`);
    args._.push(a);
  }
  if (args._.length > 2) throw new Error('Pass one project folder. Quote paths that contain spaces.');
  if (args.apply && args.check) throw new Error('Remove --apply to check changes without writing files.');
  return args;
}

function wholeNumber(text, flag) {
  const t = String(text).replace(/[_,]/g, '');
  if (!/^\d+$/.test(t)) throw new Error(`${flag} must be a whole number, for example 100000.`);
  return Number(t);
}

function dirArg(args, required) {
  const dir = args._[1];
  if (!dir) { if (required) throw new Error(`${args._[0]} needs a folder, for example: preternix-migrate ${args._[0]} .`); return null; }
  let st;
  try { st = statSync(dir); } catch { throw new Error(`Folder not found: ${dir}`); }
  if (!st.isDirectory()) throw new Error(`Not a folder: ${dir}`);
  return resolve(dir);
}

const json = (obj) => `${JSON.stringify(obj, (_, v) => (typeof v === 'bigint' ? String(v) : v), 2)}\n`;

function scanJson(scan) {
  return {
    tool: 'preternix-migrate',
    filesScanned: scan.filesScanned,
    actors: summarize(scan),
    references: scan.references.map(({ file, line, column, text, kind, context, form, status, actor, target, targetId }) => ({ file, line, column, text, kind, context, form, status, actor, target, targetId })),
    options: scan.options,
  };
}

function scanText(scan) {
  const out = [];
  const rivals = scan.references.filter((r) => r.status === 'supported');
  const ours = scan.references.filter((r) => r.status !== 'supported');
  out.push(`Scanned ${scan.filesScanned} file${scan.filesScanned === 1 ? '' : 's'}: ${rivals.length} reference${rivals.length === 1 ? '' : 's'} to ${summarize(scan).length} supported Actor${summarize(scan).length === 1 ? '' : 's'}.`);
  out.push('');
  for (const r of scan.references) {
    const who = r.status === 'supported' ? `${r.actor} -> ${r.target} (${r.targetId})`
      : r.status === 'preternix-slug' ? `Preternix slug, rename-proof ID is ${r.targetId}`
        : r.status === 'preternix-id' ? 'Preternix Actor ID, already rename-proof'
          : 'deepmine/ Actor with no ID on file';
    out.push(`${r.file}:${r.line}:${r.column}  ${r.text}  [${r.kind}, ${r.context}]  ${who}`);
  }
  if (ours.length && !rivals.length) out.push('');
  const flagged = scan.options.filter((o) => o.status !== 'ok');
  if (flagged.length) {
    out.push('');
    out.push('Input options that change on Preternix:');
    for (const o of flagged) out.push(`  ${o.file}:${o.line} ${o.option} (${o.actor}) ${o.status}: ${o.reason}`);
  }
  out.push('');
  out.push(rivals.length ? 'Next: preternix-migrate estimate <dir> to price the switch, then preternix-migrate migrate <dir> for a dry run.'
    : 'No supported Actor references found.');
  return out.join('\n') + '\n';
}

function listRows() {
  return RIVALS.map((r) => ({
    platform: r.platform,
    current: r.rival,
    currentId: r.rivalId,
    preternix: r.target,
    preternixId: r.targetId,
    currentPer1k: { free: fmtNano(eventNano(r.rival, r.rivalPrimaryEvent, 'FREE') * 1000n / BigInt(r.rivalRowsPerUnit)), business: fmtNano(eventNano(r.rival, r.rivalPrimaryEvent, 'GOLD') * 1000n / BigInt(r.rivalRowsPerUnit)) },
    preternixPer1k: { free: fmtNano(eventNano(r.target, 'apify-default-dataset-item', 'FREE') * 1000n), business: fmtNano(eventNano(r.target, 'apify-default-dataset-item', 'GOLD') * 1000n) },
    per: r.noun,
  }));
}

function listText() {
  const out = [`${RIVALS.length} supported Actors. Base price per 1,000 ${'rows'}, Free / Business, read ${SNAPSHOT.fetchedAt.slice(0, 10)}:`, ''];
  for (const r of listRows()) {
    out.push(`${r.platform}: ${r.current} (${r.currentId}) -> ${r.preternix} (${r.preternixId})`);
    out.push(`  now ${r.currentPer1k.free} / ${r.currentPer1k.business}, Preternix ${r.preternixPer1k.free} / ${r.preternixPer1k.business} per 1,000 ${r.per}s`);
  }
  out.push('');
  out.push('Add-ons are priced by preternix-migrate estimate.');
  return out.join('\n') + '\n';
}

/** Run the CLI. Returns {code, stdout, stderr} so tests can call it without a child process. */
export function run(argv) {
  let args;
  try { args = parseArgs(argv); } catch (e) { return { code: 2, stdout: '', stderr: `${e.message}\n` }; }
  if (args.version) return { code: 0, stdout: `${VERSION}\n`, stderr: '' };
  const cmd = args._[0];
  if (!cmd || args.help || args.h) return { code: cmd || args.help || args.h ? 0 : 2, stdout: HELP, stderr: '' };
  try {
    if (cmd === 'scan') {
      const scan = scanProject(dirArg(args, true));
      return { code: 0, stdout: args.json ? json(scanJson(scan)) : scanText(scan), stderr: '' };
    }
    if (cmd === 'estimate') {
      const dir = dirArg(args, false);
      const scan = dir ? scanProject(dir) : null;
      if (scan && !args.actor.length && !scan.references.some((r) => r.status === 'supported')) {
        return { code: 0, stdout: args.json ? json({ tool: 'preternix-migrate', actors: [], note: 'No supported Actor references found.' }) : 'No supported Actor references found, so there is nothing to price.\n', stderr: '' };
      }
      const result = estimate({
        rivals: args.actor,
        monthlyRows: args['monthly-rows'] === undefined ? 100000 : wholeNumber(args['monthly-rows'], '--monthly-rows'),
        plan: args.plan ?? 'business',
        addons: args.addons,
        runsPerMonth: args['runs-per-month'] === undefined ? 30 : wholeNumber(args['runs-per-month'], '--runs-per-month'),
        scan,
      });
      return { code: 0, stdout: args.json ? json(toJson(result)) : toText(result), stderr: '' };
    }
    if (cmd === 'migrate') {
      if (args.apply && args['dry-run']) throw new Error('Pick one: --dry-run or --apply.');
      const compat = args.compat ?? 'auto';
      if (!['auto', 'js', 'py', 'both', 'none'].includes(compat)) throw new Error('--compat must be auto, js, py, both or none.');
      const result = migrateProject(dirArg(args, true), {
        apply: args.apply === true,
        backup: !args['no-backup'],
        idStyle: args['id-style'] ?? 'id',
        compat,
        compatDir: args['compat-dir'] ? resolve(args['compat-dir']) : undefined,
        forceCompat: args['force-compat'] === true,
      });
      const pending = result.mode === 'dry-run' && (result.files.length > 0 || result.compat.some((c) => c.action === 'create' || c.action === 'replace'));
      const body = args.json ? json({ tool: 'preternix-migrate', ...result, root: undefined }) : migrateText(result);
      return { code: args.check && pending ? 1 : 0, stdout: body, stderr: '' };
    }
    if (cmd === 'list') {
      return { code: 0, stdout: args.json ? json({ tool: 'preternix-migrate', pricesCheckedAt: SNAPSHOT.fetchedAt, actors: listRows() }) : listText(), stderr: '' };
    }
    return { code: 2, stdout: '', stderr: `Unknown command "${cmd}". Run preternix-migrate --help.\n` };
  } catch (e) {
    return { code: 1, stdout: '', stderr: `${e.message}\n` };
  }
}
