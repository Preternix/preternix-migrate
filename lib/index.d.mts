/** A location in a scanned project. Lines and Unicode character columns start at one. */
export interface Location { file: string; line: number; column: number }
export interface Reference extends Location {
  text: string;
  kind: string;
  context: 'rest' | 'console' | 'mcp' | 'store-url' | 'code';
  form: 'id' | 'slug' | 'tilde';
  status: 'supported' | 'preternix-id' | 'preternix-slug' | 'preternix-unknown';
  actor: string | null;
  target: string | null;
  targetId: string | null;
}
export interface InputOption extends Location {
  actor: string;
  option: string;
  value: unknown;
  valueKind: 'string' | 'number' | 'bool' | 'null' | 'list' | 'object' | 'expression';
  status: 'ok' | 'rename' | 'convert' | 'left-out' | 'note';
  reason?: string;
  to?: string;
}
export interface FileScan { kind: string; refs: Reference[]; options: InputOption[] }
export interface Scan {
  root: string;
  filesScanned: number;
  files: {file: string; kind: string; references: number}[];
  references: Reference[];
  options: InputOption[];
}
export function scanText(text: string, name: string, rel?: string): FileScan;
export function scanProject(root: string): Scan;
export function summarize(scan: Scan): {
  actor: string; target: string; targetId: string; references: number; files: number;
}[];

export type IdStyle = 'id' | 'slug';
export interface Edit extends Location, Pick<Reference, 'actor' | 'context' | 'status'> {
  from: string; to: string; before: string; after: string;
}
export interface Migration {
  root: string;
  mode: 'apply' | 'dry-run';
  idStyle: IdStyle;
  files: {file: string; kind: string; edits: Edit[]}[];
  options: InputOption[];
  compat: {file: string; action: 'create' | 'replace' | 'unchanged' | 'kept-yours'}[];
  backups: string[];
  unknownPreternix: {file: string; line: number; text: string}[];
  summary: {
    filesChanged: number; referencesRewritten: number; actorsRewritten: string[];
    optionsNeedingEdits: number; optionsConverted: number; optionsLeftOut: number;
  };
}
export function replacementFor(ref: Reference, idStyle?: IdStyle): string | null;
export function rewriteText(text: string, name: string, rel?: string, idStyle?: IdStyle): FileScan & {
  text: string; edits: Edit[];
};
/** Preview by default. Set apply to true to write source files and requested compatibility helpers. */
export function migrateProject(root: string, options?: {
  apply?: boolean; backup?: boolean; idStyle?: IdStyle; compat?: 'auto' | 'js' | 'py' | 'both' | 'none';
  compatDir?: string; forceCompat?: boolean;
}): Migration;
export function migrateText(result: Migration): string;

export interface ActorPair {
  rival: string; rivalId: string; target: string; targetId: string; platform: string;
}
export const RIVALS: ActorPair[];
export const SNAPSHOT: { fetchedAt: string; actors: Record<string, unknown> };
export function findRival(ref: string): ActorPair | null;
export interface Plan {
  key: 'free' | 'starter' | 'scale' | 'business';
  name: 'Free' | 'Starter' | 'Scale' | 'Business';
  tier: 'FREE' | 'BRONZE' | 'SILVER' | 'GOLD';
}
export function planOf(name: string): Plan;
export interface Charge {
  type: 'base' | 'addon' | 'start' | 'preternix';
  event: string; label: string; units: number; unitLabel: string; count: number;
  priceNano: string; per1k: boolean; cents: bigint; preternix?: string;
}
export interface Estimate {
  pricesCheckedAt: string; plan: Plan['name']; tier: Plan['tier'];
  monthlyRows: number; runsPerMonth: number; addons: string;
  items: (ActorPair & {
    rows: number; lines: Charge[]; preternixLine: Charge;
    rivalCents: bigint; ourCents: bigint; baseCents: bigint;
    otherCharges: {event: string; title: string; per: string; per1kNano: string; preternix: string}[];
    notes: string[];
  })[];
  /** Monthly totals in integer cents. Use estimateJson for decimal USD strings. */
  totals: Record<'rival' | 'ours' | 'base' | 'save' | 'baseSave', bigint>;
}
export function estimate(options?: {
  scan?: Scan; rivals?: string[]; monthlyRows?: number; runsPerMonth?: number;
  plan?: Plan['key'] | 'bronze' | 'silver' | 'gold'; addons?: string;
}): Estimate;
export function estimateText(result: Estimate): string;
export function estimateJson(result: Estimate): {
  tool: 'preternix-migrate'; pricesCheckedAt: string; plan: Plan['name']; apifyTier: Plan['tier'];
  monthlyRowsPerActor: number; runsPerMonth: number; addons: string; contact: string;
  actors: {
    platform: string; current: {actor: string; actorId: string}; preternix: {actor: string; actorId: string};
    monthlyRows: number; currentBill: Bill & {baseOnlyMonthlyUsd: string}; preternixBill: Bill;
    savings: {monthlyUsd: string; annualUsd: string; percent: string | null; timesLower: string | null; baseOnlyMonthlyUsd: string};
    otherChargesNotCounted: {event: string; title: string; per: string; per1kUsd: string; preternix: string}[];
    notes: string[];
  }[];
  totals: Record<'currentMonthlyUsd' | 'preternixMonthlyUsd' | 'monthlySavingsUsd' | 'annualSavingsUsd' | 'baseOnlyMonthlySavingsUsd', string>;
};
interface Bill {
  lines: {type: string; event: string; title: string; units: number; per: string; count?: number;
    unitPriceUsd: string; usd: string; preternix?: string}[];
  monthlyUsd: string;
}
/** Invoke the CLI in process without printing or exiting. */
export function run(argv: string[]): {code: 0 | 1 | 2; stdout: string; stderr: string};
