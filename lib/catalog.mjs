// Catalog of supported switches and exact money math. Reads data/catalog.json, data/live-snapshot.json and
// compat/pairs.json once. All prices are kept as integer nano-dollars (1e-9 USD) so Node.js and Python
// produce the same cents.
import { readFileSync } from 'node:fs';

const read = (rel) => JSON.parse(readFileSync(new URL(rel, import.meta.url), 'utf8'));

export const CATALOG = read('../data/catalog.json');
export const SNAPSHOT = read('../data/live-snapshot.json');
export const PAIRS = read('../compat/pairs.json');
export const VERSION = read('../package.json').version;

export const PLANS = {
  free: { tier: 'FREE', name: 'Free' },
  starter: { tier: 'BRONZE', name: 'Starter' },
  scale: { tier: 'SILVER', name: 'Scale' },
  business: { tier: 'GOLD', name: 'Business' },
};
const PLAN_ALIASES = { bronze: 'starter', silver: 'scale', gold: 'business' };

export function planOf(name) {
  const key = String(name ?? '').trim().toLowerCase();
  const plan = PLANS[PLAN_ALIASES[key] ?? key];
  if (!plan) throw new Error(`Unknown plan "${name}". Use free, starter, scale or business.`);
  return { key: PLAN_ALIASES[key] ?? key, ...plan };
}

export const RIVALS = CATALOG.rivals;
const BY_SLUG = new Map(RIVALS.map((r) => [r.rival, r]));
const BY_ID = new Map(RIVALS.map((r) => [r.rivalId, r]));
export const OURS = new Map();
for (const [slug, actor] of Object.entries(SNAPSHOT.actors)) {
  if (slug.startsWith('deepmine/')) OURS.set(slug, actor.id);
}
export const OURS_BY_ID = new Map([...OURS].map(([slug, id]) => [id, slug]));

/** "owner/name", "owner~name", an apify.com URL or an Actor ID, as the catalog entry (or null). */
export function findRival(ref) {
  if (typeof ref !== 'string') return null;
  let key = ref.trim().replace(/^https?:\/\/(www\.|console\.)?apify\.com\//i, '').replace(/^(actors|acts)\//i, '');
  key = key.replace(/[?#].*$/, '').replace(/\/+$/, '');
  if (BY_ID.has(key)) return BY_ID.get(key);
  return BY_SLUG.get(key.replace('~', '/').toLowerCase()) ?? null;
}

export function pairOf(rival) {
  return PAIRS.pairs[rival.pair];
}

export function rivalInputProps(rival) {
  return SNAPSHOT.actors[rival.rival].input.props;
}

// ------------------------------------------------------------------------------------------------ money

/** A decimal USD string such as "0.000525" as integer nano-dollars. */
export function toNano(text) {
  const s = String(text).trim();
  const m = /^(\d+)(?:\.(\d{1,9}))?$/.exec(s);
  if (!m) throw new Error(`Not a plain decimal price: ${text}`);
  return BigInt(m[1]) * 1_000_000_000n + BigInt((m[2] ?? '').padEnd(9, '0'));
}

export function eventNano(slug, event, tier) {
  const ev = SNAPSHOT.actors[slug].pricing.events[event];
  if (!ev) throw new Error(`${slug} has no ${event} event`);
  return toNano(ev.usd[tier]);
}

export function eventTitle(slug, event) {
  return SNAPSHOT.actors[slug].pricing.events[event].title;
}

/** Round non-negative nano-dollars half up to cents. */
export function nanoToCents(nano) {
  return (nano + 5_000_000n) / 10_000_000n;
}

const group = (digits) => digits.replace(/\B(?=(\d{3})+(?!\d))/g, ',');

export function fmtInt(n) {
  const s = String(n);
  return s.startsWith('-') ? `-${group(s.slice(1))}` : group(s);
}

export function fmtCents(cents) {
  const c = BigInt(cents);
  const neg = c < 0n;
  const a = neg ? -c : c;
  return `${neg ? '-' : ''}$${group(String(a / 100n))}.${String(a % 100n).padStart(2, '0')}`;
}

export function centsText(cents) {
  const c = BigInt(cents);
  const neg = c < 0n;
  const a = neg ? -c : c;
  return `${neg ? '-' : ''}${a / 100n}.${String(a % 100n).padStart(2, '0')}`;
}

/** Nano-dollars as "$0.525" (at least 2 decimals, trailing zeros trimmed). */
export function fmtNano(nano) {
  const n = BigInt(nano);
  const whole = n / 1_000_000_000n;
  let frac = String(n % 1_000_000_000n).padStart(9, '0').replace(/0+$/, '');
  if (frac.length < 2) frac = frac.padEnd(2, '0');
  return `$${group(String(whole))}.${frac}`;
}

/** num/den as a one-decimal text, rounded half up. */
export function ratioText(num, den) {
  if (den <= 0n) return null;
  const tenths = (BigInt(num) * 10n * 2n + BigInt(den)) / (2n * BigInt(den));
  return `${tenths / 10n}.${tenths % 10n}`;
}
