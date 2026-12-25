#!/usr/bin/env node
import { spawnSync } from 'node:child_process';
import { appendFileSync, mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const LIMITS = { 'Very often': [1, 15], Often: [16, 45], Sometimes: [46, Infinity] };
const BANDS = Object.keys(LIMITS);
const byName = (a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);

function gitCommon(cwd, strict = true) {
  const r = spawnSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], { cwd, encoding: 'utf8' });
  if (r.error) throw new Error(r.error.code === 'ENOENT' ? 'git not found' : r.error.message);
  if (r.status === 0) return r.stdout.trim();
  if (strict) throw new Error(String(r.stderr || r.stdout).trim() || 'git rev-parse failed');
  return '';
}

function readLog(file) {
  let raw = '';
  try {
    raw = readFileSync(file, 'utf8');
  } catch (err) {
    if (err.code !== 'ENOENT') throw err;
  }
  const entries = [];
  raw.split('\n').forEach((line, i) => {
    if (!line.trim()) return;
    let item;
    try {
      item = JSON.parse(line);
    } catch {
      throw new Error(`line ${i + 1}: not JSON`);
    }
    const ok = typeof item?.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(item.date)
      && typeof item.name === 'string' && typeof item.text === 'string';
    if (!ok) throw new Error(`line ${i + 1}: invalid correction`);
    entries.push(item);
  });
  return { raw, entries };
}

function readList(file) {
  const entries = [];
  const seen = new Set();
  let band = null;
  for (const line of readFileSync(file, 'utf8').split(/\r?\n/)) {
    const heading = line.match(/^## (.+)$/);
    if (heading) {
      const label = heading[1].trim();
      band = BANDS.includes(label) ? label : null;
      if (band) seen.add(band);
    } else if (band) {
      const match = line.match(/^- `([^`]+)`/);
      if (match) entries.push({ name: match[1], band });
    }
  }
  const missing = BANDS.filter((label) => !seen.has(label));
  if (missing.length) throw new Error(`list is missing band headings: ${missing.join(', ')}`);
  return entries;
}

function changes(logEntries, listEntries) {
  const counts = new Map();
  const latest = new Map();
  for (const item of logEntries) {
    counts.set(item.name, (counts.get(item.name) || 0) + 1);
    latest.set(item.name, item.text);
  }
  const listed = new Map(listEntries.map((item) => [item.name, item.band]));
  const names = [...new Set([...counts.keys(), ...listed.keys()])];
  const ranked = names.map((name) => ({ name, count: counts.get(name) || 0 }))
    .sort((a, b) => b.count - a.count || byName(a, b));
  const rank = new Map(ranked.map((item, i) => [item.name, i + 1]));
  const full = counts.size >= listEntries.length;
  const adding = ranked.filter((item) => item.count >= 2 && !listed.has(item.name));
  const combined = new Map(listEntries.map((item) => [item.name, counts.get(item.name) || 0]));
  for (const item of adding) combined.set(item.name, item.count);
  const overflow = full ? Math.max(0, combined.size - 100) : 0;
  const drops = overflow
    ? [...combined.keys()].reverse().sort((a, b) => combined.get(a) - combined.get(b)).slice(0, overflow)
    : [];
  const dropped = new Set(drops);
  const moves = [];
  if (full) {
    for (const { name, band } of listEntries) {
      if (dropped.has(name)) continue;
      const place = rank.get(name);
      const [min, max] = LIMITS[band];
      const past = place < min ? min - place : place > max ? place - max : 0;
      const to = BANDS.find((label) => place >= LIMITS[label][0] && place <= LIMITS[label][1]);
      if (past >= 3) moves.push({ name, to, place });
    }
    moves.sort((a, b) => a.place - b.place || byName(a, b));
  }
  return { ranked, latest, listed, moves, drops, adds: adding.filter((item) => !dropped.has(item.name)) };
}

function run() {
  const argv = process.argv.slice(2);
  const command = argv[0];
  const usage = 'usage: ui-misses.mjs add <short-name> "<what was wrong>" | list';
  if ((command !== 'add' && command !== 'list')
    || (command === 'list' && argv.length !== 1)
    || (command === 'add' && argv.length !== 3)) throw new Error(usage);
  if (command === 'add' && !/^[a-z]+(?:-[a-z]+)*$/.test(argv[1])) {
    throw new Error('short name must be lower-case words joined by hyphens');
  }
  if (command === 'add' && !argv[2].trim()) throw new Error('the text is empty');

  const scriptDir = path.dirname(fileURLToPath(import.meta.url));
  const logFile = path.join(gitCommon(scriptDir), 'agent-memory', 'ui-misses.jsonl');
  const listFile = path.join(scriptDir, '..', 'references', 'ui-recurring-misses.md');
  const log = readLog(logFile);
  const listEntries = readList(listFile);

  let added;
  if (command === 'add') {
    const now = new Date();
    const pad = (n) => String(n).padStart(2, '0');
    const here = gitCommon(process.cwd(), false);
    added = {
      date: `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`,
      project: path.basename(here ? path.dirname(here) : process.cwd()),
      name: argv[1],
      text: argv[2],
    };
    log.entries.push(added);
  }
  const result = changes(log.entries, listEntries);
  if (command === 'add') {
    mkdirSync(path.dirname(logFile), { recursive: true });
    const lead = log.raw && !log.raw.endsWith('\n') ? '\n' : '';
    appendFileSync(logFile, `${lead}${JSON.stringify(added)}\n`);
  } else {
    for (const { name, count } of result.ranked) {
      if (!count) continue;
      const text = result.listed.has(name) ? '' : `: ${result.latest.get(name)}`;
      console.log(`${count} ${name}${text}`);
    }
  }
  for (const item of result.adds) console.log(`add ${item.name}`);
  for (const item of result.moves) console.log(`move ${item.name} to ${item.to}`);
  for (const name of result.drops) {
    if (result.listed.has(name)) console.log(`drop ${name}`);
  }
}

try {
  run();
} catch (err) {
  console.error(`ui-misses: ${String(err.message).replace(/\s*\n\s*/g, ' ')}`);
  process.exitCode = 2;
}
