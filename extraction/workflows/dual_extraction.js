export const meta = {
  name: 'dual-extraction',
  description: 'Extract the codebook fields for every task twice, independently: one Haiku and one Sonnet extractor per task',
  phases: [
    { title: 'Extract', detail: 'one Haiku and one Sonnet extractor per task, each writes extraction/raw/<task>__<h|s>.json' },
  ],
}

// Claude Code workflow script: the dual extraction, as run on 17 December 2026 (178 runs, none failed).
// Input (args.tasks): the task ids, i.e. the file names in extraction/tasks/ without .json.
// 'haiku' and 'sonnet' are Claude Code model aliases; on that day they resolved to claude-haiku-5-5 and claude-sonnet-5-5.
// Up to six agents run at a time. Only change from the script as run: the instructions file is named by a relative path.

const tasks = args.tasks
const jobs = []
for (const t of tasks) {
  jobs.push({ task: t, ext: 'h', model: 'haiku' })
  jobs.push({ task: t, ext: 's', model: 'sonnet' })
}

const prompt = (j) => `Read extraction/EXTRACTOR_INSTRUCTIONS.md in full and follow it exactly. Your task file: extraction/tasks/${j.task}.json. Your extractor id: ${j.ext}. Write your output to extraction/raw/${j.task}__${j.ext}.json. If you write any helper script, put it in your scratchpad under a name that starts with ${j.task}_${j.ext}_ so it cannot collide with another extractor's file. Do not read any other file in extraction/raw/ or extraction/pilot/: your work must be independent.`

phase('Extract')
const results = await pipeline(
  jobs,
  (j) => agent(prompt(j), { label: `${j.task} ${j.ext}`, phase: 'Extract', model: j.model, agentType: 'general-purpose' })
    .then((r) => ({ task: j.task, ext: j.ext, msg: String(r || '').slice(0, 200) }), (e) => ({ task: j.task, ext: j.ext, error: String(e && e.message || e).slice(0, 200) }))
)
const failed = results.filter((r) => !r || r.error)
log(`${results.length - failed.length} of ${jobs.length} extractor runs returned`)
return { n: jobs.length, failed, notes: results.filter(Boolean).filter((r) => r.msg && !/done\.?$/i.test(r.msg.trim())).map((r) => `${r.task} ${r.ext}: ${r.msg}`) }
