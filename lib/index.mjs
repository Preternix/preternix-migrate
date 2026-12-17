// Library entry: the same functions the CLI uses.
export { scanProject, scanText, summarize } from './scan.mjs';
export { estimate, toJson as estimateJson, toText as estimateText } from './estimate.mjs';
export { migrateProject, migrateText, rewriteText, replacementFor } from './migrate.mjs';
export { RIVALS, SNAPSHOT, findRival, planOf } from './catalog.mjs';
export { run } from './cli.mjs';
