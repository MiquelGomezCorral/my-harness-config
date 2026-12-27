#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const FORMATS = ['tsx', 'jsx', 'vue', 'svelte'];
const UI = new RegExp(`[.](${FORMATS.join('|')})$`);
const IGNORE = '**/node_modules/**,**/*.test.*,**/*.spec.*,**/__tests__/**';

const tail = (out) => String(out || '').trim().split('\n').filter(Boolean).slice(-8).join('\n');

function git(args, cwd) {
  const r = spawnSync('git', args, { cwd, encoding: 'utf8' });
  if (r.error) throw new Error(r.error.code === 'ENOENT' ? 'git not found' : r.error.message);
  if (r.status !== 0) throw new Error(tail(r.stderr || r.stdout) || `git ${args[0]} failed`);
  return r.stdout.trim();
}

let tmp = '';
function run() {
  const argv = process.argv.slice(2);
  if (argv.length > 2 || (argv.length && (argv[0] !== '--base' || !argv[1]))) {
    throw new Error('usage: ui-copies.mjs [--base <ref>]');
  }
  let ref = argv[1];
  const root = git(['rev-parse', '--show-toplevel'], process.cwd());
  if (!ref) {
    ref = ['origin/HEAD', 'main', 'master'].find(
      (name) => spawnSync('git', ['rev-parse', '--verify', '--quiet', name], { cwd: root }).status === 0,
    );
    if (!ref) throw new Error('no default branch (origin/HEAD, main or master)');
  }
  const mergeBase = git(['merge-base', ref, 'HEAD'], root);
  const changed = new Set([
    ...git(['diff', '--name-only', '-z', mergeBase, '--'], root).split('\0'),
    ...git(['ls-files', '--others', '--exclude-standard', '-z'], root).split('\0'),
  ].filter((s) => UI.test(s)));
  if (!changed.size) {
    console.log('no changed UI files');
    return 0;
  }
  tmp = mkdtempSync(path.join(tmpdir(), 'ui-copies-'));
  const config = path.join(tmp, 'jscpd.json');
  writeFileSync(config, '{}');
  const npx = spawnSync('npx', ['--prefix', tmp, '--yes', 'jscpd@5.4.3',
    '--config', config, '--cross-formats', 'js-ts',
    '--format', FORMATS.join(','), '--ignore', IGNORE, '--ignore-pattern',
    // jscpd counts indentation and blank lines as tokens, so without the first pattern a re-indented copy is not found.
    String.raw`\s*\n\s*,\bimport\b(?:[^;'"]*?\bfrom)?\s*['"][^'"\n]*['"]\s*;?`,
    '--baseline-from-ref', mergeBase, '--reporters', 'json', '--silent',
    '--output', tmp, '.'],
  { cwd: root, encoding: 'utf8' });
  if (npx.error) throw new Error(npx.error.code === 'ENOENT' ? 'npx not found' : npx.error.message);
  let report;
  try {
    report = JSON.parse(readFileSync(path.join(tmp, 'jscpd-report.json'), 'utf8'));
  } catch {
    throw new Error(tail(`${npx.stderr}\n${npx.stdout}`) || 'jscpd wrote no readable report');
  }
  const at = (f) => `${f.name}:${f.start}`;
  const pair = (c) => `${at(c.firstFile)} <-> ${at(c.secondFile)}`;
  const hits = report.duplicates.filter((c) => {
    const [a, b] = [c.firstFile, c.secondFile].map((f) => f.name);
    return changed.has(a) || changed.has(b);
  });
  const fresh = hits.filter((c) => c.isNew);
  for (const c of fresh) console.log(`new ${pair(c)}`);
  for (const c of hits.filter((c) => !c.isNew)) console.log(`old ${pair(c)}`);
  return fresh.length ? 1 : 0;
}

let code = 0;
try {
  code = run();
} catch (err) {
  console.error(`ui-copies: ${err.message}`);
  code = 2;
} finally {
  if (tmp) rmSync(tmp, { recursive: true, force: true });
}
process.exit(code);
