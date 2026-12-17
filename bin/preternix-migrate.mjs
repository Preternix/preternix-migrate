#!/usr/bin/env node
// preternix-migrate: scan, estimate, migrate and list. Runs offline with no dependencies (Node.js 18.17+).
import { run } from '../lib/cli.mjs';

const { code, stdout, stderr } = run(process.argv.slice(2));
if (stdout) process.stdout.write(stdout);
if (stderr) process.stderr.write(stderr);
process.exitCode = code;
