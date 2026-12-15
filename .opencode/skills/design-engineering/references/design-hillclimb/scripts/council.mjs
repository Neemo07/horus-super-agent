#!/usr/bin/env node
// council.mjs: run and tally the design-hillclimb council (OpenCode Desktop App native + delegate-skills + manual).
//
//   judges                                                         list OpenCode models and delegate-skills lanes
//   score   <council-dir> <round> <evidence-dir> --judges <list>   each judge scores one capture
//   compare <council-dir> <round> <kept-dir> <new-dir> --judges    each judge picks between the two, unlabelled
//   noise   <council-dir> <round-a> <round-b>                      how far scores moved between two runs
//   diff    <council-dir> <kept-round> <new-round> [--noise n]     score changes per judge between two rounds
//   collect <council-dir> <round> score|compare                    tally again from the saved replies
//
// Native OpenCode Desktop App / CLI judges (zero extra plugins):
//   --judges gpt=openai/gpt-5,gemini=google/gemini-2.5-pro,grok=xai/grok-4 [--variant high|none]
//   (After round 0 saves council.json, retries & later rounds only need --judges gpt,gemini,grok.)
// Delegate-skills judges:
//   --judges lane-a,lane-b,lane-c
// Manual judges (no CLI needed):
//   --judges gpt,gemini --manual
import { spawn, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { isDeepStrictEqual } from 'node:util';

class CouncilError extends Error {
  constructor(message, code = 1) { super(message); this.code = code; }
}

const MAX_CAPTURE_BYTES = 2 * 1024 * 1024;
const stripBom = text => (text.charCodeAt(0) === 0xFEFF ? text.slice(1) : text);
const stripAnsi = text => text.replace(/\x1B(?:\[[0-?]*[ -/]*[@-~]|\][^\x07]*(?:\x07|\x1B\\))/g, '');

function quoteCmdArg(arg) {
  const str = String(arg);
  if (str.length > 0 && !/[\s"&|<>^()%!]/.test(str)) return str;
  const escaped = str.replace(/(\\*)"/g, '$1$1\\"').replace(/(\\+)$/, '$1$1');
  return `"${escaped}"`;
}

function resolveSpawnTarget(bin, args, opts) {
  if (process.platform === 'win32' && /\.(cmd|bat)$/i.test(bin)) {
    const comspec = process.env.ComSpec || 'cmd.exe';
    const cmdLine = [bin, ...args].map(quoteCmdArg).join(' ');
    return { command: comspec, args: ['/d', '/s', '/c', `"${cmdLine}"`], opts: { ...opts, shell: false, windowsVerbatimArguments: true } };
  }
  return { command: bin, args, opts: { ...opts, shell: false } };
}

function spawnBinarySync(bin, args, opts = {}) {
  const target = resolveSpawnTarget(bin, args, opts);
  return spawnSync(target.command, target.args, target.opts);
}

function spawnBinary(bin, args, opts = {}) {
  const target = resolveSpawnTarget(bin, args, opts);
  return spawn(target.command, target.args, target.opts);
}

function parseTimeoutMs(spec) {
  const match = String(spec ?? '45m').trim().match(/^(\d+(?:\.\d+)?)\s*(ms|s|m|h)?$/i);
  if (!match) throw new CouncilError(`invalid --timeout "${spec}" (use e.g. 45m, 300s, 1h)`, 2);
  const value = Number(match[1]);
  const unit = (match[2] || 's').toLowerCase();
  const mult = { ms: 1, s: 1000, m: 60_000, h: 3_600_000 }[unit];
  const ms = Math.round(value * mult);
  if (!Number.isFinite(ms) || ms <= 0) throw new CouncilError(`invalid --timeout "${spec}"`, 2);
  return ms;
}

function killProcessTree(child) {
  if (!child?.pid) return;
  try {
    if (process.platform === 'win32') {
      spawnSync('taskkill', ['/F', '/T', '/PID', String(child.pid)], { stdio: 'ignore' });
    } else {
      process.kill(-child.pid, 'SIGKILL');
    }
  } catch (err) {
    if (err?.code !== 'ESRCH') {
      try { child.kill('SIGKILL'); } catch (fallbackErr) {
        if (fallbackErr?.code !== 'ESRCH') console.error(`council: warning: failed to stop pid ${child.pid}: ${fallbackErr.message}`);
      }
    }
  }
}

function appendBounded(state, chunk) {
  const buf = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk);
  state.chunks.push(buf);
  state.bytes += buf.length;
  while (state.bytes > MAX_CAPTURE_BYTES && state.chunks.length > 1) {
    state.bytes -= state.chunks.shift().length;
  }
}

// ---------- OpenCode native backend ----------

const cachedOpencodeHelp = new Map();

function isExecutableFile(candidate) {
  try {
    if (!fs.statSync(candidate).isFile()) return false;
    if (process.platform !== 'win32') fs.accessSync(candidate, fs.constants.X_OK);
    return true;
  } catch {
    return false;
  }
}

function findOpencodeBin() {
  if (Object.hasOwn(process.env, 'OPENCODE_BIN')) {
    const override = (process.env.OPENCODE_BIN || '').trim();
    if (!override) return null;
    if (isExecutableFile(override)) return override;
    const probe = spawnBinarySync(override, ['--version'], { encoding: 'utf8', timeout: 5000 });
    return probe.error ? null : override;
  }
  const names = process.platform === 'win32' ? ['opencode.exe', 'opencode.cmd', 'opencode'] : ['opencode'];
  const dirs = (process.env.PATH || '').split(path.delimiter).filter(Boolean);
  for (const dir of dirs) {
    for (const name of names) {
      const candidate = path.join(dir, name);
      if (isExecutableFile(candidate)) return candidate;
    }
  }
  return null;
}

function inspectOpencodeRun(bin) {
  if (cachedOpencodeHelp.has(bin)) return cachedOpencodeHelp.get(bin);
  const help = spawnBinarySync(bin, ['run', '--help'], { encoding: 'utf8', timeout: 10_000 });
  if (help.error || help.status !== 0) {
    throw new CouncilError(`could not inspect "${bin} run --help": ${(help.stderr || help.error?.message || '').trim()}`);
  }
  const flags = new Set((help.stdout || '').concat(help.stderr || '').match(/--[\w-]+/g) ?? []);
  if (!flags.has('--model')) {
    throw new CouncilError(`"${bin} run" does not advertise --model; upgrade OpenCode CLI or use --manual.`);
  }
  cachedOpencodeHelp.set(bin, flags);
  return flags;
}

function listOpencodeModels(bin) {
  const out = spawnBinarySync(bin, ['models'], { encoding: 'utf8', timeout: 15_000 });
  if (out.error || out.status !== 0) return [];
  const models = [];
  for (const raw of stripAnsi(out.stdout || '').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const token = line.split(/\s+/)[0];
    if (/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.:/@-]+$/.test(token)) models.push(token);
  }
  return [...new Set(models)].sort();
}

function readOnlyOpencodeConfig() {
  const denyActions = [
    'edit', 'write', 'patch', 'shell', 'bash', 'question', 'subagent', 'skill',
    'webfetch', 'websearch', 'todowrite',
    'horus-context-mode_ctx_execute', 'horus-context-mode_ctx_batch', 'horus-context-mode_ctx_purge',
  ];
  const v2 = [
    { action: 'read', resource: '*', effect: 'allow' },
    { action: 'glob', resource: '*', effect: 'allow' },
    { action: 'grep', resource: '*', effect: 'allow' },
    ...denyActions.map(action => ({ action, resource: '*', effect: 'deny' })),
  ];
  const v1 = {
    read: 'allow', glob: 'allow', grep: 'allow',
    edit: 'deny', write: 'deny', patch: 'deny', bash: 'deny',
    question: 'deny', task: 'deny', skill: 'deny',
    webfetch: 'deny', websearch: 'deny', todowrite: 'deny',
    'horus-context-mode_ctx_execute': 'deny',
    'horus-context-mode_ctx_batch': 'deny',
    'horus-context-mode_ctx_purge': 'deny',
  };
  return {
    instructions: [],
    mcp: { 'horus-context-mode': { enabled: false } },
    default_agent: 'hillclimb-judge',
    permissions: v2,
    permission: v1,
    agent: {
      'hillclimb-judge': {
        description: 'Strictly read-only blind design council judge',
        mode: 'primary',
        tools: {
          write: false, edit: false, patch: false, bash: false, shell: false,
          webfetch: false, websearch: false, todowrite: false,
        },
        permissions: v2,
        permission: v1,
      },
    },
  };
}

function extractOpencodeText(rawStdout) {
  const clean = stripAnsi(rawStdout || '').trim();
  if (!clean) return '';
  const lines = clean.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
  if (lines.length && lines.every(line => line.startsWith('{') && line.endsWith('}'))) {
    const chunks = [];
    let parsedAny = false;
    for (const line of lines) {
      try {
        const evt = JSON.parse(line);
        parsedAny = true;
        if (typeof evt?.part?.text === 'string') chunks.push(evt.part.text);
        else if (evt?.type === 'text' && typeof evt.text === 'string') chunks.push(evt.text);
        else if (typeof evt?.content === 'string') chunks.push(evt.content);
      } catch {
        parsedAny = false;
        break;
      }
    }
    if (parsedAny && chunks.length) return chunks.join('');
  }
  return clean;
}

function runOpencodeJudge({ judge, bin, flags: cliFlags, model, variant, round, mode, workDir, outDir, brief, timeout }) {
  fs.writeFileSync(path.join(outDir, 'brief.md'), brief);
  const args = ['run', '--model', model];
  if (variant && cliFlags.has('--variant')) args.push('--variant', variant);
  if (cliFlags.has('--agent')) args.push('--agent', 'hillclimb-judge');
  if (cliFlags.has('--archived')) args.push('--archived');
  if (cliFlags.has('--title')) args.push('--title', `hillclimb-r${round}-${mode}-${judge}`);
  if (cliFlags.has('--file')) args.push('--file', 'BRIEF.md');
  args.push('Follow BRIEF.md in the current directory. Read manifest.json and every image it lists using the read tool, then output only the review ending with the single fenced json block.');

  const env = { ...process.env, OPENCODE_CONFIG_CONTENT: JSON.stringify(readOnlyOpencodeConfig()), NO_COLOR: '1' };
  delete env.OPENCODE_CONFIG;

  const timeoutMs = parseTimeoutMs(timeout);
  const started = Date.now();
  const logStream = fs.createWriteStream(`${outDir}.log`, { flags: 'w' });
  return new Promise(resolve => {
    const stdoutState = { chunks: [], bytes: 0 };
    const stderrState = { chunks: [], bytes: 0 };
    let timedOut = false;
    let settled = false;
    const child = spawnBinary(bin, args, {
      cwd: workDir,
      env,
      detached: process.platform !== 'win32',
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    const timer = setTimeout(() => {
      timedOut = true;
      killProcessTree(child);
    }, timeoutMs);
    timer.unref();

    child.stdout?.on('data', chunk => { logStream.write(chunk); appendBounded(stdoutState, chunk); });
    child.stderr?.on('data', chunk => { logStream.write(chunk); appendBounded(stderrState, chunk); });

    function finish(code, spawnErr) {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      if (spawnErr) logStream.write(`\n${spawnErr.message}\n`);
      logStream.end();

      const rawOut = Buffer.concat(stdoutState.chunks).toString('utf8');
      const rawErr = Buffer.concat(stderrState.chunks).toString('utf8') + (spawnErr ? `\n${spawnErr.message}` : '');
      const statusCheck = spawnSync('git', ['status', '--porcelain'], { cwd: workDir, encoding: 'utf8' });
      const readOnlyViolation = statusCheck.status === 0 && statusCheck.stdout.trim().length > 0;
      const finalMessage = extractOpencodeText(rawOut);
      if (finalMessage) fs.writeFileSync(path.join(outDir, 'final.txt'), finalMessage);

      const stderrTail = stripAnsi(rawErr).split(/\r?\n/).map(line => line.trim()).filter(Boolean).slice(-20);
      const status = timedOut ? 'timeout' : (!spawnErr && code === 0 ? 'completed' : 'failed');
      writeJson(path.join(outDir, 'result.json'), {
        status,
        backend: 'opencode',
        model,
        ...(variant ? { variant } : {}),
        exitCode: code,
        readOnlyViolation,
        finalMessage,
        stderrTail,
      });
      console.error(`${judge}: finished in ${Math.round((Date.now() - started) / 1000)}s (exit ${code ?? 'error'}${timedOut ? ', timeout' : ''})`);
      resolve();
    }

    child.on('error', err => finish(null, err));
    child.on('close', code => finish(code, null));
  });
}

// ---------- delegate-skills ----------

function skillRoots() {
  const home = os.homedir();
  const dshHome = process.env.DSH_HOME || path.join(home, '.dsh');
  const roots = [
    process.env.DELEGATE_SKILLS_DIR,
    path.join(process.cwd(), '.opencode', 'skills'),
    path.join(home, '.config', 'opencode', 'skills'),
    path.join(process.cwd(), '.agents', 'skills'),
    path.join(home, '.agents', 'skills'),
    path.join(home, '.gemini', 'config', 'skills'),
    path.join(process.cwd(), 'skills'),
    path.join(dshHome, 'skills'),
    path.join(home, '.claude', 'skills'),
    path.join(home, '.codex', 'skills'),
  ].filter(Boolean);
  return [...new Set(roots)].filter(dir => fs.existsSync(dir));
}

function findScript(skill, script) {
  for (const root of skillRoots()) {
    const candidate = path.join(root, skill, 'scripts', script);
    if (fs.existsSync(candidate)) return candidate;
  }
  return null;
}

function loadLanes({ optional = false } = {}) {
  const config = findScript('delegate-setup', 'config.mjs');
  if (!config) {
    if (optional) return null;
    throw new CouncilError('delegate-skills is not installed, so this machine has no delegate lanes to call. Use native OpenCode judges (--judges alias=provider/model), install delegate-skills, or run score and compare with --manual and bring the judges\' replies yourself.', 3);
  }
  const out = spawnSync('node', [config, 'load', '--cwd', process.cwd()], { encoding: 'utf8' });
  if (out.status !== 0) throw new CouncilError(`could not read the delegate lanes: ${out.stderr.trim()}`);
  return JSON.parse(stripBom(out.stdout)).lanes ?? {};
}

/** The relay script for a lane, or the reason the lane cannot judge. */
function relayFor(lane, lanes) {
  const entry = lanes[lane];
  if (!Object.hasOwn(lanes, lane)) return { reason: 'not configured; run delegate-setup, use alias=provider/model for OpenCode, or pick one from "council.mjs judges"' };
  const relay = findScript(`${entry.implementer}-delegate`, 'relay.mjs');
  if (!relay) return { reason: `${entry.implementer}-delegate is not installed` };
  const help = spawnSync('node', [relay, '--help'], { encoding: 'utf8' });
  if (help.status !== 0) return { reason: 'could not inspect relay options' };
  const flags = new Set(help.stdout.concat(help.stderr).match(/--[\w-]+/g));
  if (!flags.has('--read-only')) return { reason: `${entry.implementer}-delegate has no read-only mode, and a judge must not be able to edit` };
  if (entry.source !== 'project') return { backend: 'delegate', relay, args: ['--lane', lane] };
  try {
    const args = projectArgs(lane, entry);
    const missing = args.find((flag, i) => i % 2 === 0 && !flags.has(flag));
    if (missing) return { reason: `relay does not support ${missing}` };
    return { backend: 'delegate', relay, args };
  } catch (error) {
    if (error instanceof CouncilError) return { reason: error.message };
    throw error;
  }
}

// Resolve project settings before entering the judge's private git repository.
// lane.mjs owns trust checks and implementer-specific normalization.
function projectArgs(judge, entry) {
  const resolver = findScript('delegate-setup', 'lane.mjs');
  if (!resolver) throw new CouncilError(`${judge}: project lanes require delegate-setup's lane.mjs`);
  const resolved = spawnSync('node', [resolver, 'resolve', '--cwd', process.cwd(), '--lane', judge, '--implementer', entry.implementer], { encoding: 'utf8' });
  if (resolved.status !== 0) throw new CouncilError(`${judge}: ${resolved.stderr.trim()}`);
  const { source, dials } = JSON.parse(stripBom(resolved.stdout));
  if (source !== 'project') throw new CouncilError(`${judge}: lane changed during setup. Check the project configuration.`);
  if (entry.model !== dials.model || entry.effort !== (dials.effort ?? dials.thinking) ||
      entry.variant !== dials.variant || entry.provider !== dials.provider) {
    throw new CouncilError(`${judge}: project judge changed during resolution`);
  }
  const args = [];
  for (const [key, value] of Object.entries(dials)) {
    // Explicit --read-only and --timeout take precedence, as in the relays.
    if (['readOnly', 'sandbox', 'agent', 'autonomy', 'permissionMode', 'planOnly', 'force', 'timeout'].includes(key)) continue;
    if (!['model', 'effort', 'variant', 'provider', 'thinking'].includes(key)) {
      throw new CouncilError(`${judge}: unsupported project setting "${key}"`);
    }
    args.push('--' + key, value);
  }
  return args;
}

// ---------- files ----------

function roundDir(council, round, mode) {
  if (!/^[\w-][\w.-]*$/.test(round)) throw new CouncilError('Invalid round name.', 2);
  return path.join(council, `round-${round}`, mode);
}

function readJson(file, what) {
  if (!fs.existsSync(file)) throw new CouncilError(`${what} not found: ${file}`);
  try { return JSON.parse(stripBom(fs.readFileSync(file, 'utf8'))); }
  catch (error) { throw new CouncilError(`${what} is not valid JSON (${file}): ${error.message}`); }
}

function writeJson(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`);
}

function readBrief(council, name) {
  const file = path.join(council, name);
  if (!fs.existsSync(file)) throw new CouncilError(`${name} not found in ${council}. Write it from the skill's template first.`);
  const text = stripBom(fs.readFileSync(file, 'utf8'));
  // Template placeholders are prose in angle brackets; an HTML tag in a brief has no space or carries "=" or "/".
  const left = (text.match(/<[A-Za-z][^<>\n]*>/g) ?? []).find(tag => /^<(criterion-key|product|Screen)>$/.test(tag) || (tag.includes(' ') && !/[=/]/.test(tag)));
  if (left) throw new CouncilError(`${name} still has an unfilled template placeholder: ${left}`);
  return text;
}

// Files an operating system adds when someone opens a folder (Finder, Explorer). They are not evidence:
// judges do not get them and they do not count as a change to a capture.
const isOsFile = name => ['.DS_Store', 'Thumbs.db', 'desktop.ini'].includes(name) || name.startsWith('._');

/** A private directory for one judge: the evidence, the brief, and a git commit so edits are detectable. */
function prepare(workDir, sources, brief) {
  fs.rmSync(workDir, { recursive: true, force: true });
  fs.mkdirSync(workDir, { recursive: true });
  for (const { from, to } of sources) {
    if (!fs.existsSync(from)) throw new CouncilError(`evidence directory not found: ${from}`);
    fs.cpSync(from, path.join(workDir, to), { recursive: true, filter: source => source === from || !isOsFile(path.basename(source)) });
  }
  fs.writeFileSync(path.join(workDir, 'BRIEF.md'), brief);
  const gitSteps = [
    ['init', '-q'],
    ['add', '-A'],
    ['-c', 'user.name=council', '-c', 'user.email=council@local', '-c', 'commit.gpgsign=false', '-c', 'tag.gpgsign=false', 'commit', '--no-verify', '--no-gpg-sign', '-qm', 'evidence'],
  ];
  for (const args of gitSteps) {
    const git = spawnSync('git', args, { cwd: workDir, encoding: 'utf8' });
    if (git.status !== 0) throw new CouncilError(`git ${args[0]} failed in ${workDir}: ${git.stderr.trim()}`);
  }
}

// ---------- running judges ----------

function runDelegateJudge({ judge, relay, args: laneArgs, workDir, outDir, brief, timeout }) {
  const briefPath = path.join(outDir, 'brief.md');
  fs.writeFileSync(briefPath, brief);
  const log = fs.openSync(`${outDir}.log`, 'w');
  let closed = false;
  const closeLog = () => {
    if (closed) return;
    closed = true;
    try { fs.closeSync(log); } catch (err) {
      if (err?.code !== 'EBADF') console.error(`council: warning: failed to close log for ${judge}: ${err.message}`);
    }
  };
  const args = [relay, '--brief', briefPath, '--cd', workDir, '--read-only', '--out-dir', outDir, '--timeout', timeout, ...laneArgs];
  const started = Date.now();
  return new Promise(resolve => {
    let settled = false;
    const done = () => { if (!settled) { settled = true; closeLog(); resolve(); } };
    const child = spawn('node', args, { stdio: ['ignore', log, log] });
    child.on('error', err => {
      writeJson(path.join(outDir, 'result.json'), { status: 'failed', stderrTail: [err.message] });
      done();
    });
    child.on('close', code => {
      console.error(`${judge}: finished in ${Math.round((Date.now() - started) / 1000)}s (exit ${code})`);
      done();
    });
  });
}

function runJudge(job) {
  return job.backend === 'opencode' ? runOpencodeJudge(job) : runDelegateJudge(job);
}

function fingerprint(location) {
  const hash = createHash('sha256');
  function visit(file) {
    const stat = fs.lstatSync(file);
    if (stat.isDirectory()) {
      for (const name of fs.readdirSync(file).filter(entry => !isOsFile(entry)).sort()) visit(path.join(file, name));
    } else if (stat.isFile()) {
      const rel = path.relative(location, file).split(path.sep).join('/');
      hash.update(JSON.stringify([rel, stat.size])).update(fs.readFileSync(file));
    } else {
      throw new CouncilError(`evidence must contain only files and directories: ${file}`);
    }
  }
  if (!fs.existsSync(location) || !fs.lstatSync(location).isDirectory()) throw new CouncilError(`evidence directory not found: ${location}`);
  visit(location);
  return hash.digest('hex');
}

function savedCouncil(council) {
  const file = path.join(council, 'council.json');
  return fs.existsSync(file) ? readJson(file, 'council roster') : null;
}

function resolveCouncilSetup({ council, specs, flags }) {
  const saved = savedCouncil(council);
  if (!saved && fs.existsSync(council) && fs.readdirSync(council).some(name => name.startsWith('round-'))) {
    throw new CouncilError('Preserve legacy results and start in a fresh council directory.');
  }
  if (saved && specs.some(spec => !Object.hasOwn(saved.roster, spec.name))) {
    throw new CouncilError('Judge outside the original council.');
  }
  const backendPref = flags.backend || 'auto';
  let lanes = null;
  const needLanes = () => (lanes ??= loadLanes());
  let opencodeBin = null;
  let opencodeFlags = null;
  const needOpencode = () => {
    if (!opencodeBin) {
      opencodeBin = findOpencodeBin();
      if (!opencodeBin) {
        throw new CouncilError('OpenCode CLI (`opencode`) not found on PATH (or OPENCODE_BIN). Install OpenCode, set OPENCODE_BIN, or use --manual.', 3);
      }
      opencodeFlags = inspectOpencodeRun(opencodeBin);
    }
    return { bin: opencodeBin, flags: opencodeFlags };
  };

  const dispatches = new Map();
  const requestedEntries = {};
  for (const spec of specs) {
    if (flags.manual) {
      requestedEntries[spec.name] = { manual: true };
      continue;
    }
    const savedEntry = saved?.roster?.[spec.name];
    const useOpencode = spec.explicitOpencode || backendPref === 'opencode' || (backendPref === 'auto' && savedEntry?.backend === 'opencode');
    if (useOpencode) {
      if (backendPref === 'delegate') {
        throw new CouncilError(`"${spec.name}" specifies an OpenCode model, which conflicts with --backend delegate.`, 2);
      }
      const model = spec.model ?? (savedEntry?.backend === 'opencode' ? savedEntry.model : null);
      if (!model) {
        throw new CouncilError(`"${spec.name}" has no OpenCode model. Pass --judges ${spec.name}=provider/model (run "council.mjs judges" to list models).`, 2);
      }
      const { bin, flags: cliFlags } = needOpencode();
      let variant;
      if (flags.variant !== undefined) {
        variant = flags.variant.toLowerCase() === 'none' ? undefined : flags.variant;
        if (variant && !cliFlags.has('--variant')) {
          throw new CouncilError(`"${bin} run" does not support --variant; omit --variant or pass --variant none.`, 2);
        }
      } else if (savedEntry?.backend === 'opencode') {
        variant = savedEntry.variant;
      } else {
        variant = cliFlags.has('--variant') ? 'high' : undefined;
      }
      requestedEntries[spec.name] = { backend: 'opencode', model, ...(variant ? { variant } : {}) };
      dispatches.set(spec.name, { backend: 'opencode', bin, flags: cliFlags, model, variant });
    } else {
      const activeLanes = needLanes();
      const dispatch = relayFor(spec.name, activeLanes);
      if (dispatch.reason) throw new CouncilError(`"${spec.name}" cannot judge: ${dispatch.reason}.`);
      requestedEntries[spec.name] = activeLanes[spec.name];
      dispatches.set(spec.name, dispatch);
    }
  }

  const names = saved ? Object.keys(saved.roster) : specs.map(spec => spec.name);
  const roster = {};
  for (const name of names) {
    if (Object.hasOwn(requestedEntries, name)) {
      roster[name] = requestedEntries[name];
    } else if (flags.manual) {
      roster[name] = { manual: true };
    } else if (saved.roster[name]?.backend === 'opencode' || saved.roster[name]?.manual) {
      roster[name] = saved.roster[name];
    } else {
      roster[name] = needLanes()[name];
    }
  }
  const criteria = flags.criteria ? flags.criteria.split(',').map(k => k.trim()).sort() : saved?.criteria;
  if (criteria && (criteria.some(key => !key || key === 'overall') || new Set(criteria).size !== criteria.length)) {
    throw new CouncilError('Use unique criterion keys without overall.', 2);
  }
  const contract = { roster, criteria, briefs: saved?.briefs ?? {} };
  if (saved && (!isDeepStrictEqual(saved.roster, roster) || (saved.criteria && !isDeepStrictEqual(saved.criteria, criteria)))) {
    throw new CouncilError('Council settings or criteria changed. Start a fresh council directory and baseline.');
  }
  return { contract, dispatches };
}

const inputsFor = dir => fs.existsSync(path.join(dir, 'inputs.json'))
  ? readJson(path.join(dir, 'inputs.json'), 'round inputs') : null;

function bindInputs({ council, dir, contract, judges, mode, sources, brief }) {
  const names = Object.keys(contract.roster);
  const previous = inputsFor(dir);
  if (!previous && (fs.existsSync(dir) || names.length !== judges.length)) {
    throw new CouncilError('Start a fresh round with the full council. Existing legacy rounds are for reading only.');
  }
  const inputs = Object.fromEntries(Object.entries(sources).map(([key, folder]) => [key, fingerprint(folder)]));
  if (previous && !isDeepStrictEqual(previous, inputs)) throw new CouncilError('Evidence changed. Use a new round.');
  const briefHash = createHash('sha256').update(brief).digest('hex');
  if (contract.briefs[mode] && contract.briefs[mode] !== briefHash) {
    throw new CouncilError('Brief changed. Start a fresh council directory and baseline.');
  }
  const mappingPath = path.join(dir, 'mapping.json');
  let mapping;
  if (mode === 'compare') {
    const score = inputsFor(path.join(path.dirname(dir), 'score'));
    if (score && score.new !== inputs.new) throw new CouncilError('New evidence differs from the scored capture.');
    if (score) {
      const known = fs.readdirSync(council).filter(name => name.startsWith('round-'));
      if (!known.some(name => inputsFor(path.join(council, name, 'score'))?.new === inputs.kept)) {
        throw new CouncilError('Kept evidence does not match any scored capture.');
      }
    }
    mapping = previous ? readJson(mappingPath, 'mapping') : Object.fromEntries(names.map(judge =>
      [judge, Math.random() < 0.5 ? { A: 'kept', B: 'new' } : { A: 'new', B: 'kept' }]));
    checkKeys(names, Object.keys(mapping), 'blind assignments');
  }
  contract.briefs[mode] = briefHash;
  writeJson(path.join(council, 'council.json'), contract);
  writeJson(path.join(dir, 'inputs.json'), inputs);
  if (mapping && !previous) writeJson(mappingPath, mapping);
  return mapping;
}

async function runCouncil(request) {
  const { council, round, mode, sources, flags } = request;
  const specs = parseJudgeSpecs(flags);
  const judges = specs.map(spec => spec.name);
  const dir = roundDir(council, round, mode);
  const brief = readBrief(council, mode === 'score' ? 'brief.md' : 'compare-brief.md');
  const { contract, dispatches } = resolveCouncilSetup({ council, specs, flags });
  const mapping = bindInputs({ ...request, dir, contract, judges, brief });
  // Never authorize a decision from a stale summary while a retry is pending.
  fs.rmSync(path.join(dir, 'summary.json'), { force: true });
  const runs = judges.map(judge => {
    const workDir = path.join(dir, 'work', judge);
    const outDir = path.join(dir, 'results', judge);
    const copies = mapping ? ['A', 'B'].map(to => ({ from: sources[mapping[judge][to]], to }))
      : [{ from: sources.new, to: '.' }];
    prepare(workDir, copies, brief);
    fs.rmSync(path.join(dir, 'verdicts', judge + '.json'), { force: true });
    if (flags.manual) {
      fs.rmSync(path.join(outDir, 'final.txt'), { force: true });
    } else {
      fs.rmSync(outDir, { recursive: true, force: true });
    }
    fs.mkdirSync(outDir, { recursive: true });
    return { judge, round, mode, ...dispatches.get(judge), workDir, outDir, brief, timeout: flags.timeout };
  });
  if (flags.manual) {
    for (const { judge, workDir, outDir } of runs) {
      console.log(`${judge}: give it ${workDir} (BRIEF.md is inside), save its whole reply as ${path.join(outDir, 'final.txt')}`);
    }
    console.log('then run: council.mjs collect <council-dir> <round> score|compare');
    return;
  }
  console.error(`council: ${judges.join(', ')} judging, each on a private copy`);
  await Promise.all(runs.map(runJudge));
  if (mode === 'score') collectScore(council, round);
  else collectCompare(council, round);
}

// ---------- reading replies ----------

function judgesWithResults(dir) {
  const results = path.join(dir, 'results');
  if (!fs.existsSync(results)) throw new CouncilError(`no results in ${dir}`);
  return fs.readdirSync(results, { withFileTypes: true }).filter(entry => entry.isDirectory()).map(entry => entry.name).sort();
}

/**
 * The last JSON block of one judge's reply that has `key`, or the reason there is no verdict.
 * A relay can report a run as unfinished after the judge already wrote its whole reply (a connection
 * dropped at the end), so a closed, parseable verdict block counts whatever status the relay gave.
 */
function readReply(dir, judge, key) {
  const out = path.join(dir, 'results', judge);
  const resultPath = path.join(out, 'result.json');
  const finalPath = path.join(out, 'final.txt');
  let result;
  try {
    if (fs.existsSync(resultPath)) result = JSON.parse(stripBom(fs.readFileSync(resultPath, 'utf8')));
  } catch (error) {
    if (!(error instanceof SyntaxError)) throw error;
    return { reason: 'invalid relay result.json' };
  }
  if (result?.readOnlyViolation === true) return { reason: 'judge edited files' };
  const text = (fs.existsSync(finalPath) ? stripBom(fs.readFileSync(finalPath, 'utf8')) : '') || result?.finalMessage || '';
  if (typeof text !== 'string') return { reason: 'invalid reply' };
  const unfinished = result?.status && result.status !== 'completed' ? result.status : null;
  const blocks = [...stripAnsi(text).matchAll(/```json\s*([\s\S]*?)```/g)].map(match => match[1]).reverse();
  for (const block of blocks) {
    let doc;
    try { doc = JSON.parse(block); } catch { continue; }
    if (!doc || typeof doc !== 'object' || !(key in doc)) continue;
    const list = key === 'scores' ? 'findings' : 'regressions';
    if (list in doc && (!Array.isArray(doc[list]) || doc[list].some(item => !item || typeof item !== 'object'))) {
      return { reason: `malformed ${list}` };
    }
    return { doc, warning: unfinished && `(its relay reported "${unfinished}" after the reply was whole)` };
  }
  if (unfinished) {
    const tail = [].concat(result.stderrTail ?? []).join('\n').split('\n').map(line => line.trim()).filter(Boolean);
    const said = tail.find(line => /error|quota|limit|denied|auth|timeout/i.test(line)) ?? tail.at(-1);
    return { reason: `the judge did not finish (status "${unfinished}")${said ? `: ${said.slice(0, 240)}` : ''}` };
  }
  if (!text) return { reason: 'no reply' };
  return { reason: `no json block with "${key}" in the reply` };
}

const isScore = value => Number.isInteger(value) && value >= 0 && value <= 10;

function criterionError(scores, criteria) {
  const keys = Object.keys(scores ?? {}).filter(key => key !== 'overall').sort();
  if (!keys.length) return 'missing criterion scores';
  if (criteria && !isDeepStrictEqual(keys, criteria)) return `expected ${criteria.join(', ')} but received ${keys.join(', ')}`;
  return null;
}

function scoreError(scores, criteria) {
  if (scores?.overall === undefined) return 'no overall score from 0 to 10';
  for (const [name, value] of Object.entries(scores)) {
    if (!isScore(value)) return `score "${name}" is not a whole number from 0 to 10`;
  }
  return criterionError(scores, criteria);
}

function checkKeys(expected, actual, label) {
  if (!isDeepStrictEqual([...expected].sort(), [...actual].sort())) {
    throw new CouncilError(`Incomplete ${label}: expected ${expected.join(', ')} but received ${actual.join(', ')}`);
  }
}

// ---------- tallies ----------

function collectScore(council, round) {
  const dir = roundDir(council, round, 'score');
  const summary = { mode: 'score', round, criteria: [], judges: {}, noVerdict: {} };
  const contract = savedCouncil(council);
  const judges = contract ? Object.keys(contract.roster) : judgesWithResults(dir);
  if (contract && !inputsFor(dir)) throw new CouncilError(`No score inputs for round ${round}`);
  for (const judge of judges) {
    const { doc, reason, warning } = readReply(dir, judge, 'scores');
    const error = reason ?? scoreError(doc.scores, contract?.criteria);
    if (error) {
      fs.rmSync(path.join(dir, 'verdicts', judge + '.json'), { force: true });
      summary.noVerdict[judge] = error;
      console.log(`${judge}: NO VERDICT (${summary.noVerdict[judge]})`);
      continue;
    }
    const findings = doc.findings ?? [];
    const high = findings.filter(finding => finding.severity === 'high').length;
    summary.judges[judge] = { scores: doc.scores, verdict: doc.verdict ?? '', findings: findings.length, high };
    writeJson(path.join(dir, 'verdicts', `${judge}.json`), doc);
    const criteria = Object.entries(doc.scores).filter(([name]) => name !== 'overall').map(([name, value]) => `${name} ${value}`).join(', ');
    console.log(`${judge}: overall ${doc.scores.overall} | ${criteria} | ${findings.length} findings (${high} high)${warning ? ` ${warning}` : ''}`);
    if (doc.verdict) console.log(`  "${doc.verdict}"`);
    const odd = [...new Set(findings.map(finding => String(finding.severity)).filter(severity => !['high', 'medium', 'low'].includes(severity)))];
    if (odd.length) console.log(`  warning: ${judge} marked findings "${odd.join('", "')}" instead of high, medium or low, so its count of high findings is unreliable; keep the template's Output block in brief.md`);
  }
  const keySets = Object.values(summary.judges).map(entry => Object.keys(entry.scores).filter(name => name !== 'overall').sort());
  summary.criteria = contract?.criteria ?? [...new Set(keySets.flat())].sort();
  for (const [judge, entry] of Object.entries(summary.judges)) {
    const missing = summary.criteria.filter(name => !(name in entry.scores));
    if (missing.length) console.log(`  warning: ${judge} gave no score for ${missing.join(', ')}; check the keys in brief.md`);
  }
  summary.complete = judges.length > 0 && !Object.keys(summary.noVerdict).length && keySets.every(keys => isDeepStrictEqual(keys, summary.criteria));
  if (contract && !contract.criteria && summary.complete) {
    contract.criteria = summary.criteria;
    writeJson(path.join(council, 'council.json'), contract);
  }
  writeJson(path.join(dir, 'summary.json'), summary);
  return summary;
}

function collectCompare(council, round) {
  const dir = roundDir(council, round, 'compare');
  const mapping = readJson(path.join(dir, 'mapping.json'), 'mapping.json');
  const judges = Object.keys(mapping).sort();
  const contract = savedCouncil(council);
  if (contract) checkKeys(Object.keys(contract.roster), judges, 'blind assignments');
  const summary = { mode: 'compare', round, judges: {}, noVerdict: {}, regressionsInNew: [] };
  const picks = { new: 0, kept: 0, same: 0 };
  for (const judge of judges) {
    const { doc, reason, warning } = readReply(dir, judge, 'better');
    const side = label => (label === 'same' ? 'same' : mapping[judge][label]);
    const overall = doc ? side(doc.better?.overall) : undefined;
    const mismatch = doc && criterionError(doc.better, contract?.criteria);
    if (!doc || !Object.hasOwn(picks, overall) || mismatch || Object.values(doc.better).some(label => !['A', 'B', 'same'].includes(label))) {
      fs.rmSync(path.join(dir, 'verdicts', judge + '.json'), { force: true });
      summary.noVerdict[judge] = reason || mismatch || `overall was "${doc.better?.overall}"`;
      console.log(`${judge}: NO VERDICT (${summary.noVerdict[judge]})`);
      continue;
    }
    picks[overall] += 1;
    const better = Object.fromEntries(Object.entries(doc.better).map(([name, label]) => [name, side(label)]));
    const regressions = (doc.regressions ?? []).filter(regression => mapping[judge][regression.worse_in] === 'new');
    summary.judges[judge] = { better, why: doc.why ?? '', saw: mapping[judge], regressionsInNew: regressions.length };
    for (const regression of regressions) summary.regressionsInNew.push({ judge, evidence: regression.evidence, what: regression.what });
    writeJson(path.join(dir, 'verdicts', `${judge}.json`), { ...doc, mapping: mapping[judge] });
    console.log(`${judge}: prefers ${overall}${regressions.length ? `, names ${regressions.length} regression(s) in new` : ''}${warning ? ` ${warning}` : ''}`);
    if (doc.why) console.log(`  "${doc.why}" (for this judge A was ${mapping[judge].A}, B was ${mapping[judge].B})`);
  }
  summary.picks = picks;
  summary.complete = judges.length > 0 && !Object.keys(summary.noVerdict).length;
  summary.preferred = !summary.complete ? 'incomplete' : picks.new > judges.length / 2 ? 'new' : picks.kept > judges.length / 2 ? 'kept' : 'no majority';
  writeJson(path.join(dir, 'summary.json'), summary);
  console.log(`blind pick: ${summary.preferred} (new ${picks.new}, kept ${picks.kept}, same ${picks.same}, of ${judges.length} judges)`);
  for (const regression of summary.regressionsInNew) console.log(`  check: ${regression.judge} says new is worse at ${regression.evidence}: ${regression.what}`);
  return summary;
}

function completeSummary(council, round, mode) {
  const dir = roundDir(council, round, mode);
  const summary = readJson(path.join(dir, 'summary.json'), `round ${round} ${mode} summary`);
  const contract = savedCouncil(council);
  if (contract && !inputsFor(dir)) throw new CouncilError(`Missing round ${round} ${mode} inputs`);
  const judges = Object.keys(summary.judges);
  const missing = Object.entries(summary.noVerdict ?? {});
  if (missing.length || !judges.length) {
    throw new CouncilError(`Incomplete round ${round} ${mode}: ${missing.map(([j, why]) => j + ': ' + why).join('; ') || 'no judges'}`);
  }
  if (contract) checkKeys(Object.keys(contract.roster), judges, 'council');
  if (mode === 'score') {
    for (const [judge, { scores }] of Object.entries(summary.judges)) {
      const issue = scoreError(scores, contract?.criteria ?? summary.criteria);
      if (issue) throw new CouncilError(`Incomplete round ${round} ${judge}: ${issue}`);
    }
  }
  if (summary.complete === false) throw new CouncilError(`Incomplete round ${round} ${mode}`);
  return summary;
}

function scoreChanges(council, roundA, roundB) {
  const a = completeSummary(council, roundA, 'score').judges;
  const b = completeSummary(council, roundB, 'score').judges;
  checkKeys(Object.keys(a), Object.keys(b), 'council');
  return Object.keys(a).sort().map(judge => {
    const from = a[judge].scores;
    const to = b[judge].scores;
    checkKeys(Object.keys(from), Object.keys(to), judge + ' scores');
    const changes = Object.keys(from).map(name => ({ name, from: from[name], to: to[name], delta: to[name] - from[name] }));
    return { judge, changes };
  });
}

const signed = value => (value > 0 ? `+${value}` : `${value}`);

function noise(council, roundA, roundB) {
  let [worst, worstOverall] = [0, 0];
  const scores = scoreChanges(council, roundA, roundB);
  const a = inputsFor(roundDir(council, roundA, 'score'));
  const b = inputsFor(roundDir(council, roundB, 'score'));
  if (a?.new !== b?.new) throw new CouncilError('Noise requires identical evidence.');
  for (const { judge, changes } of scores) {
    const moved = changes.filter(change => change.delta !== 0);
    for (const change of changes) {
      worst = Math.max(worst, Math.abs(change.delta));
      if (change.name === 'overall') worstOverall = Math.max(worstOverall, Math.abs(change.delta));
    }
    console.log(`${judge}: ${moved.length ? moved.map(change => `${change.name} ${change.from} to ${change.to}`).join(', ') : 'no score moved'}`);
  }
  console.log(`noise: ${worst} (the furthest any score moved on unchanged evidence; overall moved at most ${worstOverall})`);
}

function diff(council, keptRound, newRound, noiseLevel) {
  const fell = [];
  const scores = scoreChanges(council, keptRound, newRound);
  const compareDir = roundDir(council, newRound, 'compare');
  if (fs.existsSync(compareDir)) {
    const comparison = completeSummary(council, newRound, 'compare');
    checkKeys(scores.map(row => row.judge), Object.keys(comparison.judges), 'comparison council');
    const inputs = inputsFor(compareDir);
    if (inputs?.kept !== inputsFor(roundDir(council, keptRound, 'score'))?.new ||
        inputs?.new !== inputsFor(roundDir(council, newRound, 'score'))?.new) {
      throw new CouncilError('Blind comparison does not match the scored evidence.');
    }
  }
  for (const { judge, changes } of scores) {
    const overall = changes.find(change => change.name === 'overall');
    const rest = changes.filter(change => change.name !== 'overall' && change.delta !== 0).map(change => `${change.name} ${signed(change.delta)}`);
    console.log(`${judge}: overall ${overall.from} to ${overall.to} (${signed(overall.delta)})${rest.length ? ` | ${rest.join(', ')}` : ''}`);
    for (const change of changes) if (change.delta < -noiseLevel) fell.push(`${judge} ${change.name} ${signed(change.delta)}`);
  }
  console.log(fell.length ? `fell by more than the noise (${noiseLevel}): ${fell.join('; ')}` : `no score fell by more than the noise (${noiseLevel})`);
}

// ---------- commands ----------

function parse(argv) {
  const positional = [];
  const flags = { timeout: '45m', noise: '0', backend: 'auto' };
  for (let i = 0; i < argv.length; i += 1) {
    if (['--judges', '--timeout', '--noise', '--criteria', '--variant', '--backend'].includes(argv[i])) {
      if (!argv[i + 1]?.trim() || argv[i + 1].startsWith('--')) throw new CouncilError(`missing value for ${argv[i]}`, 2);
      flags[argv[i].slice(2)] = argv[++i];
    } else if (argv[i] === '--manual') flags.manual = true;
    else if (argv[i].startsWith('--')) throw new CouncilError(`unknown option ${argv[i]}`, 2);
    else positional.push(argv[i]);
  }
  if (!['auto', 'opencode', 'delegate'].includes(flags.backend)) {
    throw new CouncilError(`unsupported --backend "${flags.backend}" (expected: auto, opencode, delegate)`, 2);
  }
  return { positional, flags };
}

function sanitizeModelAlias(model) {
  return model.replace(/[/:@]+/g, '--').replace(/[^A-Za-z0-9_.-]/g, '-').replace(/^\.+/, '');
}

function parseJudgeSpecs(flags) {
  const rawList = (flags.judges ?? '').split(',').map(item => item.trim()).filter(Boolean);
  if (rawList.length === 0) throw new CouncilError('name the judges: --judges <a,b,c> or --judges a=provider/model,...', 2);
  const specs = [];
  for (const raw of rawList) {
    if (flags.manual && (raw.includes('=') || raw.includes('/'))) {
      throw new CouncilError(`manual judge "${raw}" must be a plain name without "=" or "/".`, 2);
    }
    let name = raw;
    let model = null;
    let explicitOpencode = false;
    if (raw.includes('=')) {
      const eq = raw.indexOf('=');
      name = raw.slice(0, eq).trim();
      model = raw.slice(eq + 1).trim();
      explicitOpencode = true;
      if (!model || !model.includes('/') || /\s/.test(model)) {
        throw new CouncilError(`"${raw}" must use alias=provider/model syntax.`, 2);
      }
    } else if (raw.includes('/')) {
      model = raw;
      name = sanitizeModelAlias(raw);
      explicitOpencode = true;
      if (/\s/.test(model)) throw new CouncilError(`"${raw}" is not a valid provider/model.`, 2);
    }
    if (!/^[\w-][\w.-]*$/.test(name) || name === '__proto__') {
      throw new CouncilError(`"${name}" is not a judge name (letters, digits, dot, dash, underscore).`, 2);
    }
    specs.push({ name, model, explicitOpencode });
  }
  if (new Set(specs.map(spec => spec.name.toLowerCase())).size !== specs.length) {
    throw new CouncilError('a judge can sit once only.', 2);
  }
  return specs;
}

/** Positionals for one command; `dirs` are the indexes that are directories, made absolute. */
function need(positional, count, usage, dirs = [0]) {
  if (positional.length !== count) throw new CouncilError(`usage: council.mjs ${usage}`, 2);
  return positional.map((value, index) => (dirs.includes(index) ? path.resolve(value) : value));
}

const commands = {
  judges() {
    const lanes = loadLanes({ optional: true });
    const bin = findOpencodeBin();
    const models = bin ? listOpencodeModels(bin) : [];
    let printed = false;

    if (lanes !== null) {
      const names = Object.keys(lanes).sort();
      if (names.length === 0) {
        console.log('no lanes configured. Run delegate-setup.');
      } else {
        for (const name of names) {
          const { implementer, model, effort, variant } = lanes[name];
          const { reason } = relayFor(name, lanes);
          console.log(`${name}: ${implementer}${model ? ` ${model}` : ''}${effort ? ` effort=${effort}` : ''}${variant ? ` variant=${variant}` : ''}${reason ? ` (cannot judge: ${reason})` : ''}`);
        }
      }
      printed = true;
    }

    if (models.length > 0) {
      if (printed) console.log('');
      console.log(`opencode models (${models.length}, native read-only via --judges alias=provider/model):`);
      for (const model of models) console.log(`  ${model}`);
      printed = true;
    }

    if (!printed) {
      throw new CouncilError('delegate-skills is not installed and no OpenCode models are available on this machine. Connect providers in OpenCode (`/connect`), install delegate-skills, or run score and compare with --manual and bring the judges\' replies yourself.', 3);
    }
  },

  async score({ positional, flags }) {
    const [council, round, evidence] = need(positional, 3, 'score <council-dir> <round> <evidence-dir> --judges a,b,c', [0, 2]);
    await runCouncil({ council, round, mode: 'score', sources: { new: evidence }, flags });
  },

  async compare({ positional, flags }) {
    const [council, round, kept, next] = need(positional, 4, 'compare <council-dir> <round> <kept-evidence-dir> <new-evidence-dir> --judges a,b,c', [0, 2, 3]);
    await runCouncil({ council, round, mode: 'compare', sources: { kept, new: next }, flags });
  },

  noise({ positional }) {
    const [council, a, b] = need(positional, 3, 'noise <council-dir> <round-a> <round-b>');
    noise(council, a, b);
  },

  diff({ positional, flags }) {
    const [council, kept, next] = need(positional, 3, 'diff <council-dir> <kept-round> <new-round> [--noise n]');
    const level = Number(flags.noise);
    if (!Number.isFinite(level) || level < 0) throw new CouncilError('--noise takes the number "noise" printed.', 2);
    diff(council, kept, next, level);
  },

  collect({ positional }) {
    const [council, round, mode] = need(positional, 3, 'collect <council-dir> <round> score|compare');
    if (mode === 'score') collectScore(council, round);
    else if (mode === 'compare') collectCompare(council, round);
    else throw new CouncilError('collect takes score or compare.', 2);
  },
};

const [name, ...rest] = process.argv.slice(2);
try {
  if (!commands[name]) throw new CouncilError(`usage: council.mjs ${Object.keys(commands).join(' | ')} ... (see the header of this file)`, 2);
  await commands[name](parse(rest));
} catch (error) {
  if (!(error instanceof CouncilError)) throw error;
  console.error(`council: ${error.message}`);
  process.exit(error.code);
}
