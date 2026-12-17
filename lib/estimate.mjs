// Monthly bill comparison at live Apify Store list prices: the Actor you use now (base event, add-ons and
// start fees) against its Preternix drop-in. Integer nano-dollar math, each line rounded half up to cents.
import {
  CATALOG, SNAPSHOT, RIVALS, planOf, findRival, eventNano, eventTitle, nanoToCents, fmtCents, centsText, fmtInt,
  fmtNano, ratioText,
} from './catalog.mjs';
import { isOn } from './scan.mjs';

export const ADDON_MODES = ['like-for-like', 'none', 'auto'];
export const ENTERPRISE = 'enterprise@preternix.com';

/** Units per row for each priced add-on of one rival, from the add-on mode. */
function addonUnits(rival, mode, detected, explicit) {
  const units = {};
  for (const a of rival.addons) {
    let k = 0;
    if (mode === 'like-for-like') k = a.likeForLike;
    else if (mode === 'auto') {
      if (a.always) k = 1;
      else {
        const on = a.triggers.filter((t) => (detected[t.option] ?? []).some((p) => isOn(p, t.when, t.values ?? []) === true));
        k = a.count === 'each' ? on.length : (on.length ? 1 : 0);
      }
    } else if (mode === 'list') k = explicit.includes(a.event) ? 1 : 0;
    units[a.event] = k;
  }
  return units;
}

/** Parsed option values per rival from a scan: {rival: {option: [parsed, ...]}}. */
export function detectedOptions(scan) {
  const out = {};
  for (const o of scan.options) {
    (out[o.actor] ??= {});
    (out[o.actor][o.option] ??= []).push({ kind: o.valueKind, value: o.value });
  }
  return out;
}

function line(label, units, unitLabel, priceNano, per1k, noteCount) {
  const nano = priceNano * BigInt(units) * BigInt(noteCount ?? 1);
  return { label, units, unitLabel, count: noteCount ?? 1, priceNano: String(priceNano), per1k, cents: nanoToCents(nano) };
}

export function estimateOne(rival, { rows, plan, mode, runs, detected = {}, explicit = [] }) {
  const tier = plan.tier;
  const slug = rival.rival;
  const lines = [];
  const notes = [];
  const unitsBilled = rival.rivalRowsPerUnit > 1 ? Math.ceil(rows / rival.rivalRowsPerUnit) : rows;
  const base = eventNano(slug, rival.rivalPrimaryEvent, tier);
  lines.push({ type: 'base', event: rival.rivalPrimaryEvent, ...line(eventTitle(slug, rival.rivalPrimaryEvent), unitsBilled, rival.rivalUnit, base, true) });
  if (rival.rivalRowsPerUnit > 1) notes.push(`${rival.rival} bills per ${rival.rivalUnit}; ${fmtInt(rows)} rows counted as ${fmtInt(unitsBilled)} pages of about ${rival.rivalRowsPerUnit} results.`);

  const units = addonUnits(rival, mode, detected, explicit);
  for (const a of rival.addons) {
    const k = units[a.event];
    if (!k) continue;
    if (a.paidPlansOnly && tier === 'FREE') {
      notes.push(`${eventTitle(slug, a.event)} is for paid Apify plans only, so it is left out on Free.`);
      continue;
    }
    const price = eventNano(slug, a.event, tier);
    lines.push({ type: 'addon', event: a.event, preternix: a.preternix, ...line(eventTitle(slug, a.event), rows, rival.noun, price, true, k) });
  }
  for (const s of rival.startEvents) {
    if (!runs) continue;
    let price = eventNano(slug, s.event, tier);
    let label = eventTitle(slug, s.event);
    if (s.perGb) {
      price = (price * BigInt(rival.rivalMemoryMbytes) * 2n + 1024n) / 2048n;
      label = `${label} (${fmtInt(rival.rivalMemoryMbytes)} MB default memory)`;
    }
    lines.push({ type: 'start', event: s.event, ...line(label, runs, 'run', price, false) });
  }
  const ours = eventNano(rival.target, 'apify-default-dataset-item', tier);
  const ourLine = { type: 'preternix', event: 'apify-default-dataset-item', ...line(eventTitle(rival.target, 'apify-default-dataset-item'), rows, rival.noun, ours, true) };

  const baseCents = lines.filter((l) => l.type !== 'addon').reduce((s, l) => s + l.cents, 0n);
  const rivalCents = lines.reduce((s, l) => s + l.cents, 0n);
  const ourCents = ourLine.cents;
  if (rival.rivalPlatformUsageExtra) notes.push(`${rival.rival} also bills Apify platform usage to you on top of these events; that usage is not included here.`);
  for (const ev of rival.targetOptionalEvents) {
    notes.push(`${rival.target} has one optional charge: ${eventTitle(rival.target, ev)} at ${fmtNano(eventNano(rival.target, ev, tier) * 1000n)} per 1,000, only when you turn it on.`);
  }
  const other = rival.otherCharges.map((o) => ({ event: o.event, title: eventTitle(slug, o.event), per: o.per, per1kNano: String(eventNano(slug, o.event, tier) * 1000n), preternix: o.preternix }));
  return {
    rival: slug,
    rivalId: rival.rivalId,
    target: rival.target,
    targetId: rival.targetId,
    platform: rival.platform,
    rows,
    lines: lines.map(serialLine),
    preternixLine: serialLine(ourLine),
    rivalCents, ourCents, baseCents,
    otherCharges: other,
    notes,
  };
}

