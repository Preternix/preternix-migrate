// Types for preternix_compat.mjs, the column mapper of the Preternix drop-in migrator.
// Every function takes the Actor you used before as "owner/name", "owner~name", its Apify Store URL or its Actor ID.

export type JsonValue = string | number | boolean | null | JsonValue[] | { [key: string]: JsonValue };
export type Row = Record<string, unknown>;

/** Something the mapper changed, left out or could not carry over, in plain words. */
export interface Warning {
  field: string;
  reason: string;
}

export interface InputResult {
  input: Record<string, unknown>;
  warnings: Warning[];
}

export interface PreternixInput extends InputResult {
  /** The immutable Actor ID of the Preternix Actor. */
  actorId: string;
  /** `deepmine/<name>`. */
  target: string;
}

export interface PairInfo {
  id: string;
  rival: string;
  ours: string;
  targets: string[];
}

export interface RowOptions {
  /** `rival` (default): only the other Actor's columns. `merge`: every Preternix column plus the other names. */
  mode?: 'rival' | 'merge';
}

export interface OurRowOptions {
  mode?: 'ours' | 'merge';
}

export interface TargetOption {
  target?: string;
}

export const PAIRS: { version: string; checked: string; pairs: Record<string, unknown>; schemas: Record<string, unknown> };
export const VERSION: string;
export const TARGETS: Readonly<Record<string, Readonly<{ rivalId: string; target: string; targetId: string }>>>;

export function listPairs(): PairInfo[];
export function getPair(pairId: string): Record<string, unknown>;
export function pairFor(actorRef: string): string;
export function getPath(obj: unknown, path: string): unknown;
export function isoToMs(text: unknown): number | null;
export function msToIso(ms: number, millis?: boolean): string;
export function conformInput(target: string, input: Record<string, unknown>, warn?: (field: string, reason: string) => void): Record<string, unknown>;
export function toOurInput(pairId: string, rivalInput: Record<string, unknown>, options?: TargetOption): InputResult;
export function toRivalInput(pairId: string, ourInput: Record<string, unknown>, options?: TargetOption): InputResult;
export function toRivalRow(pairId: string, row: Row, options?: RowOptions): Row;
export function toRivalRows(pairId: string, rows: Row | Row[], options?: RowOptions): Row[];
export function toOurRow(pairId: string, rivalRow: Row, options?: OurRowOptions): Row;
export function toOurRows(pairId: string, rows: Row | Row[], options?: OurRowOptions): Row[];
export function toRivalPages(rows: Row[]): Row[];
export function fromRivalPages(pages: Row[]): Row[];
/** Your saved input for the old Actor, rewritten for its Preternix drop-in. */
export function toPreternixInput(actorRef: string, rivalInput: Record<string, unknown>): PreternixInput;
/** Preternix rows with the old Actor's column names. */
export function normalizeRows(actorRef: string, rows: Row | Row[], options?: RowOptions): Row[];
export function normalizeRow(actorRef: string, row: Row, options?: RowOptions): Row;
