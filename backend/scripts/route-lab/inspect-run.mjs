#!/usr/bin/env node
import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '../../..');

async function readJson(p) {
  return JSON.parse(await fs.readFile(p, 'utf8'));
}

async function writeText(p, value) {
  await fs.mkdir(path.dirname(p), { recursive: true });
  await fs.writeFile(p, value);
}

function resolveRepoPath(p) {
  return path.isAbsolute(p) ? p : path.join(REPO_ROOT, p);
}

function severityRank(severity) {
  return { fail: 0, warn: 1, info: 2 }[severity] ?? 3;
}

export async function inspectRun(runDir) {
  const run = await readJson(path.join(runDir, 'run.json'));
  const findings = [];
  const add = (severity, code, message) => findings.push({ severity, code, message });

  const dayDirs = (await fs.readdir(runDir))
    .filter((name) => /^day-\d+$/.test(name))
    .sort();

  let firstDate = null;
  let daysWithPlayerForks = 0;
  let hostileContactsWithoutSituation = 0;
  let actMismatches = 0;

  for (const name of dayDirs) {
    const dir = path.join(runDir, name);
    const day = await readJson(path.join(dir, 'day.json'));
    const forks = await readJson(path.join(dir, 'forks.json'));
    const events = await readJson(path.join(dir, 'events.json'));
    const state = await readJson(path.join(dir, 'state.json'));
    const mindClose = await readJson(path.join(dir, 'mind-close.json'));
    const prompts = await fs.readFile(path.join(dir, 'prompts.md'), 'utf8').catch(() => '');
    const label = `day ${day.day_number}`;

    if (day.day_number === 1) firstDate = day.date;
    if (day.status !== 'completed') {
      add('fail', 'day-incomplete', `${label}: status is ${day.status}`);
    }
    if (mindClose?.response?.status !== 'closed') {
      add('fail', 'episode-not-closed', `${label}: mind close status is ${mindClose?.response?.status ?? 'missing'}`);
    }
    if (forks.initialPendingFork) daysWithPlayerForks += 1;

    const hostile = (day.encounters || []).filter((e) => e.interaction?.form === 'attacks' || (e.entity?.danger ?? 0) >= 3);
    for (const encounter of hostile) {
      if (encounter.interaction?.dialogue_content?.id && !encounter.interaction.dialogue_content.situation_id) {
        hostileContactsWithoutSituation += 1;
        add('warn', 'hostile-contact-without-situation', `${label}: ${encounter.entity?.name ?? 'hostile encounter'} has no situation_id, so it cannot become a contact fork or produce a structured resolution`);
      }
    }

    for (const entry of events) {
      const event = entry.event ?? {};
      const form = event.data?.form;
      if (event.type === 'encounter' && form === 'attacks' && event.act === 'talk') {
        actMismatches += 1;
        add('warn', 'encounter-act-mismatch', `${label}: attack event ${event.id ?? ''} is sedimented with act=talk`);
      }
    }

    if (hostile.length && prompts.includes('let it be the quiet stretch it is')) {
      add('warn', 'quiet-stretch-contradiction', `${label}: prompt says the episode is a quiet stretch despite a dangerous/hostile encounter`);
    }
    if ((state.machine?.sceneCount ?? 0) === 1 && !forks.initialPendingFork) {
      add('info', 'forkless-single-scene-day', `${label}: one scene, no player fork reached`);
    }
  }

  try {
    const fixture = await readJson(resolveRepoPath(run.fixture));
    if (firstDate && fixture.input?.start_date && firstDate !== fixture.input.start_date) {
      add('warn', 'start-date-offset', `fixture starts ${fixture.input.start_date}, but generated day 1 is ${firstDate}`);
    }
  } catch {
    add('info', 'fixture-unreadable', 'could not read fixture for start-date comparison');
  }

  if (dayDirs.length && daysWithPlayerForks === 0) {
    add('info', 'no-player-forks-in-run', 'no day suspended at a player fork; cede-in-session was not exercised');
  }
  if (hostileContactsWithoutSituation > 0) {
    add('info', 'hostile-contact-coverage', `${hostileContactsWithoutSituation} hostile contact(s) lacked situation wiring`);
  }
  if (actMismatches > 0) {
    add('info', 'encounter-act-mismatch-count', `${actMismatches} attack event(s) carried act=talk`);
  }

  findings.sort((a, b) => severityRank(a.severity) - severityRank(b.severity));
  const lines = [
    `# route-lab findings ${run.run_id ?? ''}`.trim(),
    '',
    ...findings.map((f) => `- [${f.severity.toUpperCase()}] \`${f.code}\` — ${f.message}`),
    '',
  ];
  await writeText(path.join(runDir, 'findings.md'), lines.join('\n'));
  return findings;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const target = process.argv[2];
  if (!target) {
    console.error('usage: node backend/scripts/route-lab/inspect-run.mjs <run-dir>');
    process.exit(1);
  }
  const findings = await inspectRun(resolveRepoPath(target));
  console.log(`findings: ${findings.length}`);
}