function serialLine(l) {
  return { ...l, cents: l.cents };
}

function totals(items) {
  const rival = items.reduce((s, i) => s + i.rivalCents, 0n);
  const ours = items.reduce((s, i) => s + i.ourCents, 0n);
  const base = items.reduce((s, i) => s + i.baseCents, 0n);
  return { rival, ours, base, save: rival - ours, baseSave: base - ours };
}

/**
 * options: {rivals: [ref...] | null, monthlyRows, plan, addons: mode or "event,event", runsPerMonth, scan}
 * With a scan and no rivals, the rivals found in the scan are priced and the add-on mode defaults to "auto".
 */
export function estimate(options = {}) {
  const plan = planOf(options.plan ?? 'business');
  const rows = Number(options.monthlyRows ?? 100000);
  if (!Number.isSafeInteger(rows) || rows < 0) throw new Error('--monthly-rows must be a whole number of 0 or more.');
  const runs = Number(options.runsPerMonth ?? 30);
  if (!Number.isSafeInteger(runs) || runs < 0) throw new Error('--runs-per-month must be a whole number of 0 or more.');
  let rivals;
  if (options.rivals && options.rivals.length) {
    rivals = options.rivals.map((ref) => {
      const r = findRival(ref);
      if (!r) throw new Error(`"${ref}" is not a supported Actor. Run "preternix-migrate list" to see all ${RIVALS.length}.`);
      return r;
    });
    rivals = [...new Map(rivals.map((r) => [r.rival, r])).values()];
  } else if (options.scan) {
    const found = new Set(options.scan.references.filter((r) => r.status === 'supported').map((r) => r.actor));
    rivals = RIVALS.filter((r) => found.has(r.rival));
  } else {
    rivals = RIVALS;
  }
  let mode = options.addons ?? (options.scan ? 'auto' : 'like-for-like');
  let explicit = [];
  if (!ADDON_MODES.includes(mode)) {
    explicit = String(mode).split(',').map((s) => s.trim()).filter(Boolean);
    const known = new Set(RIVALS.flatMap((r) => r.addons.map((a) => a.event)));
    const unknown = explicit.filter((e) => !known.has(e));
    if (!explicit.length || unknown.length) throw new Error(`Unknown add-on ${unknown.join(', ') || mode}. Use like-for-like, none, auto or event names such as filter-applied.`);
    mode = 'list';
  }
  if (mode === 'auto' && !options.scan) throw new Error('--addons auto reads the options in your project: pass a folder to scan.');
  const detected = options.scan ? detectedOptions(options.scan) : {};
  const items = rivals.map((r) => estimateOne(r, { rows, plan, mode, runs, detected: detected[r.rival] ?? {}, explicit }));
  return {
    pricesCheckedAt: SNAPSHOT.fetchedAt,
    plan: plan.name,
    tier: plan.tier,
    monthlyRows: rows,
    runsPerMonth: runs,
    addons: mode === 'list' ? explicit.join(',') : mode,
    items,
    totals: totals(items),
  };
}

// ----------------------------------------------------------------------------------------------- output

const usd = (cents) => centsText(cents);

export function toJson(result) {
  const t = result.totals;
  return {
    tool: 'preternix-migrate',
    pricesCheckedAt: result.pricesCheckedAt,
    plan: result.plan,
    apifyTier: result.tier,
    monthlyRowsPerActor: result.monthlyRows,
    runsPerMonth: result.runsPerMonth,
    addons: result.addons,
    actors: result.items.map((i) => ({
      platform: i.platform,
      current: { actor: i.rival, actorId: i.rivalId },
      preternix: { actor: i.target, actorId: i.targetId },
      monthlyRows: i.rows,
      currentBill: {
        lines: i.lines.map((l) => ({ type: l.type, event: l.event, title: l.label, units: l.units, per: l.unitLabel, count: l.count, unitPriceUsd: nanoText(BigInt(l.priceNano)), usd: usd(l.cents), ...(l.preternix ? { preternix: l.preternix } : {}) })),
        monthlyUsd: usd(i.rivalCents),
        baseOnlyMonthlyUsd: usd(i.baseCents),
      },
      preternixBill: {
        lines: [{ type: 'row', event: i.preternixLine.event, title: i.preternixLine.label, units: i.preternixLine.units, per: i.preternixLine.unitLabel, unitPriceUsd: nanoText(BigInt(i.preternixLine.priceNano)), usd: usd(i.preternixLine.cents) }],
        monthlyUsd: usd(i.ourCents),
      },
      savings: {
        monthlyUsd: usd(i.rivalCents - i.ourCents),
        annualUsd: usd((i.rivalCents - i.ourCents) * 12n),
        percent: i.rivalCents > 0n ? ratioText((i.rivalCents - i.ourCents) * 100n, i.rivalCents) : null,
        timesLower: ratioText(i.rivalCents, i.ourCents),
        baseOnlyMonthlyUsd: usd(i.baseCents - i.ourCents),
      },
      otherChargesNotCounted: i.otherCharges.map((o) => ({ event: o.event, title: o.title, per: o.per, per1kUsd: nanoText(BigInt(o.per1kNano)), preternix: o.preternix })),
      notes: i.notes,
    })),
    totals: {
      currentMonthlyUsd: usd(t.rival),
      preternixMonthlyUsd: usd(t.ours),
      monthlySavingsUsd: usd(t.save),
      annualSavingsUsd: usd(t.save * 12n),
      baseOnlyMonthlySavingsUsd: usd(t.baseSave),
    },
    contact: ENTERPRISE,
  };
}

