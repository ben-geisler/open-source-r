export const meta = {
  name: 'adjudication',
  description: 'Adjudicate the fields on which the two extractors disagreed, one adjudicator per task, blind to which model gave which answer',
  phases: [
    { title: 'Adjudicate', detail: 'one Sonnet adjudicator per task with disputed fields; writes extraction/adjudication/<task>__adj.json' },
  ],
}

// Claude Code workflow script: the adjudication, as run on 17 December 2026 (89 runs, none failed).
// Input (args.tasks): the ids of the tasks that have a file extraction/adjudication/<task>.json (written by scripts/14).
// 'sonnet' resolved to claude-sonnet-5-5. Only change from the script as run: the instructions file is named by a relative path.

const prompt = (t) => `Read extraction/ADJUDICATOR_INSTRUCTIONS.md in full and follow it exactly. Your adjudication file: extraction/adjudication/${t}.json. Write your output to extraction/adjudication/${t}__adj.json. If you write any helper script, put it in your scratchpad under a name that starts with adj_${t}_.`

phase('Adjudicate')
const results = await pipeline(
  args.tasks,
  (t) => agent(prompt(t), { label: `adjudicate ${t}`, phase: 'Adjudicate', model: 'sonnet', agentType: 'general-purpose' })
    .then((r) => ({ task: t, msg: String(r || '').slice(0, 160) }), (e) => ({ task: t, error: String(e && e.message || e).slice(0, 160) }))
)
const failed = results.filter((r) => !r || r.error)
log(`${results.length - failed.length} of ${args.tasks.length} adjudications returned`)
return { n: args.tasks.length, failed, unresolved_mentions: results.filter(Boolean).filter((r) => r.msg && /[1-9]\d* unresolved/.test(r.msg)).map((r) => r.msg) }
