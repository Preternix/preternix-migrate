// Shared test helpers: copy the sample project to a temp folder and add the files a scan must skip.
import { cpSync, mkdtempSync, mkdirSync, writeFileSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, relative, sep } from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

export const ROOT = fileURLToPath(new URL('..', import.meta.url));
export const SAMPLE = join(ROOT, 'tests', 'fixtures', 'sample-project');

/** A fresh copy of the sample project, plus decoys that must never be scanned or rewritten. */
export function sampleCopy() {
  const dir = mkdtempSync(join(tmpdir(), 'preternix-migrate-'));
  cpSync(SAMPLE, dir, { recursive: true });
  mkdirSync(join(dir, 'node_modules', 'apify-sample'), { recursive: true });
  writeFileSync(join(dir, 'node_modules', 'apify-sample', 'index.js'), "export const A = 'apify/instagram-scraper';\n");
  mkdirSync(join(dir, '.git'), { recursive: true });
  writeFileSync(join(dir, '.git', 'config'), '[remote] url = clockworks/tiktok-scraper\n');
  mkdirSync(join(dir, 'assets'), { recursive: true });
  writeFileSync(join(dir, 'assets', 'logo.json'), Buffer.from([0x7b, 0x00, 0x61, 0x70, 0x69, 0x66, 0x79, 0x7d]));
  return dir;
}

/** path -> sha256 of every file under dir (to prove a dry run writes nothing). */
export function treeHash(dir) {
  const out = {};
  const walk = (d) => {
    for (const name of readdirSync(d).sort()) {
      const full = join(d, name);
      if (statSync(full).isDirectory()) walk(full);
      else out[relative(dir, full).split(sep).join('/')] = createHash('sha256').update(readFileSync(full)).digest('hex');
    }
  };
  walk(dir);
  return out;
}

export const readJson = (rel) => JSON.parse(readFileSync(join(ROOT, rel), 'utf8'));