function nanoText(nano) {
  return fmtNano(nano).slice(1).replace(/,/g, '');
}

const pad = (s, n) => (s.length >= n ? s : s + ' '.repeat(n - s.length));
const lpad = (s, n) => (s.length >= n ? s : ' '.repeat(n - s.length) + s);

function lineText(l, noun) {
  const per = l.per1k ? `${fmtNano(BigInt(l.priceNano) * 1000n)} per 1,000` : `${fmtNano(BigInt(l.priceNano))} each`;
  const plural = (u) => (u === 1 ? '' : 's');
  const qty = l.count > 1
    ? `${fmtInt(l.units)} ${noun}${plural(l.units)} x ${l.count}`
    : `${fmtInt(l.units)} ${l.unitLabel}${plural(l.units)}`;
  return `   ${pad(l.label, 44)} ${pad(`${qty} at ${per}`, 44)} ${lpad(fmtCents(l.cents), 12)}`;
}

export function toText(result) {
  const out = [];
  const when = result.pricesCheckedAt.replace('T', ' ').replace(/:\d\dZ$/, ' UTC');
  out.push('Preternix switch estimate');
  out.push(`Plan: ${result.plan} | ${fmtInt(result.monthlyRows)} rows per Actor per month | ${fmtInt(result.runsPerMonth)} runs per month | add-ons: ${result.addons}`);
  out.push(`Prices: live Apify Store list prices read ${when}`);
  out.push('');
  result.items.forEach((i, n) => {
    out.push(`${n + 1}. ${i.rival} -> ${i.target} (Actor ID ${i.targetId})`);
    for (const l of i.lines) out.push(lineText(l, findRival(i.rival).noun));
    out.push(`   ${pad('Current monthly bill', 89)} ${lpad(fmtCents(i.rivalCents), 12)}`);
    out.push(lineText({ ...i.preternixLine, label: `Preternix: ${i.preternixLine.label}` }, findRival(i.rival).noun));
    const save = i.rivalCents - i.ourCents;
    const pct = i.rivalCents > 0n ? ratioText(save * 100n, i.rivalCents) : null;
    const times = ratioText(i.rivalCents, i.ourCents);
    if (save > 0n) out.push(`   You save ${fmtCents(save)} a month and ${fmtCents(save * 12n)} a year (${pct}% less${times ? `, ${times}x lower` : ''}).`);
    else if (save === 0n) out.push('   Same monthly bill.');
    else out.push(`   Preternix costs ${fmtCents(-save)} more a month here.`);
    if (result.addons !== 'none' && i.baseCents !== i.rivalCents) out.push(`   Base price only, no add-ons: you save ${fmtCents(i.baseCents - i.ourCents)} a month.`);
    if (i.otherCharges.length) out.push(`   Not counted (billed per use): ${i.otherCharges.map((o) => o.event).join(', ')}. See --json for each one.`);
    for (const note of i.notes) out.push(`   Note: ${note}`);
    out.push('');
  });
  const t = result.totals;
  out.push(`Total for ${result.items.length} Actor${result.items.length === 1 ? '' : 's'}: current ${fmtCents(t.rival)} a month, Preternix ${fmtCents(t.ours)} a month.`);
  if (t.save >= 0n) out.push(`You save ${fmtCents(t.save)} a month and ${fmtCents(t.save * 12n)} a year.`);
  else out.push(`Preternix costs ${fmtCents(-t.save)} more a month for this mix.`);
  if (result.addons !== 'none') out.push(`Base prices only, no add-ons: you save ${fmtCents(t.baseSave)} a month.`);
  if (result.tier === 'FREE') out.push('Free plan: Apify includes $5 of usage credit a month. Each Actor\'s Store page lists its Free plan limits.');
  out.push(`High volume or custom terms: ${ENTERPRISE}`);
  return out.join('\n') + '\n';
}

export { CATALOG };
