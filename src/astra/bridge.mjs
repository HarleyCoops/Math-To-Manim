/** Codex SDK bridge: cached ChatGPT login only, independent planners and one repair thread per act.
 * The request names the model; Python (astra/client.py) is the only place it is defined. */
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFile, writeFile, appendFile } from 'node:fs/promises';
const checkRuntime = process.argv[2] === '--check-runtime';
let input = '';
if (!checkRuntime) for await (const chunk of process.stdin) input += chunk;
const req = checkRuntime ? {runtime: process.argv[3]} : JSON.parse(input);
const sdkRoot = join(req.runtime, 'node_modules/@openai/codex-sdk');
const sdkPackage = JSON.parse(await readFile(join(sdkRoot, 'package.json'), 'utf8'));
const { Codex } = await import(pathToFileURL(join(sdkRoot, sdkPackage.exports['.'].import)).href);
if (checkRuntime) {
  if (typeof Codex !== 'function') throw new Error('Codex SDK export missing');
  process.stdout.write(JSON.stringify({sdk_version: sdkPackage.version}));
  process.exit(0);
}
const env = Object.fromEntries(Object.entries(process.env).filter(([key]) =>
  !/^(OPENAI_API_KEY|CODEX_API_KEY|OPENAI_BASE_URL)$/.test(key)));
const codex = new Codex({ env, config: {
  service_tier: 'fast', forced_login_method: 'chatgpt',
  features: {
    hooks: false,
    ...(req.filmServers && { apps: false, plugins: false, shell_tool: false,
      unified_exec: false, multi_agent: false, image_generation: false }),
  },
  ...(req.filmServers && { project_doc_max_bytes: 0, mcp_servers: req.filmServers }),
} });
if (typeof req.model !== 'string' || !req.model) throw new Error('Request names no model');
const options = {
  model: req.model, modelReasoningEffort: req.effort ?? 'high',
  sandboxMode: req.sandbox ?? 'read-only', approvalPolicy: 'never',
  workingDirectory: req.cwd, skipGitRepoCheck: true,
  webSearchMode: req.search ? 'live' : 'disabled', networkAccessEnabled: false,
};
const thread = req.threadId ? codex.resumeThread(req.threadId, options) : codex.startThread(options);
try {
  const { events } = await thread.runStreamed([
    {type: 'text', text: req.prompt},
    ...(req.images ?? []).map(path => ({type: 'local_image', path})),
  ], {outputSchema: req.schema ?? undefined, signal: AbortSignal.timeout(req.timeoutMs ?? 1800000)});
  let final = '', completed = false, usage;
  for await (const event of events) {
    await appendFile(req.trace, JSON.stringify(event) + '\n');
    if (event.type === 'item.completed' && event.item.type === 'agent_message') final = event.item.text;
    if (event.type === 'item.completed' && ['command_execution','web_search','mcp_tool_call'].includes(event.item.type))
      process.stderr.write(`tool: ${event.item.type}\n`);
    if (event.type === 'turn.completed') {
      completed = true;
      usage = event.usage;
    }
    if (event.type === 'turn.failed') throw new Error(event.error.message);
    if (event.type === 'error') throw new Error(event.message);
  }
  if (!completed || !final) throw new Error('Codex did not complete with a final result');
  if (req.schema) JSON.parse(final);
  else final = JSON.stringify({content: final});
  await writeFile(req.output, final, 'utf8');
  process.stdout.write(JSON.stringify({thread_id:thread.id, output:req.output, requested_model:req.model, sdk_version:sdkPackage.version, usage}));
} catch (error) {
  process.stderr.write(String(error.message) + '\n');
  process.exitCode = 1;
}
